"""Production rules/SQLite/dispatcher with software inputs; no hardware proof."""
from concurrent.futures import Future
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import player_guidance_tests
from guidance_tests import FeedbackProbe
from board_game import expected_occupancy
import ui_hardware_tests


def answer(s, move):
    future = Future()
    s.search, s.search_key, s.search_role = future, (s.generation, s.game.fen()), 'computer'
    future.set_result(move)
    s.poll_search()


class ComputerFeedbackTests(unittest.TestCase):
    make = player_guidance_tests.PlayerGuidanceTests.make

    def snapshot(self, h):
        s = h.s
        return (s.game.fen(), list(s.game.move_history), s.clock_values(),
                list(h.store.db.iterdump()))

    def test_sides_preferences_and_starting_positions(self):
        for human in ('w', 'b'):
            for guidance in (False, True):
                for custom in (False, True):
                    with self.subTest(human=human, guidance=guidance, custom=custom):
                        side = 'b' if human == 'w' else 'w'
                        fen = f'K6k/8/8/8/8/8/P7/6N1 {side} - - 0 1' if custom else None
                        h = self.make('pvc', human=human, fen=fen, guidance_human=guidance)
                        s = h.s
                        if not custom and human == 'w':
                            h.move('e2e4')
                        move = s.game.legal_moves()[0]
                        before = self.snapshot(h)
                        answer(s, move)
                        mark = f'MARK {move[:2]} {move[2:4]} LEGAL'
                        self.assertEqual(s.feedback_command, mark)
                        self.assertEqual(before, self.snapshot(h))
                        h.lift(move[:2])
                        self.assertEqual(s.feedback_command, mark)
                        self.assertEqual(s.legal_destinations, [])
                        self.assertFalse(s.commit(move))  # Incomplete physical placement.
                        self.assertEqual(s.feedback_command, mark)
                        self.assertEqual(before, self.snapshot(h))
                        h.move(move)
                        self.assertEqual(s.game.move_history[-1], move)
                        self.assertIsNone(s._computer_instruction)
                        s.pause()  # Accepted MARK is no longer pending-owned.
                        self.assertEqual(s.feedback_command, mark)

    def test_rejection_red_priority_and_restoration(self):
        h = self.make('pvc', human='b'); s = h.s
        answer(s, 'e2e4')
        before = self.snapshot(h)
        h.move('e2e5')
        self.assertTrue(s.restore)
        for _ in range(3):
            s.refresh_computer_feedback()
            self.assertEqual(s.feedback_command, 'MARK e2 e5 ILLEGAL')
        self.assertEqual(before, self.snapshot(h))
        s.on_board(h.mask())
        self.assertFalse(s.restore)
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        h.move('d2d4')  # Legal chess move, but not the requested computer move.
        self.assertTrue(s.restore)
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        self.assertEqual(before, self.snapshot(h))
        s.on_board(h.mask())
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        h.move('e2e4')
        self.assertEqual(s.game.move_history, ['e2e4'])

    def test_pause_disconnect_stale_and_end(self):
        for action in ('pause', 'disconnect', 'stale', 'end'):
            with self.subTest(action=action):
                h = self.make('pvc', human='b'); s = h.s
                answer(s, 'e2e4')
                if action == 'pause': s.pause()
                elif action == 'disconnect': s.connection(False)
                elif action == 'stale': h.clock.value += 3; s.tick()
                else: s.end()
                self.assertEqual(s.feedback_command, 'LED_CLEAR')
                s.refresh_computer_feedback()
                self.assertEqual(s.feedback_command, 'LED_CLEAR')
                if action != 'end':
                    s.connection(True); s.on_board(h.mask()); s.resume()
                    self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')

    def test_position_change_and_invalid_search(self):
        h = self.make('pvc', human='b'); s = h.s
        answer(s, 'e2e5')
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        answer(s, 'e2e4')
        s.generation += 1
        s.refresh_computer_feedback()
        self.assertEqual(s.feedback_command, 'LED_CLEAR')

    def test_changed_fen_and_stale_search_cannot_reappear(self):
        h = self.make('pvc', human='b'); s = h.s
        answer(s, 'e2e4')
        # Artificial position change is a software invalidation test only.
        self.assertTrue(s.game.play('d2d4'))
        s.refresh_computer_feedback()
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        self.assertIsNone(s._computer_instruction)
        future = Future()
        s.search, s.search_key, s.search_role = future, (s.generation - 1, s.game.fen()), 'computer'
        future.set_result('e7e5'); s.poll_search()
        self.assertEqual(s.feedback_command, 'LED_CLEAR')

    def test_paused_search_and_existing_red_warning(self):
        h = self.make('pvc', human='b'); s = h.s
        s.pause(); answer(s, 'e2e4')
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        self.assertEqual(s.computer_move, '')
        s.on_board(h.mask()); s.resume(); s.poll_search()
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        h.move('e2e5')
        s.pause(); s.connection(False); s.refresh_computer_feedback()
        self.assertEqual(s.feedback_command, 'MARK e2 e5 ILLEGAL')

    def test_checkmate_clears_pending_instruction(self):
        h = self.make('pvc', human='w'); s = h.s
        h.move('f2f3'); answer(s, 'e7e5'); h.move('e7e5')
        h.move('g2g4'); answer(s, 'd8h4')
        self.assertEqual(s.feedback_command, 'MARK d8 h4 LEGAL')
        h.move('d8h4'); s.refresh_computer_feedback()
        self.assertFalse(s.active)
        self.assertEqual(s.result, '0-1')
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        self.assertIsNone(s._computer_instruction)
        s.refresh_computer_feedback()
        self.assertEqual(s.feedback_command, 'LED_CLEAR')

    def test_fallback_preference_and_actual_motion(self):
        h = self.make('pvc', human='b', automated_movement=True); s = h.s
        answer(s, 'e2e4')
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        s.begin_motion('e2e4')
        s.refresh_computer_feedback()
        self.assertTrue(s.motion_active)
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        s.finish_motion('e2e4', expected_occupancy(s.game.fen(), 'e2e4'))
        self.assertEqual(s.game.move_history, ['e2e4'])
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        s.pause(); self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')

    def test_special_move_instructions_and_confirmation_unchanged(self):
        fixtures = (
            ('4k3/8/8/8/8/8/8/4K2R w K - 0 1', 'e1g1', False),
            ('7k/P7/8/8/8/8/8/7K w - - 0 1', 'a7a8q', True),
            ('7k/8/8/8/8/2p5/1P6/7K w - - 0 1', 'b2c3', False),
        )
        for fen, move, promotion in fixtures:
            with self.subTest(move=move):
                h = self.make('pvc', human='b', fen=fen, automated_movement=True); s = h.s
                answer(s, move)
                mark = f'MARK {move[:2]} {move[2:4]} LEGAL'
                self.assertEqual(s.feedback_command, mark)
                action = s.computer_action()
                self.assertFalse(action['automatic_eligible'])
                self.assertTrue(action['steps'])
                h.lift(move[:2]); self.assertEqual(s.feedback_command, mark)
                s.on_board(expected_occupancy(s.game.fen(), move))
                s.event('MOVE ' + move)
                if promotion:
                    self.assertEqual(s.game.move_history, [])
                    self.assertEqual(s.feedback_command, mark)
                    self.assertTrue(s.commit(move, explicit=True))
                self.assertEqual(s.game.move_history, [move])

    def test_dispatch_deduplicates_and_serializes_newer_feedback(self):
        h = self.make('pvc', human='b'); s = h.s
        probe = FeedbackProbe(s)
        pending = Future()
        probe.core.led_io.submit = lambda call: pending
        answer(s, 'e2e4'); probe.update()
        self.assertIs(probe.core.led_job, pending)
        h.move('e2e5')
        probe.update()
        self.assertIs(probe.core.led_job, pending)  # Never a second LED request.
        pending.set_result(None)
        def submit(call):
            future = Future(); future.set_result(call()); return future
        probe.core.led_io.submit = submit
        probe.update(); probe.update()
        self.assertEqual(probe.sent, ['MARK e2 e5 ILLEGAL'])
        s.on_board(h.mask()); probe.update(); probe.update()
        self.assertEqual(probe.sent, ['MARK e2 e5 ILLEGAL', 'MARK e2 e4 LEGAL'])

    def test_other_modes_never_own_computer_feedback(self):
        for mode in ('pvp', 'coach'):
            h = self.make(mode); s = h.s
            s.feedback_command = 'MARK a2 a4 LEGAL'
            s.refresh_computer_feedback()
            self.assertEqual(s.feedback_command, 'MARK a2 a4 LEGAL')
            self.assertIsNone(s._computer_instruction)


class OwnershipTests(unittest.TestCase):
    setUp = ui_hardware_tests.HardwareFlowTests.setUp
    tearDown = ui_hardware_tests.HardwareFlowTests.tearDown

    def test_service_suppresses_pending_feedback_for_each_owner(self):
        s = self.s
        s.maybe_search = lambda **kwargs: None
        s.prepare('pvc', 1, 2, 'b', 0)
        s.on_board(self.link.mask); s.check(); s.start(True)
        answer(s, 'e2e4')
        # Verify service-level ownership gates using its real update/dispatcher.
        from unittest.mock import patch
        from types import SimpleNamespace
        for owner in ('led_diagnostics', 'motor_diagnostics'):
            with self.subTest(owner=owner):
                owned = SimpleNamespace(owned=True, update=lambda *a, **kw: None)
                with patch.object(self.core, owner, owned):
                    self.core.update()
                    self.assertEqual(s.feedback_command, 'LED_CLEAR')
                self.core.update()
                self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')
        self.core.fault = 'Test latched fault'
        self.core.update()
        self.assertEqual(s.feedback_command, 'LED_CLEAR')


if __name__ == '__main__':
    unittest.main()
