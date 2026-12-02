"""Custom setup LEDs: native rules/temp SQLite, software transport, no hardware."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
import led_diagnostics_tests as fixtures
from board_game import fen_board, occupancy, expected_occupancy, square
from board_coordinates import BoardCoordinateLink
from game_store import GameStore
from position_presets import PRESETS
from setup_leds import OFF, WHITE, PURPLE, RED, placement_colors
from ui_service import UiCore

KNIGHT = PRESETS[1]['fen']
OTHER = 'K4k2/8/8/8/8/8/5P2/N7 w - - 0 1'


class ImmediateExecutor(fixtures.ImmediateExecutor):
    def shutdown(self, **kwargs): pass


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = GameStore(Path(self.temp.name) / 'test.sqlite3')
        self.store.db.executescript("INSERT INTO players(name) VALUES('White'); INSERT INTO players(name) VALUES('Black');")
        self.t = 100.
        self.core = UiCore(self.store, now=lambda: self.t)
        self.core.led_io.shutdown(wait=True)
        self.core.led_io = ImmediateExecutor()
        self.core.led_diagnostics.executor = self.core.led_io
        self.link = fixtures.Link()
        self.core.link = self.link
        self.core.board_status = dict(armed='0', moving='0', magnet='0', fault='NONE')
        self.s = self.core.session
        self.s.maybe_search = lambda **kwargs: None
        self.s.connection(True)

    def tearDown(self):
        executor = self.core.led_io
        if isinstance(executor, fixtures.DeferredExecutor):
            while executor.jobs: executor.finish()
            self.core.led_io = ImmediateExecutor()
        self.core.close(); self.store.close(); self.temp.cleanup()

    def prepare(self, fen=KNIGHT, mode='pvp', mask=0, **kwargs):
        self.core.handle(dict(cmd='prepare', mode=mode, white_id=1, black_id=2,
                              human='w', minutes=5, coach_white=True, coach_black=True,
                              starting_position='custom', fen=fen, **kwargs))
        self.s.on_board(mask)
        self.core.handle(dict(cmd='setup_leds', enabled=True))

    def pump(self, count=140):
        for _ in range(count): self.core.feedback_update()

    def pixels(self): return tuple(p or OFF for p in self.link.pixels)

    def snapshot(self):
        return (self.s.game.fen(), list(self.s.game.move_history), self.s.clock_values(),
                list(self.store.db.iterdump()), self.s.ready, self.s.verified)

    def test_all_64_conditions_and_dynamic_deltas(self):
        self.prepare(mask=1 << square('d4'))
        before = self.snapshot(); self.pump()
        desired = placement_colors(KNIGHT, self.s.mask)
        self.assertEqual(self.pixels(), desired)
        self.assertEqual({i for i, rgb in enumerate(desired) if rgb == WHITE}, {6, 8, 56})
        self.assertEqual(desired[63], PURPLE)
        self.assertEqual(desired[square('d4')], RED)
        self.assertEqual(before, self.snapshot())
        self.assertFalse(self.s.ready)  # All visuals are independent of Check.
        n = len(self.link.commands)
        self.s.on_board(self.s.mask); self.pump()
        self.assertEqual(len(self.link.commands), n)
        for name, add, color in [('g1', True, OFF), ('g1', False, WHITE),
                                 ('h8', True, OFF), ('h8', False, PURPLE), ('d4', False, OFF)]:
            bit = 1 << square(name)
            self.s.on_board(self.s.mask | bit if add else self.s.mask & ~bit)
            n = len(self.link.commands); self.pump()
            self.assertEqual(self.link.commands[n:], [f'LED {name} {color[0]} {color[1]} {color[2]}'])
            self.assertEqual(self.pixels()[square(name)], color)
        self.s.on_board(occupancy(fen_board(KNIGHT))); self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.assertFalse(self.s.active); self.assertFalse(self.s.ready)
        self.assertIsNone(self.s.game_id)

    def test_every_mode_and_custom_source_uses_prepared_fen(self):
        self.core.presets.save('Saved setup', OTHER)
        saved = self.core.presets.page('user')['presets'][0]
        sources = [p['fen'] for p in PRESETS] + [saved['fen'], OTHER, OTHER.replace(' w ', ' b ')]
        for mode in ('pvp', 'pvc', 'coach'):
            for fen in sources:
                with self.subTest(mode=mode, fen=fen):
                    self.prepare(fen, mode, guidance_white=True, guidance_black=True,
                                 guidance_human=True, automated_movement=mode == 'pvc')
                    self.pump()
                    self.assertEqual(self.pixels(), placement_colors(fen, 0))
                    self.assertFalse(self.s.active)
                    self.assertFalse(self.core.automatic_movement_readiness()['ready'])

    def test_leave_editor_reenter_and_change_target(self):
        self.prepare(); self.pump()
        self.core.handle(dict(cmd='setup_leds', enabled=False)); self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.assertFalse(self.core.setup_leds.owned)
        self.core.handle(dict(cmd='setup_leds', enabled=True)); self.pump()
        self.assertEqual(self.pixels(), placement_colors(KNIGHT, 0))
        self.core.handle(dict(cmd='position_edit')); self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.prepare(OTHER); self.pump()
        self.assertEqual(self.pixels(), placement_colors(OTHER, 0))
        self.assertEqual(self.pixels()[square('h8')], OFF)
        self.assertEqual(self.pixels()[square('f8')], PURPLE)

    def test_invalid_stale_unknown_and_disconnected_occupancy(self):
        self.prepare(); self.pump()
        with self.assertRaises(ValueError): self.s.on_board('invalid')
        self.pump(); self.assertEqual(self.pixels(), (OFF,) * 64)
        self.s.on_board(0); self.pump()
        self.t += 3; self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.s.board_at = None; self.pump()
        self.assertFalse(self.core.setup_leds.state()['active'])
        self.s.on_board(0); self.pump()
        self.s.connection(False); self.core.link = None
        self.pump()
        state = self.core.setup_leds.state()
        self.assertFalse(state['clear_acknowledged'])
        self.assertEqual(state['acknowledged_pixels'], '?' * 64)
        self.s.connection(True); self.core.link = self.link
        self.pump()  # No post-reconnect occupancy yet; must only clear.
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.s.on_board(occupancy(fen_board(KNIGHT))); self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)

    def test_fault_and_unsafe_or_unknown_actuators_suppress_setup(self):
        self.prepare(); self.pump()
        self.core.latch_fault('Software fault fixture'); self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.s.on_board(0); self.pump()
        self.assertFalse(self.core.setup_leds.state()['active'])
        self.core.fault = ''
        for status in ({}, dict(armed='1', moving='0', magnet='0', fault='NONE'),
                       dict(armed='0', moving='0', magnet='1', fault='NONE')):
            self.core.board_status = status; self.pump()
            self.assertEqual(self.pixels(), (OFF,) * 64)

    def test_other_hardware_owners_suppress_setup(self):
        from concurrent.futures import Future
        self.prepare(); self.pump()
        self.core.motor_diagnostics.owned = True
        self.pump(); self.assertEqual(self.pixels(), (OFF,) * 64)
        self.core.motor_diagnostics.owned = False
        self.pump(); self.assertEqual(self.pixels(), placement_colors(KNIGHT, 0))
        self.s.motion_active = True
        self.pump(); self.assertEqual(self.pixels(), (OFF,) * 64)
        self.s.motion_active = False
        self.core.stop_job = Future()
        self.pump(); self.assertEqual(self.pixels(), (OFF,) * 64)
        self.core.stop_job = None
        self.pump(); self.assertEqual(self.pixels(), placement_colors(KNIGHT, 0))
        self.assertFalse(any(cmd.split()[0] in {'ARM','MOVE','GOTO','MAGNET','JOG'} for cmd in self.link.commands))

    def test_game_start_still_requires_check_and_identity(self):
        self.prepare(mask=occupancy(fen_board(KNIGHT))); self.pump()
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='start', verified=True))
        self.assertTrue(self.s.check())
        with self.assertRaises(ValueError): self.core.handle(dict(cmd='start', verified=False))
        self.assertIsNone(self.s.game_id)
        self.core.handle(dict(cmd='start', verified=True)); self.pump()
        self.assertTrue(self.s.active)
        self.assertFalse(self.core.setup_leds.owned)
        self.s.on_board(expected_occupancy(KNIGHT, 'g1f3')); self.s.event('MOVE g1f3'); self.pump()
        self.assertEqual(self.link.commands[-1], 'MARK g1 f3 LEGAL')
        self.core.handle(dict(cmd='setup_leds', enabled=True)); self.pump()
        self.assertFalse(self.core.setup_leds.state()['active'])
        self.s.pause(); self.pump()
        self.assertEqual(self.link.commands[-1], 'MARK g1 f3 LEGAL')

    def test_inflight_setup_drains_and_clears_before_gameplay(self):
        self.prepare(); executor = fixtures.DeferredExecutor(); self.core.led_io = executor
        self.core.feedback_update(); executor.finish()  # Entry clear.
        self.core.feedback_update()  # First setup pixel is now in flight.
        self.assertEqual(len(executor.jobs), 1)
        self.s.on_board(occupancy(fen_board(KNIGHT))); self.s.check()
        self.core.handle(dict(cmd='start', verified=True))
        self.s.on_board(expected_occupancy(KNIGHT, 'g1f3')); self.s.event('MOVE g1f3')
        self.core.feedback_update(); self.assertEqual(len(executor.jobs), 1)
        executor.finish(); self.core.feedback_update()
        self.assertEqual(self.core.led_context[1], 'LED_CLEAR')
        executor.finish(); self.core.feedback_update()
        self.assertEqual(self.core.led_context[1], 'MARK g1 f3 LEGAL')
        executor.finish(); self.core.feedback_update()
        self.assertEqual(self.link.commands[-2:], ['LED_CLEAR', 'MARK g1 f3 LEGAL'])
        self.assertEqual(executor.jobs, [])
        self.assertFalse(self.core.setup_leds.owned)

    def test_coalesces_obsolete_unsent_squares(self):
        self.prepare(); executor = fixtures.DeferredExecutor(); self.core.led_io = executor
        self.core.feedback_update(); executor.finish(); self.core.feedback_update()
        self.s.on_board(occupancy(fen_board(KNIGHT)))
        for _ in range(4): self.core.feedback_update()
        self.assertEqual(len(executor.jobs), 1)
        executor.finish(); self.core.feedback_update()
        self.assertEqual(self.core.led_context[1], 'LED g1 0 0 0')
        executor.finish(); self.core.feedback_update()
        self.assertEqual(self.link.commands, ['LED_CLEAR', 'LED g1 8 8 8', 'LED g1 0 0 0'])

    def test_diagnostic_handoff_and_controller_loss(self):
        self.prepare(); self.pump()
        self.core.handle(dict(cmd='led_diag_enter', mode='manual'))
        self.core.feedback_update()
        self.assertFalse(self.core.setup_leds.owned)
        for _ in range(8): self.core.led_diagnostics.update(self.link)
        self.core.handle(dict(cmd='led_diag_manual', square='g1', color='blue'))
        for _ in range(4): self.core.led_diagnostics.update(self.link)
        self.pump(); self.assertEqual(self.pixels()[square('g1')], (0, 0, 32))
        self.core.controller_lost()
        for _ in range(8): self.core.led_diagnostics.update(self.link)
        self.pump()
        self.assertEqual(self.pixels(), (OFF,) * 64)
        self.assertFalse(self.core.setup_page)

    def test_coordinate_adapter_applied_once(self):
        self.core.link = BoardCoordinateLink(self.link)
        self.prepare(); self.pump()
        self.assertIn('LED a1 8 8 8', self.link.commands)  # Logical a8.
        self.assertIn('LED h1 12 0 12', self.link.commands)  # Logical h8.
        self.assertIn('LED g8 8 8 8', self.link.commands)  # Logical g1.

    def test_failed_write_does_not_claim_clear_or_retry_forever(self):
        self.prepare(); self.pump()
        self.link.fail = True
        self.core.handle(dict(cmd='setup_leds', enabled=False)); self.pump()
        self.assertTrue(self.core.fault)
        self.assertFalse(self.core.setup_leds.state()['clear_acknowledged'])
        n = len(self.link.commands); self.pump()
        self.assertEqual(len(self.link.commands), n)
        self.link.fail = False  # Permit explicit shutdown clear in teardown.

    def test_explicit_fault_reset_retries_failed_cleanup_before_normal_feedback(self):
        from scb_link import Frame
        self.prepare(); self.pump()
        self.link.fail = True
        self.core.handle(dict(cmd='setup_leds', enabled=False)); self.pump()
        self.assertTrue(self.core.setup_leds.blocked)
        self.link.fail = False
        mask = occupancy(fen_board(KNIGHT))
        request = self.link.request
        def snapshot(cmd, **kwargs):
            if cmd == 'SNAPSHOT':
                return Frame('SNAPSHOT', 1, f'occupy={mask:016X} frame=101 fault=NONE')
            return request(cmd, **kwargs)
        self.link.request = snapshot
        self.core.handle(dict(cmd='reset_fault'))
        self.core.job.result()
        self.core.last_ports = self.core.last_poll = self.t
        self.core.update(); self.pump()
        self.assertEqual(self.core.fault, '')
        self.assertFalse(self.core.setup_leds.blocked)
        self.assertFalse(self.core.setup_leds.owned)
        self.assertTrue(self.core.setup_leds.state()['clear_acknowledged'])

    def test_traditional_setup_never_activates_and_shutdown_clears(self):
        self.core.handle(dict(cmd='prepare', mode='pvp', white_id=1, black_id=2, minutes=5))
        self.s.on_board(0)
        self.core.handle(dict(cmd='setup_leds', enabled=True)); self.pump()
        self.assertFalse(self.core.setup_leds.owned)
        self.assertEqual(self.link.commands, ['LED_CLEAR'])
        self.prepare(); self.pump()
        self.core.close()
        self.assertEqual(self.link.commands[-1], 'LED_CLEAR')
        self.assertTrue(self.core.setup_leds.state()['clear_acknowledged'])


if __name__ == '__main__': unittest.main()
