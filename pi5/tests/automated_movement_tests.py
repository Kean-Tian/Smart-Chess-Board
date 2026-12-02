"""Preference/readiness regressions: real rules/SQLite, no physical connection."""
from concurrent.futures import Future
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guidance_tests import Harness, COMPACT
from position_presets import PRESETS
from ui_service import UiCore


class AutomatedMovementTests(unittest.TestCase):
    def make(self, mode='pvc', human='w', fen=None, saved=False, **settings):
        h = Harness(fen, saved=saved)
        self.addCleanup(h.close)
        s = h.s; s.end()
        s.maybe_search = lambda **kwargs: None  # Settings tests never launch Stockfish/network.
        core = UiCore(h.store, session=s, automatic_motion=True)
        self.addCleanup(core.close)
        core.handle(dict(cmd='prepare', mode=mode, human=human, white_id=1, black_id=2, minutes=5,
                         coach_white=False, coach_black=False,
                         starting_position='custom' if fen else 'traditional', fen=fen, **settings))
        s.on_board(h.mask()); s.check(); s.start(True)
        return h, core

    def accepted(self, h):
        s = h.s
        return (s.game.fen(), s.game.move_history[:], s.clock_values(), s.last_tick,
                s.active, s.paused, s.restore, s.guidance_sides.copy(), s.feedback_command,
                [tuple(r) for r in h.store.db.execute('SELECT * FROM games ORDER BY id')],
                [tuple(r) for r in h.store.db.execute('SELECT * FROM game_moves ORDER BY game_id,ply')])

    def test_defaults_off_and_all_modes_export_no_ready_claim(self):
        for mode in ('pvp', 'pvc', 'coach'):
            with self.subTest(mode=mode):
                h, core = self.make(mode)
                self.assertFalse(core.state()['automated_movement'])
                self.assertFalse(core.state()['automated_movement_ready'])
                self.assertEqual(core.state()['automated_movement_status'], 'Manual execution.')
                if mode != 'pvc':
                    with self.assertRaises(ValueError): core.handle(dict(cmd='automated_movement', enabled=True))
                    h.s.end()
                    with self.assertRaises(ValueError): h.s.prepare(mode, 1, 2, 'w', 5, automated_movement=True)

    def test_traditional_custom_builtin_and_saved_with_either_human(self):
        for fen, saved in ((None, False), (PRESETS[1]['fen'], False), (COMPACT, True)):
            for human in ('w', 'b'):
                with self.subTest(fen=fen, human=human):
                    h, core = self.make(human=human, fen=fen, saved=saved, automated_movement=True,
                                        guidance_human=True)
                    state = core.state()
                    self.assertTrue(state['automated_movement'])
                    self.assertTrue(state['guidance_human'])
                    self.assertFalse(state['automated_movement_ready'])
                    self.assertIn('Not ready', state['automated_movement_status'])
                    self.assertEqual(state['human'], human)

    def test_runtime_toggle_changes_only_preference_no_motion(self):
        h, core = self.make(guidance_human=True)
        before = self.accepted(h)
        with patch.object(core.motion_io, 'submit', side_effect=AssertionError('Unexpected physical request')):
            for value in (True, False, True):
                core.handle(dict(cmd='automated_movement', enabled=value))
                self.assertEqual(self.accepted(h), before)
                self.assertEqual(core.state()['automated_movement'], value)
                self.assertIsNone(core.motion_job)
        self.assertIsNone(core.link)

    def test_guidance_independent_with_current_lift(self):
        h, core = self.make(guidance_human=True)
        h.lift('g1'); command = h.s.feedback_command
        core.handle(dict(cmd='automated_movement', enabled=True))
        self.assertEqual(h.s.feedback_command, command)
        self.assertEqual(h.s.legal_destinations, ['f3', 'h3'])
        core.handle(dict(cmd='guidance', side='w', enabled=False))
        self.assertTrue(h.s.automated_movement)
        core.handle(dict(cmd='automated_movement', enabled=False))
        self.assertFalse(h.s.guidance_sides['w'])

    def test_real_readiness_blocks_even_legacy_runtime_optin_and_fake_claims(self):
        h, core = self.make(automated_movement=True)
        h.move('e2e4'); h.s.computer_move = 'e7e5'
        class NoCommands:
            def request(self, *args, **kwargs): raise AssertionError('Must not reach any serial request')
            def close(self): pass
        core.link = NoCommands()
        before = self.accepted(h)
        with patch.object(core.motion_io, 'submit', side_effect=AssertionError('Must not dispatch movement')):
            with self.assertRaisesRegex(ValueError, 'Not ready'):
                core.handle(dict(cmd='execute_computer', move='e7e5', ready=True,
                                 calibration_verified=True, path_clearance_verified=True))
        self.assertEqual(self.accepted(h), before)
        self.assertIsNone(core.motion_job); self.assertFalse(h.s.motion_active)
        self.assertTrue(core.automatic_motion)
        state = core.state()['automated_movement_readiness']
        self.assertFalse(state['motion_integration_verified'])
        self.assertFalse(state['calibration_verified']); self.assertFalse(state['path_clearance_verified'])
        core.link = None

    def test_off_blocks_execution_and_manual_acceptance_is_unchanged(self):
        h, core = self.make()
        h.move('e2e4'); h.s.computer_move = 'e7e5'
        with self.assertRaisesRegex(ValueError, 'OFF'):
            core.handle(dict(cmd='execute_computer', move='e7e5'))
        action = h.s.computer_action()
        self.assertEqual(action['execution'], 'manual')
        self.assertIn('Move your piece from e7 to e5.', action['steps'])
        h.move('e7e5')
        self.assertEqual(h.s.game.move_history, ['e2e4', 'e7e5'])
        self.assertEqual(h.s.feedback_command, 'MARK e7 e5 LEGAL')

    def test_on_still_preserves_manual_execution_fallback(self):
        h, core = self.make(automated_movement=True)
        h.move('e2e4'); h.s.computer_move = 'e7e5'; h.move('e7e5')
        self.assertEqual(h.s.game.move_history, ['e2e4', 'e7e5'])
        self.assertTrue(h.s.automated_movement)
        self.assertFalse(core.state()['automated_movement_ready'])

    def test_pending_motion_and_stopping_lock_setting_without_cancel(self):
        h, core = self.make()
        for attr in ('motion_job', 'stop_job'):
            future = Future(); setattr(core, attr, future)
            with self.assertRaisesRegex(ValueError, 'finish'):
                core.handle(dict(cmd='automated_movement', enabled=True))
            self.assertFalse(h.s.automated_movement)
            self.assertFalse(core.motion_cancel.is_set()); self.assertFalse(future.cancelled())
            future.set_result(None); setattr(core, attr, None)
        h.s.motion_active = True
        with self.assertRaises(ValueError): core.handle(dict(cmd='automated_movement', enabled=True))
        self.assertTrue(h.s.motion_active)
        h.s.motion_active = False

    def test_preferences_survive_pause_disconnect_and_reset_for_new_game(self):
        h, core = self.make(automated_movement=True)
        h.s.pause(); h.s.connection(False); h.s.connection(True)
        h.s.on_board(h.mask()); h.s.resume()
        self.assertTrue(h.s.automated_movement)
        h.s.end(); h.s.prepare('pvc', 1, 2, 'w', 5)
        self.assertFalse(h.s.automated_movement)

    def test_invalid_values_do_not_mutate_settings(self):
        h, core = self.make()
        for value in (None, 1, 'on', []):
            with self.assertRaises(ValueError): core.handle(dict(cmd='automated_movement', enabled=value))
        self.assertFalse(h.s.automated_movement)
        h.s.end()
        with self.assertRaises(ValueError): h.s.prepare('pvc', 1, 2, 'w', 5, automated_movement='on')


if __name__ == '__main__': unittest.main()
