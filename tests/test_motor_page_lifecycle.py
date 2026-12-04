import queue
import tempfile
import unittest
from concurrent.futures import Future
from pathlib import Path
from test_diagnostic_home import ImmediateExecutor
from test_magnet_toggle import MagnetLink
from board_game import square
from game_store import GameStore
from scb_link import DeviceError
from setup_leds import WHITE
from ui_service import UiCore


class Link(MagnetLink):
    def __init__(self):
        super().__init__()
        self.events = queue.Queue()
        self._failure = None
        self.closed = False
        self.sent = []

    def request(self, command, **kwargs):
        self.sent.append(command)
        return super().request(command, **kwargs)

    def close(self):
        self.closed = True


class MotorPageLifecycleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        store = GameStore(Path(temp.name) / 'players.sqlite3')
        self.addCleanup(store.close)
        store.player = lambda i: dict(id=i, name=str(i))
        self.core = UiCore(store, now=lambda: 10.)
        for pool in (self.core.io, self.core.stop_io, self.core.motion_io, self.core.led_io,
                     self.core.session.worker, self.core.session.coach_worker):
            self.addCleanup(pool.shutdown)
        immediate = ImmediateExecutor()
        self.core.io = self.core.stop_io = self.core.motion_io = self.core.led_io = immediate
        d = self.core.motor_diagnostics
        d.io = d.stop_io = d.motion_io = immediate
        self.link = self.core.link = Link()
        self.core.session.connected = True
        self.core.last_poll = self.core.last_ports = 10.
        self.core.board_status = dict(fault='NONE', armed='0', moving='0', magnet='0')
        self.addCleanup(self.close_session)

    def close_session(self):
        if self.core.session.game:
            self.core.session.game.close()

    def pump(self, count=1):
        for _ in range(count):
            self.core.last_poll = 10.
            self.core.update()

    def prepare(self):
        self.core.handle(dict(cmd='setup_session', enabled=True))
        self.core.handle(dict(cmd='prepare', mode='pvp', white_id=1, black_id=2,
                              human='w', minutes=0, starting_position='custom',
                              fen='4k3/3p4/8/8/8/8/4P3/4K3 w - - 0 1'))
        self.core.session.on_board(0)
        self.core.handle(dict(cmd='setup_leds', enabled=True))
        self.pump(140)
        self.assertEqual(self.core.setup_leds.known[square('e2')], WHITE)

    def enter(self):
        self.core.handle(dict(cmd='motor_diag_setup'))
        self.pump(5)
        self.assertTrue(self.core.motor_diagnostics.state()['confirmation_available'])

    def exit(self):
        self.core.handle(dict(cmd='motor_diag_exit'))
        self.pump(5)
        self.assertFalse(self.core.motor_diagnostics.owned)
        self.assertFalse(self.link.on)
        self.assertIs(self.core.link, self.link)
        self.assertFalse(self.link.closed)
        self.core.board_status = dict(fault='NONE', armed='0', moving='0', magnet='0')

    def test_repeated_setup_motor_setup_releases_ownership_and_led_cache(self):
        for _ in range(5):
            self.prepare()
            with self.assertRaisesRegex(ValueError, 'New Game Setup'):
                self.core.handle(dict(cmd='motor_diag_setup'))
            self.core.handle(dict(cmd='setup_session', enabled=False))
            self.enter()  # Waits for the in-flight setup clear before acquiring.
            self.core.handle(dict(cmd='motor_diag_magnet', on=True))
            self.pump()
            self.assertTrue(self.link.on)
            sent = len(self.link.sent)
            self.pump(10)
            self.assertFalse(any(c.startswith('LED') for c in self.link.sent[sent:]))
            self.exit()
        self.prepare()
        self.assertEqual(self.core.fault, '')

    def test_active_paused_and_unfinished_setup_block_entry(self):
        for field in ('active', 'paused'):
            setattr(self.core.session, field, True)
            with self.assertRaisesRegex(ValueError, 'active or paused'):
                self.core.handle(dict(cmd='motor_diag_setup'))
            setattr(self.core.session, field, False)
        self.core.handle(dict(cmd='setup_session', enabled=True))
        with self.assertRaisesRegex(ValueError, 'New Game Setup'):
            self.core.handle(dict(cmd='motor_diag_enter'))
        self.assertFalse(self.core.motor_diagnostics.owned)
        self.assertNotIn('ARM', self.link.sent)

    def test_gameplay_and_setup_blocked_until_shutdown_verified(self):
        self.enter()
        pending = Future()
        self.core.motor_diagnostics.stop_job = pending
        self.core.motor_diagnostics.closing = True
        self.core.motor_page = False
        for cmd in ('start', 'resume', 'commit', 'prepare', 'setup_session', 'position_edit'):
            with self.assertRaises(ValueError):
                self.core.handle(dict(cmd=cmd, enabled=True))
        self.assertTrue(self.core.motor_diagnostics.owned)
        pending.set_exception(ValueError('STOP not verified'))
        self.pump()
        self.assertTrue(self.core.motor_diagnostics.owned)
        self.assertEqual(self.core.motor_diagnostics.phase, 'error')
        self.core.handle(dict(cmd='motor_diag_stop'))
        self.pump(5)
        self.assertFalse(self.core.motor_diagnostics.owned)

    def test_exit_drains_pending_on_before_final_stop(self):
        self.enter()
        class Queued:
            def submit(self, fn):
                self.fn = fn
                self.future = Future()
                return self.future
        queued = Queued()
        d = self.core.motor_diagnostics
        d.io = queued
        d.set_magnet(True)
        self.core.handle(dict(cmd='motor_diag_exit'))
        self.pump()
        self.assertTrue(d.owned)  # Unfinished writer cannot release ownership.
        queued.future.set_result(queued.fn())
        d.io = ImmediateExecutor()
        self.core.handle(dict(cmd='motor_diag_exit'))
        self.pump(5)
        self.assertFalse(d.owned)
        self.assertFalse(self.link.on)
        self.assertGreaterEqual(self.link.sent.count('STOP'), 2)

    def inject_poll_error(self, error):
        future = Future()
        future.set_exception(error)
        self.core.job, self.core.job_kind = future, 'poll'
        self.pump(3)

    def test_readiness_errors_do_not_disconnect_usb(self):
        self.inject_poll_error(DeviceError('BUSY'))
        self.assertIs(self.core.link, self.link)
        self.assertFalse(self.link.closed)
        self.assertEqual(self.core.fault, '')
        self.inject_poll_error(ValueError('Motor outputs are not safely idle'))
        self.assertIs(self.core.link, self.link)
        self.assertTrue(self.core.state()['board_connected'])
        self.assertIn('Motor outputs', self.core.notice)
        self.assertNotIn('disconnected', self.core.notice.lower())

    def test_real_transport_failure_disconnects(self):
        self.inject_poll_error(OSError('USB device removed'))
        self.assertIsNone(self.core.link)
        self.assertTrue(self.link.closed)
        self.assertFalse(self.core.session.connected)

    def test_entry_failure_reports_actual_reason_and_retains_connection(self):
        original = self.link.request
        def no_timer(command, **kwargs):
            if command == 'MOTOR_STATUS':
                raise DeviceError('UNSUPPORTED_FIRMWARE')
            return original(command, **kwargs)
        self.link.request = no_timer
        self.core.handle(dict(cmd='motor_diag_setup'))
        self.pump(5)
        self.assertIn('UNSUPPORTED_FIRMWARE', self.core.motor_diagnostics.message)
        self.assertTrue(self.core.motor_diagnostics.owned)
        self.assertIs(self.core.link, self.link)

    def test_page_enter_before_usb_connect_initializes_after_connect(self):
        self.core.link = None
        self.core.handle(dict(cmd='motor_diag_setup'))
        self.assertIn('disconnected', self.core.state()['motor_diagnostics']['message'])
        self.core.link = self.link
        self.pump(5)
        self.assertTrue(self.core.motor_diagnostics.state()['confirmation_available'])


if __name__ == '__main__':
    unittest.main()
