import tempfile
import unittest
from pathlib import Path
from test_diagnostic_home import ImmediateExecutor
from scb_link import Frame
from game_store import GameStore
from ui_service import UiCore
from board_game import square
from setup_leds import OFF, WHITE, PURPLE, RED


class SetupFeedbackTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        store=GameStore(Path(temp.name)/'players.sqlite3');self.addCleanup(store.close)
        store.player=lambda i:dict(id=i,name=str(i))
        self.core=UiCore(store,now=lambda:10.)
        for pool in (self.core.io,self.core.motion_io,self.core.led_io,self.core.stop_io,
                     self.core.session.worker,self.core.session.coach_worker):
            self.addCleanup(pool.shutdown)
        self.core.led_io=ImmediateExecutor()
        class Link:
            def __init__(self):self.commands=[]
            def request(self,c,**kwargs):self.commands.append(c);return Frame('ACK',1,c)
        self.core.link=Link()
        self.core.handle(dict(cmd='prepare',mode='pvp',white_id=1,black_id=2,human='w',minutes=0,
                              starting_position='custom',fen='4k3/3p4/8/8/8/8/4P3/4K3 w - - 0 1'))
        self.addCleanup(lambda:self.core.session.game.close())
        self.core.session.connected=True
        self.core.session.on_board(0)
        self.core.board_status=dict(fault='NONE',armed='0',moving='0',magnet='0')
    def drain(self):
        for _ in range(140):self.core.feedback_update()
    def test_page_enable_recovers_and_outputs_missing_piece_colors(self):
        self.core.refresh_setup_feedback()
        self.assertIn('disabled',self.core.setup_led_reason)
        self.core.handle(dict(cmd='setup_leds',enabled=True))
        self.drain()
        self.assertEqual(self.core.setup_led_reason,'')
        self.assertEqual(self.core.setup_leds.known[square('e2')],WHITE)
        self.assertEqual(self.core.setup_leds.known[square('d7')],PURPLE)
        # A lost page-visibility flag can be restored without preparing another game.
        self.core.setup_page=False;self.drain()
        self.core.handle(dict(cmd='setup_leds',enabled=True));self.drain()
        self.assertEqual(self.core.setup_leds.known[square('e2')],WHITE)
        self.assertTrue(self.core.state()['setup_leds']['page_enabled'])
    def test_sensor_updates_clear_placed_piece_without_clearing_black_hint(self):
        self.core.handle(dict(cmd='setup_leds',enabled=True));self.drain()
        self.core.session.on_board((1<<square('e2'))|(1<<square('a3')));self.drain()
        self.assertEqual(self.core.setup_leds.known[square('e2')],OFF)
        self.assertEqual(self.core.setup_leds.known[square('d7')],PURPLE)
        self.assertEqual(self.core.setup_leds.known[square('a3')],RED)
    def test_block_reasons_are_reported_without_bypassing_protections(self):
        self.core.handle(dict(cmd='setup_leds',enabled=True))
        self.core.motor_diagnostics.owned=True
        self.core.refresh_setup_feedback()
        self.assertEqual(self.core.setup_led_reason,'Exit Motor Test first')
        self.assertIsNone(self.core.setup_leds.target)
        self.core.motor_diagnostics.owned=False
        self.core.board_status['magnet']='1';self.core.refresh_setup_feedback()
        self.assertIn('idle',self.core.setup_led_reason)
        self.core.board_status['magnet']='0';self.core.session.board_at=None
        self.core.refresh_setup_feedback()
        self.assertIn('fresh',self.core.setup_led_reason)


if __name__=='__main__':unittest.main()
