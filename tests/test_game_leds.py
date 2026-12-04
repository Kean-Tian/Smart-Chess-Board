import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pi5/app'))
from board_game import Game, fen_board, occupancy, expected_occupancy, square
from ui_game import GameSession
from game_leds import frame, send_frame, OFF, RED, PURPLE, YELLOW, captured_square
from board_coordinates import wire_command


class Store:
    def move(self,*args): pass
    def checkpoint(self,*args): pass


class LedTests(unittest.TestCase):
    def session(self,fen):
        s=GameSession(Store(),now=lambda: self.clock)
        s.game=Game(fen=fen);s.initial_fen=fen;s.starting_position='custom'
        s.active=s.connected=True;s.minutes=0;s.board_at=self.clock
        s.mask=occupancy(fen_board(fen));s.maybe_search=lambda: None
        self.addCleanup(s.worker.shutdown);self.addCleanup(s.coach_worker.shutdown)
        self.addCleanup(lambda:s.game.close())
        return s
    def setUp(self): self.clock=1.
    def guided(self,s,move):
        s.mode='pvc';s.human='b' if s.game.fen().split()[1]=='w' else 'w'
        s.computer_move=move;s._computer_instruction=(s.generation,s.game.fen(),move)
        s.refresh_computer_feedback()
    def test_stockfish_fresh_confirmation_clears(self):
        s=self.session('4k3/8/8/8/8/8/4P3/4K3 w - - 0 1')
        self.guided(s,'e2e4')
        self.assertEqual(frame(s)[square('e2')],(0,0,20))
        self.assertFalse(s.commit('e2e4'));self.assertIsNotNone(s._computer_mark)
        s.on_board(expected_occupancy(s.game.fen(),'e2e4'))
        self.assertEqual(frame(s),(OFF,)*64)
        s.refresh_computer_feedback();self.assertEqual(frame(s),(OFF,)*64)
    def test_correction_matches_screen_and_updates(self):
        s=self.session('4k3/8/8/8/8/8/4P3/4K3 w - - 0 1')
        s.mask^=1<<square('e2');s.mask|=1<<square('a3');s.ambiguous=True
        correction=s.board_correction()
        for name in correction['missing']+correction['unexpected']:
            self.assertEqual(frame(s)[square(name)],RED)
        s.on_board(s.mask & ~(1<<square('a3')))
        self.assertEqual(frame(s)[square('a3')],OFF)
        s.on_board(occupancy(fen_board(s.game.fen())))
        self.assertEqual(frame(s),(OFF,)*64)
    def test_check_and_resolution(self):
        s=self.session('4k3/8/8/8/8/8/4r3/4K3 w - - 0 1')
        self.assertEqual(s.game.status(),'Check.')
        self.assertEqual(frame(s)[square('e1')],YELLOW)
        s.mask=expected_occupancy(s.game.fen(),'e1d1');self.assertTrue(s.commit('e1d1'))
        self.assertNotIn(YELLOW,frame(s))
    def test_capture_guidance_and_clear(self):
        s=self.session('4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1')
        self.guided(s,'e4d5');self.assertEqual(frame(s)[square('d5')],PURPLE)
        s.mask=expected_occupancy(s.game.fen(),'e4d5');self.assertTrue(s.commit('e4d5'))
        self.assertNotIn(PURPLE,frame(s));self.assertEqual(frame(s),(OFF,)*64)
    def test_en_passant_guidance_and_flash(self):
        fen='4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 2'
        s=self.session(fen);self.guided(s,'e5d6')
        self.assertEqual(captured_square(fen,'e5d6'),square('d5'))
        self.assertEqual(frame(s)[square('d5')],PURPLE)
        self.assertEqual(frame(s)[square('d6')],(0,20,0))
        s=self.session(fen);s.mask=expected_occupancy(fen,'e5d6')
        self.assertTrue(s.commit('e5d6'));self.assertEqual(frame(s)[square('d5')],PURPLE)
        self.clock+=.9;self.assertEqual(frame(s)[square('d5')],OFF)
    def test_capture_flash_expires_and_reset_clears(self):
        s=self.session('4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1')
        s.mask=expected_occupancy(s.game.fen(),'e4d5');s.commit('e4d5')
        self.assertEqual(frame(s)[square('d5')],PURPLE)
        self.clock+=.9;self.assertEqual(frame(s)[square('d5')],(0,20,0))
        s.generation+=1;s.feedback_command='LED_CLEAR';self.assertEqual(frame(s),(OFF,)*64)
    def test_local_capture_guidance(self):
        s=self.session('4k3/8/8/3p4/4P3/8/8/4K3 w - - 0 1')
        s.legal_source='e4';s.legal_destinations=['d5'];s.feedback_command=f'GUIDE {1<<square("d5"):016X}'
        self.assertEqual(frame(s)[square('d5')],PURPLE)
    def test_priority_and_preserved_check(self):
        s=self.session('4k3/8/8/8/8/8/4r3/4K3 w - - 0 1')
        s.feedback_command='MARK e1 d1 LEGAL'
        self.assertEqual(frame(s)[square('e1')],YELLOW)
        s._capture_flash=(s.generation,s.game.fen(),square('e1'),self.clock+.8)
        self.assertEqual(frame(s)[square('e1')],PURPLE)
        s.ambiguous=True;s.mask^=1<<square('e1')
        self.assertEqual(frame(s)[square('e1')],RED)
        s.on_board(occupancy(fen_board(s.game.fen())))
        s._capture_flash=None;s.feedback_command='LED_CLEAR'
        self.assertEqual(frame(s)[square('e1')],YELLOW)
    def test_service_renders_without_clearing_other_layers(self):
        from types import SimpleNamespace
        from ui_service import UiCore
        from test_diagnostic_home import ImmediateExecutor
        from scb_link import Frame
        s=self.session('4k3/8/8/8/8/8/4r3/4K3 w - - 0 1')
        class Link:
            def __init__(self): self.commands=[]
            def request(self,c,**kwargs):
                self.commands.append(c);return Frame('ACK',1,c)
        link=Link()
        core=SimpleNamespace(led_job=None,setup_pending=False,setup_leds=None,
                             led_diagnostics=SimpleNamespace(owned=False),motor_diagnostics=SimpleNamespace(owned=False),motor_page=False,session=s,
                             link=link,led_sent=None,fault='',led_io=ImmediateExecutor())
        s.feedback_command='MARK a1 a2 LEGAL'
        UiCore.feedback_update(core);UiCore.feedback_update(core)
        self.assertIn('LED e1 20 20 0',link.commands)
        link.commands.clear();s.feedback_command='LED_CLEAR'
        UiCore.feedback_update(core);UiCore.feedback_update(core)
        self.assertEqual(link.commands,['LED a1 0 0 0','LED a2 0 0 0'])
        self.assertEqual(core.led_sent[square('e1')],YELLOW)

    def test_existing_colors_deltas_and_mapping(self):
        s=self.session('4k3/8/8/8/8/8/4P3/4K3 w - - 0 1')
        s.feedback_command='MARK e2 e4 LEGAL';old=frame(s)
        self.assertEqual(old[square('e2')],(0,0,20));self.assertEqual(old[square('e4')],(0,20,0))
        s.feedback_command='LED_CLEAR';desired=frame(s)
        class Link:
            def __init__(self): self.commands=[]
            def request(self,c,**kwargs):self.commands.append(wire_command(c))
        link=Link();send_frame(link,desired,old)
        self.assertEqual(link.commands,['LED e7 0 0 0','LED e5 0 0 0'])
        link.commands.clear();send_frame(link,old,old);self.assertEqual(link.commands,[])


if __name__=='__main__':unittest.main()
