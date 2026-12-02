"""Software-only diagnostic ownership and STOP priority; no device is opened."""
from concurrent.futures import Future
from pathlib import Path
import queue
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from game_store import GameStore
from scb_link import Frame
from ui_service import UiCore
from ui_game import START_OCCUPANCY
from motion_timing import transfer_budget


class Mcu:
    _failure = None
    def __init__(self):
        self.commands, self.events = [], queue.Queue()
        self.block, self.entered, self.release = False, threading.Event(), threading.Event()
        self.release.set(); self.fault = 'NONE'; self.invalid = False
    def request(self, command, **kwargs):
        self.commands.append(command)
        if command == 'STATUS':
            if self.block:
                self.entered.set()
                if not self.release.wait(1): raise TimeoutError('Software fixture read timeout')
            return Frame('STATUS', 1, f'armed=0 moving=0 magnet=0 origin=0 steps=0 fault={self.fault}')
        if command == 'MOTOR_STATUS':
            return Frame('ACK' if self.invalid else 'STATUS', 1,
                         'config=0 required=127 origin=0 enabled=0 moving=0 microsteps=0 verified=0')
        return Frame('ACK', 1, command)
    def close(self): self.release.set()


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = GameStore(Path(self.temp.name) / 'test.sqlite3')
        self.store.db.executescript("INSERT INTO players(name) VALUES('White'); INSERT INTO players(name) VALUES('Black');")
        self.core = UiCore(self.store, now=lambda: 100.)
        self.mcu = Mcu(); self.core.link = self.mcu
        self.core.last_ports = self.core.last_poll = 100.
    def tearDown(self):
        self.mcu.release.set(); self.core.close(); self.store.close(); self.temp.cleanup()
    def settle(self, predicate):
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            self.core.update()
            if predicate(): return
            time.sleep(.002)
        self.fail(self.core.motor_diagnostics.state())
    def enter(self):
        self.core.handle(dict(cmd='motor_diag_enter'))
        self.settle(lambda: self.core.motor_diagnostics.phase == 'idle')

    def test_open_reads_only_and_authorization_cannot_enable_actuation(self):
        before = self.core.session.state()
        self.enter()
        self.assertCountEqual(self.mcu.commands, ['STATUS', 'MOTOR_STATUS', 'LED_CLEAR'])
        # LED_CLEAR is the pre-existing normal feedback worker, not motor actuation.
        self.assertFalse(self.core.motor_diagnostics.state()['actuation_ready'])
        self.core.handle(dict(cmd='motor_diag_authorize', enabled=True))
        for operation in ('jog', 'magnet', 'reference', 'xy', 'square', 'transfer', 'config'):
            with self.assertRaisesRegex(ValueError, 'unverified'):
                self.core.handle(dict(cmd='motor_diag_' + operation, operator_confirmed=True))
        self.assertEqual(self.core.session.state(), before)
        self.assertFalse(any(c.startswith(('ARM','MOTOR_ENABLE','MAGNET','GOTO','MOVE','MOTOR_JOG','MOTOR_XY')) for c in self.mcu.commands))
        self.assertEqual(self.store.history()['total'], 0)

    def test_games_pauses_led_motion_and_fault_block_entry(self):
        s = self.core.session; s.connection(True)
        s.prepare('pvp',1,2,'w',5);s.on_board(START_OCCUPANCY);s.check();s.start(True)
        for paused in (False, True):
            s.paused = paused
            with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_enter'))
        s.end()
        self.core.led_diagnostics.owned = True
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_enter'))
        self.core.led_diagnostics.owned = False
        self.core.fault = 'FAULT'
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_enter'))
        self.core.fault = ''
        self.core.motion_job = Future()
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_enter'))
        self.core.motion_job = None
        self.assertEqual(self.mcu.commands, [])

    def test_ownership_blocks_gameplay_and_led_until_exit_stop_ack(self):
        self.enter()
        for operation in ('prepare','start','resume','execute_computer','commit','confirm_computer','led_diag_enter'):
            with self.assertRaises(ValueError): self.core.handle(dict(cmd=operation))
        self.core.handle(dict(cmd='motor_diag_exit'))
        self.settle(lambda: not self.core.motor_diagnostics.owned)
        self.assertIn('STOP', self.mcu.commands)
        self.assertTrue(self.core.motor_diagnostics.safe_acknowledged)
        self.assertFalse(self.core.motor_diagnostics.authorized)

    def test_stop_priority_and_stale_inspect_cannot_reopen_exit(self):
        self.mcu.block = True; self.mcu.release.clear()
        self.core.handle(dict(cmd='motor_diag_enter'))
        self.assertTrue(self.mcu.entered.wait(1))
        self.core.handle(dict(cmd='motor_diag_exit'))
        deadline = time.monotonic() + 1
        while 'STOP' not in self.mcu.commands and time.monotonic() < deadline: time.sleep(.002)
        self.assertIn('STOP', self.mcu.commands)  # Different existing executor, same serial owner.
        self.mcu.release.set()
        self.settle(lambda: not self.core.motor_diagnostics.owned)
        self.assertEqual(self.core.motor_diagnostics.phase, 'closed')
        self.core.update(); self.assertFalse(self.core.motor_diagnostics.owned)

    def test_fault_disconnect_and_shutdown_never_claim_unknown_outputs_safe(self):
        self.enter(); self.core.latch_fault('TEST')
        self.settle(lambda: self.core.motor_diagnostics.stop_job is None)
        self.assertIn('STOP', self.mcu.commands)
        self.core.link = None
        self.core.motor_diagnostics.update(None)
        self.settle(lambda: self.core.motor_diagnostics.phase == 'error')
        self.assertFalse(self.core.motor_diagnostics.safe_acknowledged)
        self.assertTrue(self.core.motor_diagnostics.owned)
        self.assertFalse(self.core.motor_diagnostics.authorized)
        self.core.link = self.mcu; self.core.fault = ''
        self.settle(lambda: not self.core.motor_diagnostics.owned)
        self.assertTrue(self.core.motor_diagnostics.safe_acknowledged)

    def test_missing_firmware_status_stops_safely_and_does_not_fake_calibration(self):
        self.mcu.invalid = True
        self.core.handle(dict(cmd='motor_diag_enter'))
        self.settle(lambda: 'STOP' in self.mcu.commands and self.core.motor_diagnostics.stop_job is None)
        state=self.core.motor_diagnostics.state()
        self.assertEqual(state['status'], {})
        self.assertFalse(state['actuation_ready'])
        self.assertIn('unavailable', state['message'])

    def test_same_link_fault_recovery_requires_explicit_safe_exit(self):
        self.enter(); self.mcu.fault = 'LIMIT'; self.core.latch_fault('LIMIT')
        self.settle(lambda: self.core.motor_diagnostics.phase == 'error')
        self.assertTrue(self.core.motor_diagnostics.owned)
        self.assertFalse(self.core.motor_diagnostics.safe_acknowledged)
        self.assertFalse(self.core.motor_diagnostics.authorized)
        # Software fixture for a separately completed normal reset, not physical evidence.
        self.mcu.fault = 'NONE'; self.core.fault = ''
        self.core.handle(dict(cmd='motor_diag_exit'))
        self.settle(lambda: not self.core.motor_diagnostics.owned)
        self.assertTrue(self.core.motor_diagnostics.safe_acknowledged)

    def test_controller_loss_requests_safe_exit(self):
        self.enter(); self.core.controller_lost()
        self.settle(lambda: not self.core.motor_diagnostics.owned)
        self.assertIn('STOP',self.mcu.commands)


class TimingTests(unittest.TestCase):
    def test_whole_transfer_and_magnet_limits_are_independent(self):
        parts=dict(approach_us=1_000_000,pickup_us=100_000,carry_us=2_000_000,
                   magnet_off_us=20_000,release_us=100_000,snapshot_us=500_000,scheduler_margin_us=100_000)
        self.assertEqual(transfer_budget(**parts)['status'],'BLOCKED')
        bounded=transfer_budget(**parts,measured=True)
        self.assertEqual(bounded['status'],'BOUNDED');self.assertFalse(bounded['actuation_ready'])
        self.assertEqual(transfer_budget(**dict(parts,approach_us=30_000_000),measured=True)['status'],'BLOCKED')
        self.assertEqual(transfer_budget(**dict(parts,carry_us=5_000_000),measured=True)['status'],'BLOCKED')
        with self.assertRaises(ValueError): transfer_budget(**dict(parts,carry_us=float('nan')))
        with self.assertRaises(ValueError): transfer_budget(**parts,measured='yes')


if __name__=='__main__':unittest.main()
