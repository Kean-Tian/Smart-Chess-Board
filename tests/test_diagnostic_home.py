import sys
import threading
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pi5/app'))
from diagnostic_home import DiagnosticHome
from scb_link import Frame


class Link:
    def __init__(self):
        self.position = [0, 0]
        self.boot = 1
        self.generation = 0
        self.commands = []
        self.clock = 0
        self.cancel = None
        self.interrupt = False
    def request(self, command, **kwargs):
        self.commands.append(command)
        if command == 'MTEST_POSITION':
            return Frame('STATUS', 1, f'a={self.position[0]} b={self.position[1]} busy=0 failed=0 boot={self.boot} generation={self.generation}')
        if command.startswith('MTEST_RETURN'):
            a, b = map(int, command.split()[1:3])
            assert abs(a) <= 32768 and abs(b) <= 32768
            assert int(command.split()[3]) == min(3000,int(command.split()[4]))
            assert int(command.split()[4]) <= 10000
            if self.interrupt:
                self.position[0] += a // 2
                self.position[1] += b // 2
                self.cancel.set()
                raise ValueError('STOPPED')
            self.position[0] += a
            self.position[1] += b
            return Frame('DONE', 1, 'MOTION')
        return Frame('ACK', 1, command)


class HomeTests(unittest.TestCase):
    def setUp(self):
        self.link = Link()
        self.home = DiagnosticHome()
        self.cancel = threading.Event()
        self.home.register(self.link)
    def run_home(self):
        return self.home.run(self.link, self.cancel, lambda: self.link.clock)
    def test_signed_axes_and_both(self):
        for point in ([100, 0], [-100, 0], [0, 100], [0, -100], [70000, -90000]):
            with self.subTest(point=point):
                self.link.position = list(point)
                self.run_home()
                self.assertEqual(self.link.position, [0, 0])
                self.assertEqual(self.home.status, 'Homing Completed')
    def test_selected_home_maximum_caps_start(self):
        for maximum in (1000,3000,10000,20000):
            self.link.position = [100,-100]
            self.link.commands.clear()
            self.home.run(self.link,self.cancel,lambda: self.link.clock,maximum=maximum)
            command=next(c for c in self.link.commands if c.startswith('MTEST_RETURN'))
            self.assertEqual(command.split()[3:6],
                             [str(min(3000,maximum)),str(min(10000,maximum)),'4800'])

    def test_already_home(self):
        self.run_home()
        self.assertFalse(any(c.startswith('MTEST_RETURN') for c in self.link.commands))
    def test_invalid(self):
        self.home.invalidate()
        with self.assertRaises(ValueError): self.run_home()
        self.assertNotIn('ARM', self.link.commands)
    def test_reboot_and_fault(self):
        for field in ('boot', 'generation'):
            self.home.register(self.link)
            setattr(self.link, field, getattr(self.link, field)+1)
            with self.assertRaises(ValueError): self.run_home()
            self.assertIsNone(self.home.reference)
    def test_stop_preserves_reliable_interrupted_position(self):
        self.link.position = [1000, -1000]
        self.link.cancel = self.cancel
        self.link.interrupt = True
        with self.assertRaises(ValueError): self.run_home()
        self.assertEqual(self.link.position, [500, -500])
        self.assertIsNotNone(self.home.reference)
        self.link.interrupt = False
        self.cancel.clear()
        self.run_home()
        self.assertEqual(self.link.position, [0, 0])
    def test_overall_timeout_across_segments(self):
        self.link.position = [100000, -100000]
        original = self.link.request
        def slow(command, **kwargs):
            result = original(command, **kwargs)
            if command.startswith('MTEST_RETURN'): self.link.clock += 16
            return result
        self.link.request = slow
        with self.assertRaises(TimeoutError): self.run_home()
        self.assertEqual(self.home.status, 'Homing Timeout')
        self.assertEqual(self.link.commands[-1], 'STOP')
        self.assertIsNone(self.home.reference)
    def test_communication_loss(self):
        self.link.request = lambda *a, **k: (_ for _ in ()).throw(OSError('Disconnected'))
        with self.assertRaises(OSError): self.run_home()
        self.assertIsNone(self.home.reference)
    def test_repeated_release_keeps_estimate(self):
        for _ in range(3):
            self.link.position[0] += 123
            self.link.request('STOP')
            self.home.read(self.link)
            self.assertIsNotNone(self.home.reference)
        self.run_home()
        self.assertEqual(self.link.position, [0, 0])



class ImmediateExecutor:
    def submit(self, fn, *args, **kwargs):
        from concurrent.futures import Future
        future = Future()
        try: future.set_result(fn(*args, **kwargs))
        except BaseException as exc: future.set_exception(exc)
        return future


class DiagnosticLink(Link):
    def __init__(self):
        super().__init__()
        self.steps = [0, 0]
    def request(self, command, **kwargs):
        if command == 'STATUS':
            return Frame('STATUS', 1, 'armed=0 moving=0 magnet=0 fault=NONE origin=0')
        if command == 'MOTOR_STATUS':
            return Frame('STATUS', 1, 'required=127 config=0 enabled=0 moving=0 origin=0 test=1')
        if command == 'MTEST_STATUS':
            return Frame('STATUS', 1, 'available=1 enabled=0 busy=0 failed=0 limit=65535 reference=1')
        if command.startswith('MTEST_AXIS'):
            step = self.steps[command.endswith('B')]
            return Frame('STATUS', 1, f'requested={step} issued={abs(step)} remaining=0 sps=0 dir={1 if step>0 else -1 if step<0 else 0} busy=0')
        if command.startswith('MOTOR_TEST'):
            self.steps = list(map(int, command.split()[1:3]))
            self.position = [p+s for p, s in zip(self.position, self.steps)]
            return Frame('DONE', 1, 'MOTION')
        return super().request(command, **kwargs)


class ReadinessTests(unittest.TestCase):
    def test_advanced_direction_release_and_recovery(self):
        from motor_diagnostics import MotorDiagnostics
        executor = ImmediateExecutor()
        link = DiagnosticLink()
        diagnostic = MotorDiagnostics(executor, executor)
        diagnostic.simple_session = True
        diagnostic.enter(link)
        diagnostic.update(link)
        diagnostic.home_action(set_home=True)
        for steps in ([8192, 0], [-200, 0], [0, -300], [0, 100]):
            diagnostic.run(dict(steps=list(steps), start=6000, maximum=10000,
                                acceleration=4800, hardware_confirmed=True, hold=True))
            diagnostic.update(link)
            diagnostic.stop(link)
            diagnostic.update(link)
            self.assertTrue(diagnostic.authorized)
            self.assertEqual(diagnostic.phase, 'idle')
            self.assertIsNotNone(diagnostic.home.reference)
        diagnostic.home_action()
        diagnostic.update(link)
        self.assertEqual(link.position, [0, 0])
        self.assertEqual(diagnostic.home.status, 'Homing Completed')

if __name__ == '__main__': unittest.main()
