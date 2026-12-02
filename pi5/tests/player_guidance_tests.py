"""Per-player settings with production rules/SQLite; software observations only."""
from concurrent.futures import Future
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_tests import Harness, COMPACT
from board_game import expected_occupancy, square
from position_presets import PRESETS
from ui_service import UiCore


class PlayerGuidanceTests(unittest.TestCase):
    def make(self, mode='pvp', human='w', fen=None, saved=False, **settings):
        h = Harness(fen, saved=saved)
        self.addCleanup(h.close)
        s = h.s
        s.end()
        # Guidance tests control computer candidates separately; existing backend
        # suites exercise the actual Stockfish process and automatic executor.
        s.maybe_search = lambda **kwargs: None
        s.prepare(mode, 1, 2, human, 5, starting_position='custom' if fen else 'traditional',
                  fen=fen, coach_white=False, coach_black=False, **settings)
        s.on_board(h.mask()); self.assertTrue(s.check()); s.start(True)
        return h

    def assert_guide(self, h, source, destinations, enabled):
        h.lift(source)
        expected = destinations if enabled else []
        self.assertEqual(h.s.legal_destinations, expected)
        self.assertEqual(h.s.legal_source, source if enabled else '')
        self.assertEqual(h.s.guidance, enabled)
        self.assertEqual(h.s.feedback_command.startswith('GUIDE '), enabled)

    def test_all_four_pvp_combinations_follow_accepted_turn(self):
        for white in (False, True):
            for black in (False, True):
                with self.subTest(white=white, black=black):
                    h = self.make(guidance_white=white, guidance_black=black)
                    self.assert_guide(h, 'g1', ['f3', 'h3'], white)
                    h.s.on_board(h.mask()); h.move('e2e4')
                    self.assertEqual(h.s.feedback_command, 'MARK e2 e4 LEGAL')
                    self.assertEqual(h.s.guidance, black)
                    self.assert_guide(h, 'g8', ['f6', 'h6'], black)
                    h.s.on_board(h.mask()); h.move('e7e5')
                    self.assertEqual(h.s.guidance, white)
                    self.assertEqual(h.s.guidance_sides, {'w': white, 'b': black})

    def test_rejection_and_ambiguity_do_not_switch_preferences(self):
        h = self.make(guidance_white=True, guidance_black=False); s = h.s
        h.lift('e2')
        s.on_board((h.mask() & ~(1 << square('e2'))) | (1 << square('e5')))
        s.event('MOVE e2e5')
        self.assertTrue(s.guidance); self.assertEqual(s.game.move_history, [])
        s.set_guidance(False, 'b')
        self.assertEqual(s.feedback_command, 'MARK e2 e5 ILLEGAL')
        s.on_board(h.mask()); h.lift('e2'); s.event('AMBIGUOUS MULTI_SQUARE')
        h.move('e2e4')
        self.assertTrue(s.guidance); self.assertEqual(s.game.move_history, [])
        s.commit('e2e4', explicit=True)
        self.assertFalse(s.guidance)
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')

    def test_inactive_toggle_preserves_current_guide_and_hint_job(self):
        h = self.make(guidance_white=True); s = h.s; h.lift('g1')
        command = s.feedback_command
        future = Future(); key = (s.generation, s.game.fen())
        s.search, s.search_key, s.search_role = future, key, 'hint'
        s.set_guidance(True, 'b'); s.set_guidance(False, 'b')
        self.assertEqual((s.legal_source, s.legal_destinations), ('g1', ['f3', 'h3']))
        self.assertEqual(s.feedback_command, command)
        self.assertIs(s.search, future); self.assertEqual(s.search_key, key)
        future.set_result('g1f3'); s.poll_search()
        self.assertTrue(s.hint)

    def test_active_toggle_reuses_safe_mid_lift_and_invalidates_hint(self):
        h = self.make(guidance_black=True); s = h.s; h.lift('g1')
        self.assertEqual(s.legal_source, '')
        s.set_guidance(True, 'w'); self.assertEqual(s.legal_destinations, ['f3', 'h3'])
        future = Future(); s.search = future
        s.search_key, s.search_role = (s.generation, s.game.fen()), 'hint'
        s.set_guidance(False, 'w')
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        self.assertTrue(s.guidance_sides['b'])
        future.set_result('g1f3'); s.poll_search(); self.assertEqual(s.hint, '')
        s.set_guidance(True, 'w'); self.assertEqual(s.legal_source, '')
        s.on_board(h.mask()); h.lift('g1'); self.assertEqual(s.legal_source, 'g1')

    def test_human_white_on_off_and_no_computer_guide(self):
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                h = self.make('pvc', guidance_human=enabled); s = h.s
                self.assert_guide(h, 'g1', ['f3', 'h3'], enabled)
                s.on_board(h.mask()); h.move('e2e4')
                self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
                self.assertFalse(s.guidance)
                h.lift('g8'); self.assertEqual(s.legal_destinations, [])
                s.set_guidance(not enabled, 'w')
                self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
                self.assertFalse(s.guidance_sides['b'])
                s.on_board(h.mask()); s.computer_move = 'e7e5'; h.move('e7e5')
                self.assertEqual(s.game.move_history, ['e2e4', 'e7e5'])
                self.assertEqual(s.guidance, not enabled)

    def test_human_black_on_off_and_computer_move_validation(self):
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                h = self.make('pvc', human='b', guidance_human=enabled); s = h.s
                h.lift('g1'); self.assertEqual(s.legal_destinations, [])
                self.assertFalse(s.guidance); s.on_board(h.mask())
                s.computer_move = 'e2e4'; h.move('d2d4')
                self.assertTrue(s.restore); self.assertEqual(s.game.move_history, [])
                s.on_board(h.mask()); h.move('e2e4')
                self.assert_guide(h, 'g8', ['f6', 'h6'], enabled)
                self.assertFalse(s.guidance_sides['w'])
                s.on_board(h.mask()); h.move('e7e5')
                self.assertFalse(s.guidance)

    def test_pvc_active_human_runtime_toggle_and_red_warning(self):
        for human in ('w', 'b'):
            with self.subTest(human=human):
                h = self.make('pvc', human=human); s = h.s
                if human == 'b':
                    s.computer_move = 'e2e4'; h.move('e2e4')
                source, destinations = ('g1', ['f3', 'h3']) if human == 'w' else ('g8', ['f6', 'h6'])
                h.lift(source); self.assertEqual(s.legal_source, '')
                s.set_guidance(True, human)
                self.assertEqual(s.legal_destinations, destinations)
                s.set_guidance(False, human); self.assertEqual(s.feedback_command, 'LED_CLEAR')
                s.on_board(h.mask()); s.set_guidance(True, human); h.lift(source)
                illegal = source + ('g3' if human == 'w' else 'g6')
                s.on_board((h.mask() & ~(1 << square(source))) | (1 << square(illegal[2:])))
                s.event('MOVE ' + illegal)
                mark = s.feedback_command
                self.assertEqual(mark, f'MARK {source} {illegal[2:]} ILLEGAL')
                s.set_guidance(False, human)
                s.on_board(h.mask() & ~(1 << square(source)))
                self.assertEqual(s.feedback_command, mark); self.assertTrue(s.restore)
                s.on_board(h.mask()); self.assertFalse(s.restore)

    def test_computer_future_survives_inactive_human_toggle(self):
        h = self.make('pvc', human='b'); s = h.s
        future = Future(); key = (s.generation, s.game.fen())
        s.search, s.search_key, s.search_role = future, key, 'computer'
        s.set_guidance(True, 'b')
        self.assertIs(s.search, future); self.assertEqual(s.search_key, key)
        self.assertFalse(s.guidance); future.set_result('e2e4'); s.poll_search()
        self.assertEqual(s.computer_move, 'e2e4')
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        self.assertEqual(s.game.move_history, [])

    def test_custom_builtin_and_saved_positions(self):
        for fen, saved, source in ((PRESETS[1]['fen'], False, 'g1'), (COMPACT, True, 'a1')):
            with self.subTest(saved=saved):
                h = self.make(fen=fen, saved=saved, guidance_white=True)
                expected = sorted({m[2:4] for m in h.s.game.legal_moves() if m[:2] == source})
                self.assert_guide(h, source, expected, True)
                h.s.on_board(h.mask()); h.move(source + expected[0])
                self.assertFalse(h.s.guidance)
                self.assertEqual(h.s.game.fen().split()[1], 'b')
                self.assertEqual(h.store.review(h.s.game_id, 1)['move'], source + expected[0])

    def test_preferences_persist_across_lifecycle_but_new_prepare_defaults_off(self):
        h = self.make(guidance_white=True, guidance_black=False); s = h.s
        h.lift('g1'); s.pause()
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        s.connection(False); s.connection(True); s.on_board(h.mask()); s.resume()
        self.assertEqual(s.guidance_sides, {'w': True, 'b': False})
        s.on_board(h.mask()); s.event('LIFT g1'); self.assertEqual(s.legal_source, '')
        h.lift('g1'); h.move('e2e4')
        s.on_board(h.mask()); s.event('LIFT g1')
        self.assertEqual(s.legal_source, '')
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        s.end(); s.prepare('pvp', 1, 2, 'w', 5)
        self.assertEqual(s.guidance_sides, {'w': False, 'b': False})
        self.assertEqual(s.feedback_command, 'LED_CLEAR')

    def test_protocol_prepare_runtime_state_and_legacy_current_side_hint(self):
        h = self.make(); core = UiCore(h.store); self.addCleanup(core.close)
        core.handle(dict(cmd='prepare', mode='pvp', white_id=1, black_id=2, minutes=0,
                         guidance_white=True, guidance_black=False))
        s = core.session; s.connection(True); s.on_board(h.mask()); s.check(); s.start(True)
        core.handle(dict(cmd='guidance', side='b', enabled=True))
        self.assertEqual((core.state()['guidance_white'], core.state()['guidance_black']), (True, True))
        core.handle(dict(cmd='guidance', side='w', enabled=False))
        self.assertFalse(core.state()['guidance']); self.assertTrue(core.state()['guidance_black'])
        s.maybe_search = lambda **kwargs: None
        core.handle(dict(cmd='hint'))  # Existing Hint enables only the player to move.
        self.assertTrue(s.guidance_sides['w']); self.assertTrue(s.guidance_sides['b'])
        s.set_guidance(False, 'b'); core.handle(dict(cmd='hint'))
        self.assertFalse(s.guidance_sides['b'])
        s.end()
        core.handle(dict(cmd='prepare', mode='pvc', white_id=1, black_id=2, human='b', minutes=0,
                         guidance_white=True, guidance_black=True, guidance_human=True))
        self.assertEqual(s.guidance_sides, {'w': False, 'b': True})
        self.assertEqual(core.state()['human'], 'b'); self.assertTrue(core.state()['guidance_human'])
        core.handle(dict(cmd='guidance', side='b', enabled=False))
        self.assertFalse(core.state()['guidance_human'])
        with self.assertRaises(ValueError): core.handle(dict(cmd='guidance', side='w', enabled=True))

    def test_validation_legacy_prepare_and_coaching_unchanged(self):
        h = self.make(guidance=True); s = h.s
        self.assertEqual(s.guidance_sides, {'w': True, 'b': True})
        h.move('e2e4'); s.set_guidance(False)
        self.assertEqual(s.guidance_sides, {'w': True, 'b': False})
        for side in ('', 'human', 2):
            with self.assertRaises(ValueError): s.set_guidance(True, side)
        with self.assertRaises(ValueError): s.set_guidance('on', 'w')
        s.end()
        for key in ('guidance_white', 'guidance_black', 'guidance_human'):
            with self.assertRaises(ValueError): s.prepare('pvp', 1, 2, 'w', 5, **{key: 1})
        s.prepare('coach', 1, 2, 'w', 5, coach_white=False, coach_black=True,
                  guidance_white=True, guidance_black=True, guidance_human=True)
        self.assertEqual(s.guidance_sides, {'w': False, 'b': False})
        self.assertEqual(s.coaching, {'w': False, 'b': True})
        with self.assertRaises(ValueError): s.set_guidance(True, 'w')


if __name__ == '__main__': unittest.main()
