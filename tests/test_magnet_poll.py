import queue
import tempfile
import unittest
from concurrent.futures import Future
from pathlib import Path
from test_diagnostic_home import ImmediateExecutor
from test_magnet_toggle import MagnetLink
from game_store import GameStore
from ui_service import UiCore


class MagnetPollTests(unittest.TestCase):
    def core(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        store=GameStore(Path(temp.name)/'players.sqlite3');self.addCleanup(store.close)
        self.clock=10.
        core=UiCore(store,now=lambda:self.clock)
        for pool in (core.io,core.motion_io,core.led_io,core.stop_io,
                     core.session.worker,core.session.coach_worker):
            self.addCleanup(pool.shutdown)
        core.last_ports=self.clock
        core.feedback_update=lambda:None
        link=MagnetLink();link.events=queue.Queue();link._failure=None;core.link=link
        diagnostic=core.motor_diagnostics
        diagnostic.io=diagnostic.stop_io=ImmediateExecutor()
        diagnostic.simple_session=True;diagnostic.enter(link);diagnostic.update(link)
        return core,link,diagnostic

    def test_manual_on_survives_repeated_one_second_service_polls(self):
        core,link,diagnostic=self.core()
        diagnostic.set_magnet(True)
        # Poll may finish before the short ON future has been consumed by update.
        for _ in range(20):
            result=core.poll_board()
            self.assertFalse(result['owned_motion'])
            self.assertTrue(result['owned_manual_magnet'])
            future=Future();future.set_result(result)
            core.job=future;core.job_kind='poll';core.last_poll=self.clock
            core.update()
            self.assertEqual(core.fault,'')
            self.assertTrue(link.on)
            self.assertTrue(diagnostic.magnet_active)
            self.clock+=1;core.last_ports=self.clock
        diagnostic.set_magnet(False);diagnostic.update(link)
        self.assertFalse(core.poll_board()['owned_manual_magnet'])
        self.assertFalse(link.on)
        diagnostic.set_magnet(True);diagnostic.update(link)
        diagnostic.stop(link);diagnostic.update(link)
        self.assertFalse(link.on)

    def test_unowned_faulted_or_moving_outputs_are_not_exempt(self):
        core,link,diagnostic=self.core()
        diagnostic.set_magnet(True);diagnostic.update(link)
        row=core.poll_board()['status']
        for key,value in (('manual_magnet','0'),('fault','GPIO'),('moving','1')):
            self.assertFalse(diagnostic.owns_manual_magnet(dict(row,**{key:value})))
        diagnostic.owned=False
        self.assertFalse(diagnostic.owns_manual_magnet(row))


if __name__=='__main__':unittest.main()
