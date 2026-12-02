"""Guidance regressions: real native rules/SQLite; emulated inputs, no hardware proof."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from concurrent.futures import Future
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from board_game import expected_occupancy, fen_board, occupancy, square
from game_store import GameStore
from position_presets import PRESETS, STANDARD_FEN
from ui_game import GameSession
from ui_service import UiCore
from user_position_presets import UserPositionPresets

BASELINE = Path(__file__).with_name('guidance_off_baseline.json')
COMPACT = '7k/8/8/8/8/8/P7/N5K1 w - - 0 1'  # Test fixture, not a product preset.


class Clock:
    value = 100.0
    def __call__(self): return self.value


class Harness:
    def __init__(self, fen=None, enabled=False, saved=False):
        self.temp = tempfile.TemporaryDirectory()
        self.store = GameStore(Path(self.temp.name) / 'test.sqlite3')
        for name in ('White test', 'Black test'):
            self.store.db.execute('INSERT INTO players(name) VALUES(?)', (name,))
        self.store.db.commit()
        if saved:
            library = UserPositionPresets(Path(self.temp.name) / 'position_presets.json')
            library.save('Saved regression', fen)
            fen = UserPositionPresets(library.path).page('user')['presets'][0]['fen']
        self.clock = Clock()
        def forbidden(*args): raise AssertionError('No engine/network allowed for local guidance')
        self.s = GameSession(self.store, now=self.clock, engine_factory=forbidden, coach_request=forbidden)
        self.s.connection(True)
        self.s.prepare('pvp', 1, 2, 'w', 5, guidance=enabled,
                       starting_position='custom' if fen else 'traditional', fen=fen)
        self.s.on_board(self.mask())
        assert self.s.check()
        self.s.start(True)
    def mask(self): return occupancy(fen_board(self.s.game.fen()))
    def lift(self, name):
        self.s.on_board(self.mask() & ~(1 << square(name)))
        self.s.event('LIFT ' + name)
    def move(self, move):
        self.s.on_board(expected_occupancy(self.s.game.fen(), move))
        self.s.event('MOVE ' + move)
    def close(self):
        self.s.close(); self.store.close(); self.temp.cleanup()


class FeedbackProbe:
    """Observe the actual production dispatcher through a completed software transport."""
    def __init__(self, session):
        self.sent = []
        def submit(call):
            future = Future(); future.set_result(call()); return future
        self.core = SimpleNamespace(led_job=None, led_context=None, led_sent='',
            setup_leds=None, setup_pending=False,
            led_diagnostics=SimpleNamespace(owned=False), fault='',
            led_io=SimpleNamespace(submit=submit), session=session,
            link=SimpleNamespace(request=lambda cmd, **kw: self.sent.append(cmd)))
        def fault(reason): raise AssertionError(reason)
        self.core.latch_fault = fault
    def update(self):
        UiCore.feedback_update(self.core)
        UiCore.feedback_update(self.core)


def off_trace(fen=None, saved=False):
    h = Harness(fen, saved=saved)
    s = h.s
    trace = []
    probe = FeedbackProbe(s)
    def record():
        probe.update()
        trace.append(dict(fen=s.game.fen(), history=list(s.game.move_history),
                          feedback=s.feedback_command, restore=s.restore, ambiguous=s.ambiguous,
                          pending=s.pending, promotions=list(s.promotions), active=s.active,
                          paused=s.paused, clocks=s.clock_values(), message=s.message,
                          source=s.legal_source, destinations=s.legal_destinations[:], result=s.result,
                          rows=[tuple(row) for row in h.store.db.execute(
                              'SELECT ply,uci,fen,white_ms,black_ms FROM game_moves ORDER BY ply')]))
    try:
        record()
        first = s.game.legal_moves()[0]
        h.lift(first[:2]); record()
        s.on_board(s.mask); record()  # Duplicate SCAN.
        s.event('WAIT PLACE e2 d2'); record()
        s.on_board(h.mask()); record()
        h.clock.value += .1
        h.move(first); record()
        s.on_board(h.mask()); record()  # Must preserve accepted MARK.
        s.on_board(h.mask() & ~(1 << square('a7')))
        s.event('MOVE a7a4'); record()  # Illegal with black to move, or illegal source.
        s.on_board(s.mask); record()
        s.on_board(h.mask()); record()
        legal = s.game.legal_moves()[0]
        h.lift(legal[:2]); s.event('AMBIGUOUS MULTI_SQUARE'); record()
        s.on_board(expected_occupancy(s.game.fen(), legal)); record()
        s.commit(legal, explicit=True); record()
        s.pause(); record()
        s.on_board(h.mask()); s.resume(); record()
        s.connection(False); record()
        s.connection(True); s.on_board(h.mask()); s.resume(); record()
        s.end(); record()
        return dict(states=trace, led_commands=probe.sent)
    finally: h.close()


def off_special_trace(fen, moves):
    h = Harness(fen); s = h.s; probe = FeedbackProbe(s); result = []
    try:
        for move in moves:
            h.lift(move[:2]); probe.update()
            h.move(move)
            if len(move) == 5:
                result.append(dict(pending=s.pending, promotions=s.promotions[:], history=s.game.move_history[:]))
                s.commit(move, explicit=True)
            probe.update()
            result.append(dict(fen=s.game.fen(), history=s.game.move_history[:], feedback=s.feedback_command,
                               restore=s.restore, result=s.result,
                               stored_fen=h.store.review(s.game_id, 100)['fen']))
        return dict(states=result, led_commands=probe.sent)
    finally: h.close()


def baseline_traces():
    result = {name: off_trace(fen, saved) for name, fen, saved in (
        ('traditional', None, False), ('custom', PRESETS[1]['fen'], False),
        ('saved', COMPACT, True))}
    for name, fen, moves in (
        ('capture', None, ['e2e4', 'd7d5', 'e4d5']),
        ('castle', 'r3k2r/8/8/8/8/8/P7/R3K2R w KQkq - 0 1', ['e1g1']),
        ('en_passant', '7k/8/8/3pP3/8/8/8/6K1 w - d6 0 2', ['e5d6']),
        ('promotion', '7k/P7/8/8/8/8/8/6K1 w - - 0 1', ['a7a8q'])):
        result[name] = off_special_trace(fen, moves)
    return result


class GuidanceTests(unittest.TestCase):
    def make(self, fen=None, enabled=True, saved=False):
        h = Harness(fen, enabled, saved)
        self.addCleanup(h.close)
        return h

    def destinations(self, h, source, expected):
        h.lift(source)
        self.assertEqual(h.s.legal_source, source)
        self.assertEqual(h.s.legal_destinations, expected)
        mask = sum(1 << square(dest) for dest in expected)
        self.assertEqual(h.s.feedback_command, f'GUIDE {mask:016X}')
        self.assertFalse(mask & (1 << square(source)))
        self.assertEqual(h.s.game.move_history, [])

    def test_guidance_off_matches_captured_before_change(self):
        expected = json.loads(BASELINE.read_text())
        actual = json.loads(json.dumps(baseline_traces()))
        self.assertEqual(actual, expected['traces'])

    def test_standard_knight_and_return(self):
        h = self.make()
        self.destinations(h, 'g1', ['f3', 'h3'])
        h.s.on_board(h.mask())
        self.assertEqual((h.s.legal_source, h.s.legal_destinations, h.s.feedback_command), ('', [], 'LED_CLEAR'))

    def test_compact_custom_fixture(self):
        self.destinations(self.make(COMPACT), 'a1', ['b3', 'c2'])

    def test_saved_user_position_uses_rules_dynamically(self):
        h = self.make('7k/8/8/8/3N4/8/P7/6K1 w - - 7 12', saved=True)
        expected = sorted({m[2:4] for m in h.s.game.legal_moves() if m.startswith('d4')})
        self.destinations(h, 'd4', expected)

    def test_blocked_piece_empty_mask_and_opponent_suppressed(self):
        h = self.make()
        self.destinations(h, 'a1', [])
        h.s.on_board(h.mask()); h.lift('a7')
        self.assertEqual(h.s.legal_source, '')
        self.assertFalse(h.s.feedback_command.startswith('GUIDE '))

    def test_board_fallback_deduplicates_event_and_scan(self):
        h = self.make(); s = h.s
        s.on_board(h.mask() & ~(1 << square('g1')))
        self.assertEqual(s.legal_destinations, ['f3', 'h3'])
        command = s.feedback_command
        # The engine is not re-entered for duplicate BOARD/LIFT reports.
        from unittest.mock import patch
        with patch.object(s.game, 'legal_moves', side_effect=AssertionError('Repeated calculation')):
            s.event('LIFT g1'); s.on_board(s.mask); s.event('LIFT g1')
        self.assertEqual(s.feedback_command, command)

    def test_uncorrelated_lift_and_stale_board_suppressed(self):
        h = self.make(); s = h.s
        s.on_board(h.mask()); s.event('LIFT g1')
        self.assertEqual(s.legal_source, '')
        h.clock.value += 3
        h.lift('g1')  # A fresh new mask cannot prove continuity across stale data.
        self.assertEqual(s.legal_source, '')
        s.on_board(h.mask()); h.lift('g1')
        self.assertEqual(s.legal_destinations, ['f3', 'h3'])

    def test_multilift_ambiguity_wait_and_orphan_cleanup(self):
        for event in ('AMBIGUOUS MULTI_SQUARE', 'WAIT PLACE g1 b1', 'LIFT b1'):
            with self.subTest(event=event):
                h = self.make(); s = h.s
                h.lift('g1')
                s.on_board(s.mask & ~(1 << square('b1')))
                s.event(event)
                self.assertEqual(s.feedback_command, 'LED_CLEAR')
                self.assertEqual(s.legal_destinations, [])
                self.assertFalse(s.restore)
                self.assertEqual(s.ambiguous, event.startswith('AMBIGUOUS'))
                s.on_board(h.mask() & ~(1 << square('g1')))
                s.event('LIFT g1')
                self.assertEqual(s.legal_source, '')  # Uncertainty persists until full restoration.
                s.on_board(h.mask())
                self.assertEqual(s.feedback_command, 'LED_CLEAR')
                h.lift('g1'); self.assertEqual(s.legal_source, 'g1')

    def test_ambiguous_without_board_change_clears_guide(self):
        h = self.make(); h.lift('g1')
        h.s.event('AMBIGUOUS MULTI_LIFT')
        self.assertEqual(h.s.feedback_command, 'LED_CLEAR')
        h.s.on_board(h.mask())
        self.assertEqual(h.s.feedback_command, 'LED_CLEAR')

    def test_accepted_mark_survives_scan_and_delayed_lift(self):
        h = self.make(); h.lift('e2'); h.move('e2e4')
        h.s.event('LIFT e2')
        h.s.on_board(h.mask()); h.s.event('LIFT e2')
        self.assertEqual(h.s.feedback_command, 'MARK e2 e4 LEGAL')
        h.lift('g8')
        self.assertEqual(h.s.legal_destinations, ['f6', 'h6'])

    def test_illegal_mark_partial_restore_and_toggle_off(self):
        h = self.make(); s = h.s; h.lift('e2')
        s.on_board((h.mask() & ~(1 << square('e2'))) | (1 << square('e5')))
        s.event('MOVE e2e5')
        self.assertEqual(s.feedback_command, 'MARK e2 e5 ILLEGAL')
        s.set_guidance(False); s.on_board(h.mask() & ~(1 << square('e2')))
        s.event('LIFT g1')
        self.assertEqual(s.feedback_command, 'MARK e2 e5 ILLEGAL')
        self.assertEqual(s.game.move_history, [])
        s.on_board(h.mask()); self.assertEqual(s.feedback_command, 'LED_CLEAR')

    def test_toggle_off_on_mid_lift_and_preserve_accepted_mark(self):
        h = self.make(enabled=False); s = h.s
        h.lift('g1'); self.assertEqual(s.legal_source, '')
        s.set_guidance(True); self.assertEqual(s.legal_source, 'g1')
        s.set_guidance(False); self.assertEqual(s.feedback_command, 'LED_CLEAR')
        s.event('LIFT g1'); self.assertEqual(s.feedback_command, 'LED_CLEAR')
        s.set_guidance(True); self.assertEqual(s.legal_source, '')  # Explicit OFF invalidates the old lift.
        s.on_board(h.mask()); h.move('e2e4'); s.set_guidance(False)
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')

    def test_pause_disconnect_end_prepare_invalidate_lift(self):
        h = self.make(); s = h.s
        for disconnect in (False, True):
            h.lift('g1')
            if disconnect: s.connection(False)
            else: s.pause()
            self.assertEqual(s.legal_source, '')
            self.assertEqual(s.feedback_command, 'LED_CLEAR')
            s.connection(True); s.on_board(h.mask()); s.resume()
            s.on_board(h.mask() & ~(1 << square('g1'))); s.event('LIFT e2')
            # A newly proven g1 lift is allowed; mismatched delayed source cannot change it.
            self.assertNotEqual(s.legal_source, 'e2')
            s.on_board(h.mask())
        h.lift('g1'); s.end()
        s.prepare('pvp', 1, 2, 'w', 5, guidance=True)
        s.on_board(h.mask()); s.check(); s.start(True)
        s.on_board(h.mask()); s.event('LIFT g1')
        self.assertEqual(s.legal_source, '')

    def test_capture_wait_place_does_not_block_acceptance(self):
        h = self.make(); h.move('e2e4'); h.move('d7d5'); s = h.s
        h.lift('e4')
        s.on_board(s.mask & ~(1 << square('d5'))); s.event('WAIT PLACE e4 d5')
        self.assertFalse(s.restore); self.assertFalse(s.ambiguous)
        h.move('e4d5')
        self.assertEqual(s.game.move_history, ['e2e4', 'd7d5', 'e4d5'])
        self.assertEqual(s.feedback_command, 'MARK e4 d5 LEGAL')

    def test_special_moves_keep_existing_confirmation_semantics(self):
        cases = [('r3k2r/8/8/8/8/8/P7/R3K2R w KQkq - 0 1', 'e1g1'),
                 ('7k/8/8/3pP3/8/8/8/6K1 w - d6 0 2', 'e5d6'),
                 ('7k/P7/8/8/8/8/8/6K1 w - - 0 1', 'a7a8q')]
        for fen, move in cases:
            with self.subTest(move=move):
                h = self.make(fen); h.lift(move[:2]); h.move(move)
                if len(move) == 5:
                    self.assertEqual(h.s.game.move_history, [])
                    self.assertTrue(h.s.commit(move, explicit=True))
                self.assertEqual(h.s.game.move_history, [move])
                self.assertFalse(h.s.restore)

    def test_castling_partial_occupancy_remains_pending(self):
        h = self.make('r3k2r/8/8/8/8/8/P7/R3K2R w KQkq - 0 1'); s = h.s
        h.lift('e1')
        s.on_board((h.mask() & ~(1 << square('e1'))) | (1 << square('g1')))
        s.event('MOVE e1g1')
        self.assertEqual(s.pending, 'e1g1')
        self.assertEqual(s.game.move_history, [])
        s.on_board(expected_occupancy(s.game.fen(), 'e1g1'))
        s.event('MOVE h1f1')
        self.assertEqual(s.game.move_history, ['e1g1'])
        self.assertFalse(s.restore)

    def test_guidance_does_not_bypass_ambiguity_confirmation(self):
        h = self.make(); s = h.s; h.lift('e2')
        s.event('AMBIGUOUS MULTI_SQUARE'); h.move('e2e4')
        self.assertTrue(s.ambiguous)
        self.assertEqual(s.game.move_history, [])
        self.assertTrue(s.commit('e2e4', explicit=True))
        self.assertEqual(s.feedback_command, 'MARK e2 e4 LEGAL')

    def test_stale_event_and_unsafe_mid_lift_toggle_do_not_reuse_guide(self):
        h = self.make(); s = h.s; h.lift('g1')
        h.clock.value += 3; s.event('LIFT g1')
        self.assertEqual(s.feedback_command, 'LED_CLEAR')
        s.set_guidance(False); s.set_guidance(True)
        self.assertEqual(s.legal_source, '')
        s.on_board(h.mask()); s.set_guidance(False)
        s.on_board(h.mask() & ~(1 << square('g1')) & ~(1 << square('b1')))
        s.set_guidance(True)
        self.assertEqual(s.legal_source, '')

    def test_duplicate_toggle_does_not_orphan_guide(self):
        h = self.make(); h.lift('g1'); h.s.set_guidance(True)
        self.assertEqual(h.s.legal_destinations, ['f3', 'h3'])
        h.s.on_board(h.mask())
        self.assertEqual(h.s.feedback_command, 'LED_CLEAR')

    def test_mode_restrictions(self):
        h = self.make()
        for mode in ('pvc', 'coach'):
            h.s.mode = mode
            with self.assertRaises(ValueError): h.s.set_guidance(True)

    def test_inflight_guide_drains_then_latest_feedback_and_diagnostic_ownership(self):
        # Run the actual UiCore single-worker dispatch method using a controlled transport.
        class Executor:
            def __init__(self): self.jobs = []
            def submit(self, call):
                future = Future(); self.jobs.append((call, future)); return future
            def finish(self):
                call, future = self.jobs.pop(0); future.set_result(call())
        for latest in ('LED_CLEAR', 'MARK e2 e4 LEGAL', 'MARK e2 e5 ILLEGAL'):
            with self.subTest(latest=latest):
                sent = []; executor = Executor()
                core = SimpleNamespace(led_job=None, led_context=None, led_sent='LED_CLEAR',
                    setup_leds=None, setup_pending=False,
                    led_diagnostics=SimpleNamespace(owned=False), fault='', led_io=executor,
                    session=SimpleNamespace(feedback_command='GUIDE 0000000000A00000'),
                    link=SimpleNamespace(request=lambda cmd, **kw: sent.append(cmd)))
                core.latch_fault = lambda reason: self.fail(reason)
                UiCore.feedback_update(core)
                core.session.feedback_command = latest
                UiCore.feedback_update(core)
                self.assertEqual(len(executor.jobs), 1)
                executor.finish(); UiCore.feedback_update(core)
                executor.finish(); UiCore.feedback_update(core)
                self.assertEqual(sent, ['GUIDE 0000000000A00000', latest])
                UiCore.feedback_update(core); self.assertEqual(executor.jobs, [])
                core.led_diagnostics.owned = True
                core.session.feedback_command = 'GUIDE 0000000000000001'
                UiCore.feedback_update(core); self.assertEqual(executor.jobs, [])


if __name__ == '__main__':
    unittest.main()
