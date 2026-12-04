import tempfile
import unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import one_shot
from motor_diagnostics import MotorDiagnostics
from test_diagnostic_home import ImmediateExecutor
from test_magnet_toggle import MagnetLink


class OneShotTests(unittest.TestCase):
    def test_default_distance_and_bounds(self):
        chunks=one_shot.segments(one_shot.DEFAULTS)
        self.assertEqual(sum(chunks),round(105*8192/7))
        self.assertTrue(all(n<=32768 for n in chunks))
        with self.assertRaises(ValueError):
            one_shot.segments(dict(one_shot.DEFAULTS,start=1))

    def test_saved_parameters_reload_independently(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'one_shot.json'
            updated=dict(one_shot.DEFAULTS,pulses=120000)
            one_shot.save(path,updated)
            self.assertEqual(one_shot.load(path),updated)

    def test_segmented_up_preserves_manual_magnet_and_stop(self):
        immediate=ImmediateExecutor();link=MagnetLink()
        diagnostic=MotorDiagnostics(immediate,immediate)
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        diagnostic.set_magnet(True);diagnostic.update(link)
        diagnostic.run(dict(operation='one_shot',hardware_confirmed=True))
        diagnostic.update(link)
        self.assertTrue(diagnostic.last_run['completed'])
        self.assertEqual(diagnostic.last_run['steps'],[-122880,0])
        self.assertEqual(link.position,[-122880,0])
        self.assertTrue(link.on)
        diagnostic.stop(link,exit_mode=True);diagnostic.update(link)
        self.assertFalse(link.on)

    def test_magnet_can_toggle_during_one_shot(self):
        import threading
        started=threading.Event();resume=threading.Event()
        class Link(MagnetLink):
            def request(self,command,**kwargs):
                if command.startswith('MOTOR_TEST'):
                    started.set()
                    if not resume.wait(2): raise TimeoutError('test worker blocked')
                return super().request(command,**kwargs)
        link=Link();immediate=ImmediateExecutor()
        with ThreadPoolExecutor(max_workers=1) as motion:
            diagnostic=MotorDiagnostics(immediate,immediate,motion)
            diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
            diagnostic.run(dict(operation='one_shot',hardware_confirmed=True))
            try:
                self.assertTrue(started.wait(1))
                diagnostic.set_magnet(True);diagnostic.update(link)
                self.assertTrue(link.on)
                diagnostic.set_magnet(False);diagnostic.update(link)
                self.assertFalse(link.on)
            finally: resume.set()
            diagnostic.run_future.result(timeout=2);diagnostic.update(link)
            self.assertTrue(diagnostic.last_run['completed'])
