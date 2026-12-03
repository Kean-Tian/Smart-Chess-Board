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
        if command.startswith('MAGNET_PULSE') or command=='MTEST_MAGNET_ON':
            self.on = True
            return Frame('ACK', 1, 'MAGNET_PULSE')
        if command == 'STATUS' and self.on:
            self.observed.set()
            return Frame('STATUS', 1, 'armed=1 moving=0 magnet=1 fault=NONE origin=0')
        if command == 'STOP': self.on = False
        return super().request(command, **kwargs)


class MagnetTests(unittest.TestCase):
    def test_on_status_and_manual_off_recover_readiness(self):
        self.check_toggle('magnet')

    def test_latched_on_and_manual_off_recover_readiness(self):
        self.check_toggle('magnet_latch')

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
