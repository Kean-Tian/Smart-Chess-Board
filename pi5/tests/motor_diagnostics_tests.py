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
from motor_calibration import MotorCalibration, measurement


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

    def test_uncalibrated_status_refresh_is_read_only_and_needs_no_authorization(self):
        self.enter()
        before = self.core.session.state()
        records = list(self.store.db.iterdump())
        self.assertEqual(self.core.motor_diagnostics.status['config'], '0')
        self.core.handle(dict(cmd='motor_diag_refresh'))
        self.settle(lambda: self.core.motor_diagnostics.phase == 'idle')
        self.assertEqual(self.mcu.commands.count('MOTOR_STATUS'), 2)
        self.assertEqual(self.core.motor_diagnostics.status['magnet'], '0')
        self.assertFalse(self.core.motor_diagnostics.authorized)
        self.assertFalse(self.core.motor_diagnostics.state()['actuation_ready'])
        self.assertEqual(before, self.core.session.state())
        self.assertEqual(records, list(self.store.db.iterdump()))
        self.assertFalse(any(c.startswith(('ARM','MOTOR_ENABLE','MAGNET','GOTO','MOVE','MOTOR_JOG','MOTOR_XY')) for c in self.mcu.commands))

    def test_read_refresh_preserves_connection_fault_game_and_stop_guards(self):
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_refresh'))
        self.enter()
        for flag in ('active', 'paused'):
            setattr(self.core.session,flag,True)
            with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_refresh'))
            setattr(self.core.session,flag,False)
        self.core.led_diagnostics.owned = True
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_refresh'))
        self.core.led_diagnostics.owned = False
        self.core.fault = 'LIMIT'
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_refresh'))
        self.core.fault = ''
        self.core.link = None
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_refresh'))
        self.core.link = self.mcu
        self.core.motor_diagnostics.closing = True
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_refresh'))
        self.core.motor_diagnostics.closing = False
        self.assertFalse(self.core.automatic_movement_readiness()['ready'])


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


class TimerMcu(Mcu):
    """Software protocol fixture only; counts are not physical verification."""
    def __init__(self):
        super().__init__()
        self.steps=[0,0]; self.issued=[0,0];self.moving=False;self.armed=False
        self.started=threading.Event();self.finish=threading.Event();self.hold=False;self.stopped=False
        self.short_count=False
        self.reference=True
    def request(self,command,**kwargs):
        if command=='MOTOR_STATUS':
            frame=super().request(command,**kwargs)
            return Frame('STATUS',frame.request_id,frame.payload+' test=1')
        if command=='STATUS':
            self.commands.append(command)
            return Frame('STATUS',1,f'armed={int(self.armed)} moving={int(self.moving)} magnet=0 fault=NONE')
        if command=='MTEST_STATUS':
            self.commands.append(command)
            return Frame('STATUS',1,f'available=1 enabled={int(self.moving)} busy={int(self.moving)} failed=0 limit=10000 reference={int(self.reference)}')
        if command.startswith('MTEST_AXIS '):
            self.commands.append(command);i=int(command.endswith('B'));n=self.steps[i]
            return Frame('STATUS',1,f'requested={n} issued={self.issued[i]} remaining={abs(n)-self.issued[i]} sps=0 dir={1 if n>0 else -1 if n<0 else 0} busy={int(self.moving and bool(n))}')
        if command=='ARM': self.armed=True
        if command=='STOP':
            self.armed=self.moving=False;self.stopped=True;self.finish.set()
        if command.startswith('MOTOR_TEST '):
            self.commands.append(command);parts=command.split();self.steps=list(map(int,parts[1:3]));self.issued=[0,0]
            self.armed=self.moving=True;self.stopped=False;self.started.set()
            if self.hold:
                self.issued=[min(3,abs(n)) for n in self.steps]
                if not self.finish.wait(2): raise TimeoutError('Software fixture timeout')
            if self.stopped: raise ValueError('STOPPED')
            self.issued=[abs(n)-(1 if self.short_count and n else 0) for n in self.steps]
            self.armed=self.moving=False
            return Frame('DONE',1,'MOTION')
        if command.startswith('MAGNET_PULSE '): self.armed=False
        return super().request(command,**kwargs)


class IntegratedDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        DiagnosticTests.setUp(self)
        self.mcu=TimerMcu();self.core.link=self.mcu
    def tearDown(self):
        self.mcu.finish.set();DiagnosticTests.tearDown(self)
    settle=DiagnosticTests.settle
    enter=DiagnosticTests.enter
    def request(self,steps):
        return dict(cmd='motor_diag_run',steps=steps,start=100,maximum=200,acceleration=200,hardware_confirmed=True)
    def ready(self):
        self.enter();self.core.handle(dict(cmd='motor_diag_authorize',enabled=True))
    def test_repeated_direction_release_restores_readiness_with_one_stop(self):
        self.core.handle(dict(cmd='motor_diag_setup'))
        self.settle(lambda:self.core.motor_diagnostics.state()['confirmation_available'])
        self.mcu.hold=True
        for _ in range(3):
            self.mcu.started.clear();self.mcu.finish.clear()
            stops=self.mcu.commands.count('STOP')
            self.core.handle(dict(self.request([1024,0]),hold=True))
            self.assertTrue(self.mcu.started.wait(1))
            self.core.handle(dict(cmd='motor_diag_stop'))
            self.settle(lambda:self.core.motor_diagnostics.state()['confirmation_available'])
            self.assertEqual(self.mcu.commands.count('STOP'),stops+1)
            self.assertEqual(self.core.motor_diagnostics.blocked_reason,'')
            self.assertFalse(self.mcu.armed or self.mcu.moving)
        self.assertEqual(self.core.fault,'')

    def test_held_direction_is_one_bounded_command_without_restart(self):
        self.ready()
        request=dict(self.request([32768,0]),start=6000,maximum=6000,hold=True)
        self.core.handle(request)
        self.settle(lambda:self.core.motor_diagnostics.last_run is not None)
        self.assertEqual(self.mcu.commands.count('ARM'),1)
        self.assertEqual(sum(c.startswith('MOTOR_TEST ') for c in self.mcu.commands),1)
        self.assertEqual(self.core.motor_diagnostics.hold_until,0)
        self.assertTrue(self.core.motor_diagnostics.state()['confirmation_available'])

    def test_reference_profile_is_explicit_bounded_and_single_motor(self):
        self.ready()
        request=dict(cmd='motor_diag_run',steps=[32768,0],profile='reference',hardware_confirmed=True)
        for changed in (dict(hardware_confirmed=False),dict(steps=[32769,0]),dict(steps=[16,16]),dict(start=6000)):
            with self.assertRaises(ValueError): self.core.handle(dict(request,**changed))
        self.assertNotIn('ARM',self.mcu.commands)
        self.core.handle(request)
        self.settle(lambda:self.core.motor_diagnostics.last_run is not None)
        self.assertIn('MOTOR_TEST 32768 0 6000 12000 4800 0 CONFIRM16_REFERENCE',self.mcu.commands)
        self.assertEqual(self.core.motor_diagnostics.last_run['profile'],[6000,12000,4800])
        self.assertEqual(self.core.motor_diagnostics.last_run['issued'],[32768,0])
    def test_reference_profile_requires_firmware_capability_before_arm(self):
        self.mcu.reference=False;self.ready()
        with self.assertRaisesRegex(ValueError,'capability'):
            self.core.handle(dict(cmd='motor_diag_run',steps=[16,0],profile='reference',hardware_confirmed=True))
        self.assertNotIn('ARM',self.mcu.commands)
    def test_independent_both_directions_and_persistent_measurements(self):
        self.ready()
        for steps,dx,dy in [([16,0],1.,0.),([-16,0],-.9,0.),([0,16],0.,-1.),([0,-16],0.,1.)]:
            self.core.handle(self.request(steps))
            self.settle(lambda:self.core.motor_diagnostics.last_run is not None)
            run=self.core.motor_diagnostics.last_run
            self.assertEqual(run['issued'],[abs(n) for n in steps])
            self.assertEqual(self.core.motor_diagnostics.progress['A']['remaining'],0)
            self.core.handle(dict(cmd='motor_diag_measure',dx_mm=dx,dy_mm=dy,confirmed=True))
        records=MotorCalibration(self.core.motor_diagnostics.calibration.path).records()
        self.assertEqual(len(records),4)
        self.assertEqual(records[0]['steps_per_mm'],16.)
        self.assertAlmostEqual(records[1]['steps_per_mm'],16/.9)
        self.assertEqual([r['axis_direction_candidate'] for r in records],[1,1,-1,-1])
        self.assertFalse(self.core.automatic_movement_readiness()['ready'])
        self.assertEqual(self.store.history()['total'],0)
    def test_confirmation_profile_and_calibration_guards(self):
        self.ready()
        for changed in (dict(hardware_confirmed=False),dict(maximum=12000),dict(steps=[32769,0]),dict(start=1,steps=[1000,0])):
            with self.assertRaises(ValueError): self.core.handle(dict(self.request([16,0]),**changed))
        self.assertNotIn('ARM',self.mcu.commands)
        for flag in ('active','paused'):
            setattr(self.core.session,flag,True)
            with self.assertRaises(ValueError): self.core.handle(self.request([16,0]))
            setattr(self.core.session,flag,False)
        for kind in ('motor_diag_xy','motor_diag_reference','motor_diag_square','motor_diag_transfer'):
            with self.assertRaises(ValueError): self.core.handle(dict(cmd=kind))
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_measure',dx_mm=1,dy_mm=1,confirmed=True))
    def test_stop_priority_cancels_motion_without_late_rearm(self):
        self.ready();self.mcu.hold=True
        self.core.handle(self.request([100,0]));self.assertTrue(self.mcu.started.wait(1))
        self.core.handle(dict(cmd='motor_diag_stop'))
        self.settle(lambda:self.core.motor_diagnostics.stop_job is None and self.core.motor_diagnostics.run_future is None)
        self.assertFalse(self.mcu.moving);self.assertFalse(self.mcu.armed)
        self.assertIsNone(self.core.motor_diagnostics.last_run)
        self.assertEqual(self.mcu.commands.count('ARM'),1)
        self.assertTrue(self.core.motor_diagnostics.safe_acknowledged)
    def test_incomplete_counts_fail_and_magnet_is_bounded(self):
        self.ready();self.mcu.short_count=True
        self.core.handle(self.request([16,0]))
        self.settle(lambda:self.core.motor_diagnostics.phase=='error' and self.core.motor_diagnostics.stop_job is None)
        self.assertIsNone(self.core.motor_diagnostics.last_run)
        self.assertIn('STOP',self.mcu.commands)
        self.core.handle(dict(cmd='motor_diag_exit'))
        self.settle(lambda:not self.core.motor_diagnostics.owned)
        self.ready()
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='motor_diag_run',operation='magnet',duration_ms=5001,hardware_confirmed=True))
        self.core.handle(dict(cmd='motor_diag_run',operation='magnet',duration_ms=100,hardware_confirmed=True))
        self.settle(lambda:self.core.motor_diagnostics.last_run is not None)
        self.assertIn('MAGNET_PULSE 100 CONFIRM',self.mcu.commands)
    def test_disconnect_during_test_invalidates_result_and_retains_unknown_ownership(self):
        self.ready();self.mcu.hold=True
        self.core.handle(self.request([100,0]));self.assertTrue(self.mcu.started.wait(1))
        self.core.link=None;self.core.motor_diagnostics.update(None)
        self.mcu.finish.set()
        self.settle(lambda:self.core.motor_diagnostics.run_future is None and self.core.motor_diagnostics.stop_job is None)
        self.assertTrue(self.core.motor_diagnostics.owned)
        self.assertFalse(self.core.motor_diagnostics.safe_acknowledged)
        self.assertIsNone(self.core.motor_diagnostics.last_run)
        self.assertFalse(self.core.motor_diagnostics.authorized)
        self.core.link=self.mcu
        self.settle(lambda:not self.core.motor_diagnostics.owned)
    def test_invalid_storage_preserved_and_measurement_rejects_nonphysical_inputs(self):
        self.ready()
        run=dict(completed=True,steps=[16,0],issued=[16,0],profile=[100,200,200])
        for dx,dy in ((0,0),(1,1),(float('nan'),1),(True,1)):
            with self.assertRaises(ValueError): measurement(run,dx,dy,True)
        path=self.core.motor_diagnostics.calibration.path
        path.write_text('invalid file')
        with self.assertRaises(ValueError): self.core.motor_diagnostics.calibration.save(measurement(run,1,0,True))
        self.assertEqual(path.read_text(),'invalid file')


if __name__=='__main__':unittest.main()
