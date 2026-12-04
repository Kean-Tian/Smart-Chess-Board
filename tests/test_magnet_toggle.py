import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from test_diagnostic_home import DiagnosticLink, ImmediateExecutor
from motor_diagnostics import MotorDiagnostics
from scb_link import Frame


class MagnetLink(DiagnosticLink):
    def __init__(self):
        super().__init__()
        self.on = False
        self.observed = threading.Event()
    def request(self, command, **kwargs):
        if command=='MTEST_MOTOR_STOP':
            return Frame('ACK',1,command)
        if command=='MTEST_MAGNET OFF':
            self.on=False
            return Frame('ACK',1,command)
        if command.startswith('MAGNET_PULSE') or command in ('MTEST_MAGNET_ON','MTEST_MAGNET ON'):
            self.on = True
            return Frame('ACK', 1, 'MAGNET_PULSE')
        if command == 'STATUS' and self.on:
            self.observed.set()
            return Frame('STATUS', 1, 'armed=1 moving=0 magnet=1 fault=NONE origin=0 manual_magnet=1')
        if command == 'STOP': self.on = False
        return super().request(command, **kwargs)


class MagnetTests(unittest.TestCase):
    def test_on_status_and_manual_off_recover_readiness(self):
        self.check_toggle('magnet')

    def test_latched_on_and_manual_off_recover_readiness(self):
        self.check_toggle('magnet_latch')

    def test_independent_switch_does_not_occupy_motion_worker(self):
        immediate=ImmediateExecutor();link=MagnetLink()
        diagnostic=MotorDiagnostics(immediate,immediate)
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        diagnostic.set_magnet(True);diagnostic.update(link)
        self.assertTrue(diagnostic.magnet_active)
        self.assertEqual(diagnostic.phase,'idle')
        self.assertIsNone(diagnostic.run_future)
        diagnostic.phase='running';diagnostic.run_kind='motor'
        diagnostic.set_magnet(False);diagnostic.update(link)
        self.assertFalse(link.on);self.assertEqual(diagnostic.phase,'running')
        diagnostic.set_magnet(True);diagnostic.update(link)
        self.assertTrue(link.on);self.assertEqual(diagnostic.phase,'running')
        diagnostic.stop(link);diagnostic.update(link)
        self.assertFalse(link.on);self.assertFalse(diagnostic.magnet_active)
        self.assertEqual(diagnostic.phase,'idle')

    def test_motor_can_start_after_manual_on(self):
        immediate=ImmediateExecutor();link=MagnetLink()
        diagnostic=MotorDiagnostics(immediate,immediate)
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        diagnostic.set_magnet(True);diagnostic.update(link)
        diagnostic.run(dict(steps=[8192,0],start=3000,maximum=10000,
                            acceleration=4800,hardware_confirmed=True))
        diagnostic.update(link)
        self.assertTrue(diagnostic.last_run['completed'])
        self.assertTrue(link.on)
        self.assertEqual(diagnostic.phase,'idle')
        diagnostic.stop(link);diagnostic.update(link)
        self.assertFalse(link.on)

    def test_direction_release_retains_magnet_until_exit(self):
        immediate=ImmediateExecutor();link=MagnetLink()
        diagnostic=MotorDiagnostics(immediate,immediate)
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        diagnostic.set_magnet(True);diagnostic.update(link)
        diagnostic.stop(link,motors_only=True);diagnostic.update(link)
        self.assertTrue(link.on)
        self.assertTrue(diagnostic.magnet_active)
        self.assertEqual(diagnostic.phase,'idle')
        diagnostic.stop(link,exit_mode=True);diagnostic.update(link)
        self.assertFalse(link.on)
        self.assertFalse(diagnostic.owned)

    def test_queued_on_cannot_run_after_stop(self):
        from concurrent.futures import Future
        class Queue:
            def submit(self,fn):
                self.fn=fn;self.future=Future();return self.future
        immediate=ImmediateExecutor();link=MagnetLink()
        diagnostic=MotorDiagnostics(immediate,immediate)
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        queued=Queue();diagnostic.io=queued
        diagnostic.set_magnet(True)
        diagnostic.stop(link)
        queued.future.set_result(queued.fn())
        diagnostic.update(link)
        self.assertFalse(link.on)

    def check_toggle(self, operation):
        immediate = ImmediateExecutor()
        with ThreadPoolExecutor(max_workers=1) as motion:
            link = MagnetLink()
            diagnostic = MotorDiagnostics(immediate, immediate, motion)
            diagnostic.simple_session = True
            diagnostic.enter(link)
            diagnostic.update(link)
            diagnostic.run(dict(operation=operation,duration_ms=1000,hardware_confirmed=True))
            self.assertTrue(link.observed.wait(1))
            self.assertTrue(diagnostic.state()['magnet_active'])
            self.assertTrue(diagnostic.state()['magnet_busy'])
            diagnostic.stop(link)
            diagnostic.update(link)
            self.assertFalse(diagnostic.state()['magnet_active'])
            self.assertFalse(diagnostic.state()['magnet_busy'])
            self.assertTrue(diagnostic.authorized)
            self.assertEqual(diagnostic.phase, 'idle')


if __name__ == '__main__': unittest.main()
