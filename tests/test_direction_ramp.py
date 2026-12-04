import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from test_diagnostic_home import DiagnosticLink, ImmediateExecutor
from motor_diagnostics import MotorDiagnostics
from scb_link import Frame


class PressLink(DiagnosticLink):
    def __init__(self):
        super().__init__()
        self.started = threading.Event()
        self.released = threading.Event()
        self.sent = []
    def request(self, command, **kwargs):
        self.sent.append(command)
        if command.startswith('MOTOR_TEST'):
            self.steps = list(map(int, command.split()[1:3]))
            self.started.set()
            if not self.released.wait(2): raise TimeoutError('Test release missing')
            self.position = [p+(123 if s>0 else -123 if s<0 else 0)
                             for p, s in zip(self.position, self.steps)]
            raise ValueError('STOPPED')
        if command == 'STOP': self.released.set()
        return super().request(command, **kwargs)


class DirectionTests(unittest.TestCase):
    def test_safe_error_can_reread_and_restore_direction_readiness(self):
        executor=ImmediateExecutor();link=DiagnosticLink()
        diagnostic=MotorDiagnostics(executor,executor)
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        diagnostic.blocked_reason='Previous transient status read failed'
        diagnostic.stop(link);diagnostic.update(link)
        self.assertEqual(diagnostic.phase,'error')
        self.assertTrue(diagnostic.safe_acknowledged)
        diagnostic.refresh();diagnostic.update(link)
        self.assertEqual(diagnostic.phase,'idle')
        self.assertTrue(diagnostic.state()['confirmation_available'])
        self.assertEqual(diagnostic.blocked_reason,'')
        diagnostic.safe_acknowledged=False;diagnostic.phase='error'
        with self.assertRaises(ValueError): diagnostic.refresh()

    def test_normal_poll_does_not_block_read_only_motor_setup(self):
        from types import SimpleNamespace
        from ui_service import UiCore
        from concurrent.futures import Future
        executor=ImmediateExecutor();link=DiagnosticLink()
        diagnostic=MotorDiagnostics(executor,executor)
        core=SimpleNamespace(notice='',motor_diagnostics=diagnostic,
                             session=SimpleNamespace(active=False,paused=False,motion_active=False),
                             motion_job=None,stop_job=None,led_diagnostics=SimpleNamespace(owned=False),
                             fault='',link=link,job=Future(),setup_session=False,setup_page=False,led_job=None,setup_leds=SimpleNamespace(owned=False))
        UiCore.handle_motor_diagnostic(core,dict(cmd='motor_diag_setup'))
        diagnostic.update(link)
        self.assertTrue(diagnostic.state()['confirmation_available'])

    def test_idle_update_does_not_wait_for_home_position(self):
        executor = ImmediateExecutor()
        diagnostic = MotorDiagnostics(executor, executor)
        link = DiagnosticLink()
        diagnostic.simple_session = True
        diagnostic.enter(link)
        diagnostic.update(link)
        diagnostic.home_action(True)
        with patch.object(diagnostic.home, 'read', side_effect=AssertionError('Blocking idle read')):
            for _ in range(5): diagnostic.update(link)
        self.assertIsNotNone(diagnostic.home.reference)

    def test_continuous_press_ramp_stop_and_recovery(self):
        executor = ImmediateExecutor()
        with ThreadPoolExecutor(max_workers=1) as motion:
            diagnostic = MotorDiagnostics(executor, executor, motion)
            link = PressLink()
            diagnostic.simple_session = True
            diagnostic.enter(link)
            diagnostic.update(link)
            diagnostic.home_action(True)
            for maximum, axis, sign in ((1000,0,1),(10000,0,-1),(12000,1,1),(15000,1,-1),(20000,0,1)):
                link.started.clear();link.released.clear();link.sent.clear()
                steps = [0,0];steps[axis] = sign*min(32768,min(3000,maximum)*28)
                # Model the old client's constant-rate payload: service also normalizes it.
                diagnostic.run(dict(steps=steps,start=maximum,maximum=maximum,
                                    acceleration=1,hold=True,hardware_confirmed=True))
                self.assertTrue(link.started.wait(1))
                before = list(link.sent)
                for _ in range(5):
                    diagnostic.renew_hold()
                    diagnostic.update(link)
                self.assertEqual(link.sent, before)  # No position/progress queries or new commands.
                requests = [c for c in link.sent if c.startswith('MOTOR_TEST')]
                self.assertEqual(len(requests), 1)
                self.assertEqual(requests[0].split()[3:6], [str(min(3000,maximum)),str(maximum),'4800'])
                self.assertEqual(link.sent.count('ARM'), 1)
                diagnostic.stop(link)
                diagnostic.update(link)
                self.assertEqual(diagnostic.phase, 'idle')
                self.assertTrue(diagnostic.authorized)
                self.assertIsNotNone(diagnostic.home.reference)
            self.assertEqual(link.position, [123,0])
            diagnostic.home_action()
            diagnostic.run_future.result(timeout=1)
            diagnostic.update(link)
            self.assertEqual(link.position, [0,0])
            self.assertEqual(diagnostic.home.status, 'Homing Completed')


if __name__ == '__main__': unittest.main()
