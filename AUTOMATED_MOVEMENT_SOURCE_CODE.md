# Automated Movement — exact source export
Snapshot date: 2026-12-02 (America/Indianapolis). Baseline Git commit: `9fe9b61dda1ca4db01d80230643815e542ca7585`.
Working tree at task start: clean. No firmware or existing motor/magnet algorithm was changed.
See [the review](AUTOMATED_MOVEMENT_REVIEW.md) for architecture, findings, final TIDR mapping and verification limits.
Complete files below are copied byte-for-byte inside fences without line prefixes or ellipses. Original file paths, inclusive line ranges and SHA-256 hashes identify each snapshot. Symbol tables give original definition lines (configuration/macros remain in the full file). Standard-library, ESP-IDF and vendored third-party library internals are not reproduced. This is source evidence, not evidence of the flashed image or physical behavior.
## Working-tree scope

```text
 M pi5/CMakeLists.txt
 M pi5/app/ui_game.py
 M pi5/app/ui_service.py
 M pi5/tests/ui_hardware_tests.py
 M pi5/ui/README.md
 M pi5/ui/src/scb_ui.c
?? AUTOMATED_MOVEMENT_REVIEW.md
?? pi5/tests/automated_movement_tests.py
?? AUTOMATED_MOVEMENT_SOURCE_CODE.md (this export)
```
The new Automated Movement preference/readiness gate and native UI are distinguished from baseline below. Native rules, transport, physical motion operations, guidance, firmware and helper code are included as dependencies, not claimed as new implementation. New tests are software-only. The review files themselves are excluded to avoid recursive export.
## Complete-file index

| Section | Snapshot / subsystem | Original path | Original lines | SHA-256 |
|---|---|---|---|---|
| S01 | Before this task — baseline 9fe9b61 | `pi5/app/ui_game.py` | 1–721 | `350831d11f1e06765dda1b59d468ab91050e88a6a2692432d823755481fe8117` |
| S02 | Before this task — baseline 9fe9b61 | `pi5/app/ui_service.py` | 1–674 | `1fcf771e907813f3caf0c3398757ca7fae15d12ed6f1d8a33329d5a7dd7841e4` |
| S03 | Before this task — baseline 9fe9b61 | `pi5/ui/src/scb_ui.c` | 1–1937 | `339b4e097e213cd3ca3cf8f14cb32861644cae765877034c4b158f0c5fde2ec3` |
| S04 | Before this task — baseline 9fe9b61 | `pi5/tests/ui_hardware_tests.py` | 1–218 | `57f4748f108241aca966c7912040fcde230933cee74426efc6ccd9927df53613` |
| S05 | Main ESP32-S3 production firmware and build configuration | `esp32/main/board_pins.h` | 1–72 | `0ed682351c867edce5ca42d3cef2757fecca65e70b06755347fb3795bc507b67` |
| S06 | Main ESP32-S3 production firmware and build configuration | `esp32/main/scb_core.h` | 1–57 | `b40059a6237efd566cefe60fc8208d31215cfa93b79a72455457e05c8c78ebd6` |
| S07 | Main ESP32-S3 production firmware and build configuration | `esp32/main/scb_core.c` | 1–529 | `ed6b86fd648191fce4188d48ba464bc655f429d34fb95dfe6656dca354b91550` |
| S08 | Main ESP32-S3 production firmware and build configuration | `esp32/main/app_main.c` | 1–253 | `a7d094a79d01b03e61bbeaa9de722d0392ea4370ed26bd3545f445ff833017f2` |
| S09 | Main ESP32-S3 production firmware and build configuration | `esp32/main/CMakeLists.txt` | 1–6 | `eb8c00f959d1038230604cda09740c5e9d3fe93907ac81eb9e5e06aac21f8f45` |
| S10 | Main ESP32-S3 production firmware and build configuration | `esp32/CMakeLists.txt` | 1–21 | `4743e414c45d807c903ffffa6cecea909cdea31f0112433a1e6c61408af7e946` |
| S11 | Main ESP32-S3 production firmware and build configuration | `esp32/sdkconfig.defaults` | 1–15 | `08e07206b54e544fbf7de11d6cbe3771a13b7a211977e14655f67331e07c335a` |
| S12 | Main ESP32-S3 production firmware and build configuration | `esp32/partitions.csv` | 1–4 | `166a0614fdfef6818b84f1dec987bbfacb4ac80f036a8a3aab5be934b9f726f4` |
| S13 | Main ESP32-S3 production firmware and build configuration | `esp32/components/scb_transport/include/scb_transport.h` | 1–10 | `da0a8bf3ef7d5680fcea7c02b317eca3f1b5bf5582ad992086a202a581d1b7d6` |
| S14 | Main ESP32-S3 production firmware and build configuration | `esp32/components/scb_transport/scb_transport.c` | 1–43 | `3456bceba3b7434e33b27727eb7c501e265324ade3503573d18647d1673c0df9` |
| S15 | Main ESP32-S3 production firmware and build configuration | `esp32/components/scb_transport/Kconfig.projbuild` | 1–10 | `824046aa8b05e9b10576b85807c94652853b636244d1e5a0cecfcac13d48f61e` |
| S16 | Main ESP32-S3 production firmware and build configuration | `esp32/components/scb_transport/CMakeLists.txt` | 1–4 | `f9b97f7fbffe786d42d9a591b3d835d0039404c5e0a2e414e3bfe2854bda3b5c` |
| S17 | Main ESP32-S3 production firmware and build configuration | `esp32/components/board_logic/include/scb/sensor_matrix.h` | 1–57 | `84fd6be1d81c14f515abfb3adda7aaec4dcaaee154f5870fac95bfd821712e92` |
| S18 | Main ESP32-S3 production firmware and build configuration | `esp32/components/board_logic/src/sensor_matrix.c` | 1–244 | `058d1a51ebab07597427948e1d5867f93eb4ee0b2cb056b9fdce0654a19d6ec9` |
| S19 | Main ESP32-S3 production firmware and build configuration | `esp32/components/board_logic/include/scb/led_grid.h` | 1–30 | `5b8c9cbf69c94036027f33370b82395cc66e1fb72ecc0e138caa47498ecbbbb6` |
| S20 | Main ESP32-S3 production firmware and build configuration | `esp32/components/board_logic/src/led_grid.c` | 1–53 | `e4730cf440a27d2a0df91f2b279eb70679190ba7906539a888a780225001a01e` |
| S21 | Main ESP32-S3 production firmware and build configuration | `esp32/components/board_logic/Kconfig.projbuild` | 1–9 | `efe5c83f9e8bd5468b9f7d16cf9194a2210fcb876e83ef7f61c5b458c495465c` |
| S22 | Main ESP32-S3 production firmware and build configuration | `esp32/components/board_logic/CMakeLists.txt` | 1–2 | `f200bbd6bc409437f07c9bd8a642b5d69ba898643c34cf2f906739cc2068c276` |
| S23 | Separate CoreXY component and bench (not production chess integration) | `esp32/components/motor_control/include/scb/motor_control.h` | 1–71 | `e23923eb211a11404c0d4a2ddb32c2324863737abc148a4ec0702123da6539f2` |
| S24 | Separate CoreXY component and bench (not production chess integration) | `esp32/components/motor_control/src/motor_control.c` | 1–226 | `5ce32b23bb505c2539f8addd28e73d01ead9e1011f892116d14225e2a47e409f` |
| S25 | Separate CoreXY component and bench (not production chess integration) | `esp32/components/motor_control/CMakeLists.txt` | 1–2 | `a16f0a3a84853bd15fb7658f2d1bf1c3880c3e98b4d47237ac087a2d8f784ace` |
| S26 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/main/motor_bench.h` | 1–27 | `11e2cbd6b5e0d402071803c7a0fa12aee145af3026e5ab955c7817a58379ec33` |
| S27 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/main/motor_bench.c` | 1–174 | `6104c1ea02a7ef7524afd25bf5d4af117dc2106cbc8d8f88b5d3f33002088f25` |
| S28 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/main/bench_pins.h` | 1–13 | `1d36d25e6da3674773ec6a89842ba59cb947e11273d9ace0ac6229988070fb43` |
| S29 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/main/app_main.c` | 1–76 | `8fccb859c557a16900d4a7260a2638bb4900259b4c72a66d42959d53ac7c91e6` |
| S30 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/main/CMakeLists.txt` | 1–3 | `9728441db6c9f58b85a6b222609c70039d26febeb05b6f8dc236e4609b363e98` |
| S31 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/CMakeLists.txt` | 1–9 | `6d695ab462b0166c634a70113e6df84c3d6abdf617454cbfb88f69bcec9a3f61` |
| S32 | Separate CoreXY component and bench (not production chess integration) | `esp32/bench/corexy_s3/sdkconfig.defaults` | 1–9 | `278b5e872f460805f0ed57e72ae8e1919369fab74dce4966033be9527e649308` |
| S33 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/ui_game.py` | 1–734 | `562a5758421fb878a60a3673465f73eb6cd8c58d63d7821483cab403686d6fb2` |
| S34 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/ui_service.py` | 1–702 | `1a7be28bb3b05468b8b8cdbad872fc2a423595367d0c2ba8edf6d057d0a1b555` |
| S35 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/ui_hardware.py` | 1–71 | `8d8bcbd2e7d705c21cff04ff0d997be6c870de6108388795a6720679e4c3e7d8` |
| S36 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/scb_link.py` | 1–386 | `30e0cdafde2d626ee57edc64718ebcd50122c499ce3661a0154811c0afea7d7c` |
| S37 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/board_coordinates.py` | 1–59 | `c06a3d98093748767e7a9832d443b703d76d2687f21a062afb9ef9e88bcf39c4` |
| S38 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/board_game.py` | 1–319 | `93e5a38cca1a28c6b21799a51b277b1c33f20cf637fc2da85e26ad9f6593f542` |
| S39 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/game_store.py` | 1–117 | `298f89d588f45e3407ca2be2257fc0dc6951ebae529a1c9f32e1e6e3491b907c` |
| S40 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/storage/schema.sql` | 1–50 | `975b90a8e2be9b60da0c57365246531829399655c37bc0fd92779222f065a815` |
| S41 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/rules/python/scb_rules.py` | 1–119 | `be1ba5f9fcd35f4f1030c41a0e647c1f9be9af1e12d97012268e55d2dffc3716` |
| S42 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/rules/src/libchess_adapter.cpp` | 1–164 | `3d138a17ea88bc0abb8b1998af7c5aeded8138903b3ccdf7dd57762206c24e96` |
| S43 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/stockfish_engine.py` | 1–241 | `2a8d763f9b5f7a40a866e931b5789a7f70ce0c689851484b3fef7b4f381a1f2b` |
| S44 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/ui_coach.py` | 1–15 | `ba85c746bd7193482cb53d01959780962afe6cc8017aba7ad2c77057bb94f838` |
| S45 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/openrouter_engine.py` | 1–262 | `11d25b0069eda9eae4df5f287780a4b3db1f8e5cbc8d19776b9b420350ccf3ed` |
| S46 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/coaching.py` | 1–147 | `26686d0b29168846f9eb5235e906f4f5593fa5724561aa2015f84338dd544bce` |
| S47 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/opponents.py` | 1–65 | `726cbf83cf4bc631cdc217eb6b2b5f32a0aeed9baf20fed128afab4beeff57fa` |
| S48 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/move_guidance.py` | 1–62 | `eda367c7d67f4e77b2c960658efa1e9f161ecf94c15622e176377dc9e00bf94c` |
| S49 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/software_limits.py` | 1–20 | `23e8c71666ce477c56c35974f0ef86d279701f6c96f2f262dbe46b2a221a1bd2` |
| S50 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/led_diagnostics.py` | 1–271 | `69c0f0cd548e372988f7b8b2960017e831fa975234b74ce445c805c8db02f8ea` |
| S51 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/position_presets.py` | 1–17 | `9e6019fcb617392c445a401efa8ba1eebe90d4d8da307ce4cb84d45d37f30d9f` |
| S52 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/user_position_presets.py` | 1–181 | `9d468ca2082990e0b1efd86ac145979ae694a9b218e038cdc0f77768056a4608` |
| S53 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/app/ui_launcher.py` | 1–89 | `a261b4b18f9bbf5a2a70e971d6277a8b413518a8816d05315d9d2a5b56a59b2d` |
| S54 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/scb_ui.c` | 1–1972 | `d636b895c80246c46d25b63d5b9496eaa56e23acba8d72f3efdf12043493a101` |
| S55 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/scb_ui.h` | 1–31 | `d54bf0188d03688dce1a1365dd430540cd032c5d8357184c5668853d852f9335` |
| S56 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/main.c` | 1–294 | `515bfffee53cc27b16d87c0f9134d6116744f788e60200398af34d6f69112877` |
| S57 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/ui_bridge.c` | 1–204 | `00e95003cff90fb69c73b49816998769c8f296f9414ba419a6d9638702e43d3f` |
| S58 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/ui_bridge.h` | 1–34 | `afc0ab8fd511a79368f918598d60f659a5a617863a32780e00f975752d270580` |
| S59 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/custom_position_ui.inc` | 1–269 | `03b53264ff1d3209a11083e19fe1386443d60769d044fa4f2bb9f36a61113d94` |
| S60 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/user_preset_ui.inc` | 1–143 | `2fd4a2a3bf3c29ef2502039d34dbaeefb0721be05c885079a7ca0ad70ff03506` |
| S61 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/led_test_ui.inc` | 1–135 | `8bb8b29d625473776fe7ad2f1e731fd0ac94fc80506b16f36e9b25c4c15d7b32` |
| S62 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/player_store.c` | 1–231 | `341f4ac3c3a2a79c4f43e905122ff1954528cffe7314c1ea746056a4f38737e3` |
| S63 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/src/player_store.h` | 1–33 | `16b8812ba488fabe38d98851c176b5f77960527ef15f7b357d349049bcb03360` |
| S64 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/CMakeLists.txt` | 1–57 | `7d07239c65c3626c3717a05259330e92182c48d1c51eb5bc3a0839a89b89f55a` |
| S65 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/CMakeLists.txt` | 1–81 | `73908cf0109bab25b464991cf778f7ffcdd7a0599e11b63967437a955566378f` |
| S66 | Raspberry Pi current native service, rules/record helpers and UI | `CMakeLists.txt` | 1–15 | `a831e2682e6e75ad64b54571998ad537b93273b77751648b19cd059c4cdb9caf` |
| S67 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/start.sh` | 1–16 | `fde20e71aaa87a4a1b43149a66089325073a83cefc2e14086d59fbd158378f9a` |
| S68 | Raspberry Pi current native service, rules/record helpers and UI | `pi5/ui/run.sh` | 1–13 | `9b7dbd5b869477eef4f1bda2fa4607c458f3e08234813a51e981ff7ef7138c57` |
| S69 | Relevant software verification source (no physical proof) | `pi5/tests/automated_movement_tests.py` | 1–153 | `7ef6eb23b43e38aedf8c60a38e1cbdd8a6b59c46028b2ca2adb4e288480267a2` |
| S70 | Relevant software verification source (no physical proof) | `pi5/tests/ui_hardware_tests.py` | 1–231 | `5a26929cad898085016db1f6a5c7a32688f9aebaf90c7358e90c6e32909ebcf9` |
| S71 | Relevant software verification source (no physical proof) | `esp32/tests/esp32_core_tests.c` | 1–351 | `2fe42a3212ca57ce031aa132d8f55516b59ae511ee738b744ae2cda387ecabbd` |
| S72 | Relevant software verification source (no physical proof) | `esp32/tests/motor_control_tests.c` | 1–264 | `a16dc3f0ec6b4f73c3ab4fdd76e96753ef7bb0816d91a44e64b1d24319dcb5cc` |
| S73 | Relevant software verification source (no physical proof) | `esp32/tests/CMakeLists.txt` | 1–35 | `eff24206709697aefba78a54b7d8d611ddb5fe0442dd347a1e21088ff7505ab1` |
| S74 | Relevant software verification source (no physical proof) | `esp32/tests/run_core_tests.sh` | 1–21 | `6b8642f2662d40c0f0667b0fcad5e76ee32de13b7396d8a8840381f220f7b951` |

## S01 — pi5/app/ui_game.py

Snapshot/subsystem: Before this task — baseline 9fe9b61. Original lines **1–721**. SHA-256: `350831d11f1e06765dda1b59d468ab91050e88a6a2692432d823755481fe8117`.

Definitions (original line numbers): `GameSession` L13–L721; `GameSession.__init__` L15–L68; `GameSession.guidance_enabled` L70–L78; `GameSession.guidance` L81–L83; `GameSession._clear_guidance` L85–L88; `GameSession._reset_guidance` L90–L95; `GameSession._cancel_guidance` L97–L101; `GameSession._publish_guidance` L103–L110; `GameSession._observe_guidance` L112–L148; `GameSession.fresh` L150–L152; `GameSession.synchronized` L154–L156; `GameSession.tick` L158–L171; `GameSession.clock_values` L173–L174; `GameSession.connection` L176–L183; `GameSession.prepare` L185–L244; `GameSession.check` L246–L254; `GameSession.start` L256–L274; `GameSession.on_board` L276–L306; `GameSession.event` L308–L331; `GameSession.set_guidance` L333–L358; `GameSession.set_coaching` L360–L369; `GameSession.computer_action` L371–L402; `GameSession.begin_motion` L404–L415; `GameSession.finish_motion` L417–L426; `GameSession.cancel_motion` L428–L429; `GameSession.commit` L431–L508; `GameSession.tick_clock_only` L510–L518; `GameSession.pause` L520–L530; `GameSession.resume` L532–L545; `GameSession.end` L547–L562; `GameSession._search_move` L564–L569; `GameSession.maybe_search` L571–L597; `GameSession.poll_search` L599–L645; `GameSession.board_correction` L647–L685; `GameSession.state` L687–L708; `GameSession.close` L710–L721.

````python
"""Authoritative physical-game state for the native UI, independent of widgets."""
from concurrent.futures import ThreadPoolExecutor
import time

from board_game import Game, expected_occupancy, occupancy, fen_board
from stockfish_engine import Stockfish
from ui_coach import request_ui_coaching
from position_presets import STANDARD_FEN

START_OCCUPANCY = 0xFFFF00000000FFFF


class GameSession:
    # 保存真实游戏状态；界面切页不会销毁这份状态。
    def __init__(self, store, *, now=time.monotonic, game_factory=Game, engine_factory=Stockfish,
                 coach_request=request_ui_coaching):
        self.store, self.now = store, now
        self.game_factory, self.engine_factory = game_factory, engine_factory
        self.initial_fen = STANDARD_FEN
        self.starting_position = "traditional"
        self.game = None
        self.engine = None
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-engine")
        self.coach_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-ai-coach")
        self.coach_request = coach_request
        self.coaching = {"w": False, "b": False}
        self.search_started = None
        self.search = None
        self.search_key = None
        self.search_role = None
        self.generation = 0
        self.connected = False
        self.mask = None
        self.board_at = None
        self.board_generation = 0
        self.committed_generation = -1
        self.ready = False
        self.verified = False
        self.active = self.paused = False
        self.game_id = None
        self.mode = "pvp"
        self.human = "w"
        self.minutes = 10
        self.white = self.black = None
        self.clocks = [None, None]
        self.last_tick = now()
        self.pending = None
        self.promotions = []
        self.restore = False
        self.computer_move = ""
        self.last_move = ""
        self.hint = ""
        self.message = "Connect the board to begin."
        self.result = "*"
        self.reason = ""
        self.hint_error = ""
        self.guidance_sides = {"w": False, "b": False}
        self.legal_source = ""
        self.legal_destinations = []
        self.ambiguous = False
        self.motion_active = False
        self.motion_move = ""
        self.feedback_command = "LED_CLEAR"
        # Private occupancy evidence; never used to accept a move or infer identity.
        self._guide_position = None
        self._guide_mask = self._guide_at = None
        self._guide_candidate = ""
        self._guide_uncertain = False

    def guidance_enabled(self, *, preference=True):
        """Effective local guidance follows the authoritative side to move.

        preference=False permits tracking safe lift evidence while that player
        has guidance OFF; computer and coaching turns remain ineligible.
        """
        side = self.game.fen().split()[1] if self.game else "w"
        eligible = self.mode == "pvp" or (self.mode == "pvc" and side == self.human)
        return eligible and (self.guidance_sides[side] if preference else True)

    @property
    def guidance(self):
        # Compatibility state field: derived, never a second stored setting.
        return self.guidance_enabled()

    def _clear_guidance(self):
        self.legal_source, self.legal_destinations = "", []
        if self.feedback_command.startswith("GUIDE "):
            self.feedback_command = "LED_CLEAR"

    def _reset_guidance(self):
        self._guide_position = None
        self._guide_mask = self._guide_at = None
        self._guide_candidate = ""
        self._guide_uncertain = False
        self._clear_guidance()

    def _cancel_guidance(self):
        # Multiple lifts may be a capture: cancel visuals without setting restore/ambiguity.
        self._guide_candidate = ""
        self._guide_uncertain = True
        self._clear_guidance()

    def _publish_guidance(self):
        source = self._guide_candidate
        if not self.guidance or not source or self.legal_source == source:
            return
        self.legal_source = source
        self.legal_destinations = sorted({m[2:4] for m in self.game.legal_moves() if m[:2] == source})
        mask = sum(1 << ((int(sq[1])-1)*8 + ord(sq[0])-97) for sq in self.legal_destinations)
        self.feedback_command = f"GUIDE {mask:016X}"

    def _observe_guidance(self):
        # Keep evidence even with Guidance OFF so an explicit ON mid-lift can be safe.
        # These fields have no effect on validation, pending moves, records or clocks.
        if (not self.active or self.paused or self.motion_active or not self.guidance_enabled(preference=False) or
                not self.fresh() or self.restore or self.ambiguous or self.pending or self.promotions):
            self._reset_guidance()
            return
        fen = self.game.fen()
        position = (self.generation, fen)
        if position != self._guide_position:
            self._reset_guidance()
            self._guide_position = position
        board = fen_board(fen)
        expected = occupancy(board)
        continuous = self._guide_at is not None and self.now() - self._guide_at < 2.0
        if self.mask == expected:
            if self.guidance:
                self._clear_guidance()  # Never clears a MARK on a normal matching SCAN.
            self._guide_candidate = ""
            self._guide_uncertain = False
        else:
            missing = expected & ~self.mask
            single = missing and not (missing & (missing - 1)) and not (self.mask & ~expected)
            source = ""
            if single:
                index = missing.bit_length() - 1
                piece = board[index]
                if piece.isupper() == (fen.split()[1] == "w"):
                    source = chr(97 + index % 8) + str(index // 8 + 1)
            if (source and not self._guide_uncertain and continuous and
                    (self._guide_mask == expected or
                     (self._guide_mask == self.mask and self._guide_candidate == source))):
                self._guide_candidate = source
                self._publish_guidance()
            else:
                self._cancel_guidance()
        self._guide_mask, self._guide_at = self.mask, self.board_at

    def fresh(self):
        # 只有连接正常且两秒内收到棋盘数据，才把占用当作可用实况。
        return self.connected and self.board_at is not None and self.now() - self.board_at < 2.0

    def synchronized(self):
        # 比较传感器占用与逻辑局面；Hall 传感器不能区分棋子种类。
        return self.fresh() and self.game is not None and self.mask == occupancy(fen_board(self.game.fen()))

    def tick(self):
        # 按实际经过时间扣当前一方的时钟，并检查失联与搜索结果。
        now = self.now()
        elapsed = max(0.0, now - self.last_tick) * 1000
        self.last_tick = now
        if self.active and not self.paused and self.minutes:
            side = 0 if self.game.fen().split()[1] == "w" else 1
            self.clocks[side] = max(0.0, self.clocks[side] - elapsed)
            if not self.clocks[side]:
                # Clock expiry is measured; do not invent a FIDE result without material adjudication.
                self.pause("Time expired. End the game and record its result.")
        if self.active and not self.paused and not self.fresh():
            self.pause("Board data is stale. Reconnect and restore the current position.")
        self.poll_search()

    def clock_values(self):
        return tuple(None if value is None else max(0, round(value)) for value in self.clocks)

    def connection(self, connected):
        self.connected = connected
        if not connected:
            self._reset_guidance()
            self.ready = self.verified = False
            self.board_at = None
            if self.active and not self.paused:
                self.pause("Board disconnected. Reconnect and restore the current position.")

    def prepare(self, mode, white_id, black_id, human, minutes, guidance=None,
                coach_white=None, coach_black=None, *, starting_position="traditional", fen=None,
                guidance_white=None, guidance_black=None, guidance_human=None):
        # 检查设置和玩家，准备开局；这里只准备，不创建对局记录。
        if self.active or self.paused:
            raise ValueError("End the current game before preparing another")
        if mode not in {"pvp", "pvc", "coach"} or human not in {"w", "b"} or minutes not in {0, 5, 10}:
            raise ValueError("Invalid game settings")
        if any(value is not None and not isinstance(value, bool)
               for value in (guidance, guidance_white, guidance_black, guidance_human)):
            raise ValueError("Guidance must be on or off")
        if mode == "coach" and (not isinstance(coach_white, bool) or not isinstance(coach_black, bool)):
            raise ValueError("White and Black must each choose AI coaching ON or OFF")
        if mode == "pvc":
            player = self.store.player(white_id if human == "w" else black_id)
            computer = {"id": None, "name": "Stockfish"}
            white, black = (player, computer) if human == "w" else (computer, player)
        else:
            white, black = self.store.player(white_id), self.store.player(black_id)
            if white["id"] == black["id"]:
                raise ValueError("Choose two different saved players")
        if starting_position not in {"traditional", "custom"}:
            raise ValueError("Choose Traditional or Custom starting position")
        if starting_position == "custom" and not isinstance(fen, str):
            raise ValueError("Custom Mode requires a complete FEN")
        game = self.game_factory(fen=fen) if starting_position == "custom" else self.game_factory()
        if self.game:
            self.game.close()
        self.game = game
        self.initial_fen, self.starting_position = game.fen(), starting_position
        self.board_at = None  # A changed target requires a sensor report after preparation.
        if self.search:
            self.search.cancel()
            self.search = None
        self.generation += 1
        self.active = self.paused = False
        self.search_key = None
        self.mode, self.human, self.minutes = mode, human, minutes
        # Legacy prepare(guidance=...) still configures both PvP sides. New
        # callers send explicit per-player choices; only this dictionary stores them.
        self.guidance_sides = {"w": False, "b": False}
        if mode == "pvp":
            self.guidance_sides = {"w": bool(guidance) if guidance_white is None else guidance_white,
                                   "b": bool(guidance) if guidance_black is None else guidance_black}
        elif mode == "pvc":
            self.guidance_sides[human] = bool(guidance_human)
        self.motion_active, self.motion_move = False, ""
        self.feedback_command = "LED_CLEAR"
        self._reset_guidance()
        self.coaching = {"w": coach_white is True, "b": coach_black is True} if mode == "coach" else {"w": False, "b": False}
        self.legal_source, self.legal_destinations, self.ambiguous = "", [], False
        self.white, self.black = white, black
        self.ready = self.verified = False
        self.game_id = None
        self.last_move = self.computer_move = self.hint = self.hint_error = ""
        self.pending = None
        self.promotions = []
        self.restore = False
        self.result, self.reason = "*", ""
        self.message = "Arrange the selected starting position, then check the board."

    def check(self):
        # 开局检查要求新鲜整盘数据与所选初始局面的占用一致。
        if self.game is None or self.active:
            raise ValueError("Prepare a new game first")
        self.verified = False
        self.ready = self.fresh() and self.mask == occupancy(fen_board(self.initial_fen))
        self.message = ("Occupancy matches. Confirm the piece types and colors before starting."
                        if self.ready else "Starting occupancy does not match, or board data is unavailable.")
        return self.ready

    def start(self, verified):
        # 后台重新核对条件，保存对局记录后才启动时钟。
        if self.game is None or self.game.move_history or self.game_id is not None or self.active or not self.ready or not self.fresh() or self.mask != occupancy(fen_board(self.initial_fen)):
            raise ValueError("Check a fresh, matching starting board first")
        if verified is not True:
            raise ValueError("Confirm the physical piece types and colors")
        self.clocks = [self.minutes * 60000 if self.minutes else None] * 2
        status = self.game.status()
        result = ("0-1" if self.game.fen().split()[1] == "w" else "1-0") if status.startswith("Checkmate") else "1/2-1/2" if status and status != "Check." else "*"
        terminal = {"result": result, "reason": status} if result != "*" else {}
        self.game_id = self.store.start(self.white, self.black, self.mode, self.minutes, self.game.fen(), self.clock_values(), **terminal)
        self.result, self.reason = result, status
        self.verified = True
        self.active, self.paused = result == "*", False
        self.last_tick = self.now()
        self.message = status or ("White" if self.game.fen().split()[1] == "w" else "Black") + " to move. Play on the physical board."
        self.committed_generation = self.board_generation
        self._observe_guidance()
        self.maybe_search()

    def on_board(self, mask):
        # 收到整盘占用后更新时间，并尝试确认等待中的完整走法。
        if not isinstance(mask, int) or isinstance(mask, bool) or not 0 <= mask < (1 << 64):
            self.board_at = None
            self.ready = self.verified = False
            if self.active:
                self.pause("Invalid board data. Reconnect and check the current position.")
            raise ValueError("Invalid 64-square occupancy")
        self.mask = mask
        self.board_at = self.now()
        self.board_generation += 1
        if self.motion_active:
            self._reset_guidance()
            return  # 运动中的传感器变化只作实况，不作为玩家走法提交。
        if not self.active:
            if self.ready and mask != occupancy(fen_board(self.initial_fen)):
                self.ready = self.verified = False
            return
        if self.synchronized():
            if self.restore or self.legal_source:
                self.feedback_command = "LED_CLEAR"
            self.restore = False
            self.ambiguous = False
            self.legal_source, self.legal_destinations = "", []
            self.pending = None
            self.promotions = []
            if not self.paused:
                self.message = "Board synchronized."
        elif self.pending and not self.paused:
            self.commit(self.pending)
        self._observe_guidance()

    def event(self, payload):
        if not self.active or self.paused or self.motion_active or self.committed_generation == self.board_generation:
            return
        if self.restore or self.ambiguous:
            return  # 阻止后续抬起事件覆盖尚未解决的错误提示。
        if payload.startswith("MOVE "):
            self.commit(payload.split()[1])
        elif payload.startswith("AMBIGUOUS"):
            self._cancel_guidance()
            self.ambiguous = True
            self.pending = None
            self.legal_source, self.legal_destinations = "", []
            self.message = "Ambiguous board change. Finish the move, or use Confirm move."
        elif payload.startswith("LIFT"):
            parts = payload.split()
            source = parts[1] if len(parts) == 2 else ""
            if self.guidance:
                if self.fresh() and source and source == self._guide_candidate:
                    self._publish_guidance()  # BOARD already handled the same debounced lift.
                elif self._guide_candidate or not self.synchronized():
                    self._cancel_guidance()
            self.message = "Piece lifted. Complete the move on the board."
        elif payload.startswith("WAIT PLACE"):
            self._cancel_guidance()

    def set_guidance(self, enabled, side=None):
        # Legacy side-less PvP requests affect only the player currently to move.
        # PvC callers must explicitly address the human side, never the computer.
        if not isinstance(enabled, bool):
            raise ValueError("Guidance must be on or off")
        current = self.game.fen().split()[1] if self.game else "w"
        if side is None:
            if self.mode != "pvp":
                raise ValueError("Choose the human side explicitly for Vs computer guidance")
            side = current
        if not isinstance(side, str) or side not in {"w", "b"}:
            raise ValueError("Choose White or Black guidance")
        if self.mode != "pvp" and not (self.mode == "pvc" and side == self.human):
            raise ValueError("Local guidance is available only for human players outside AI Coaching")
        self.guidance_sides[side] = enabled
        if side != current:
            return  # Do not disturb the active guide, hint, or computer search.
        self.hint = self.hint_error = ""
        self.legal_source, self.legal_destinations = "", []
        if not enabled and self.search_role == "hint":
            self.search_key = None
        if not enabled:
            self._reset_guidance()
        else:
            self._observe_guidance()
        self.maybe_search()

    def set_coaching(self, side, enabled):
        # 两个玩家独立决定；关闭一方不会改变另一方的选择。
        if self.mode != "coach" or side not in {"w", "b"} or not isinstance(enabled, bool):
            raise ValueError("Choose White or Black AI coaching ON or OFF")
        self.coaching[side] = enabled
        if self.game and self.game.fen().split()[1] == side:
            self.hint = self.hint_error = ""
            if self.search_role == "coach":
                self.search_key = None
            self.maybe_search()

    def computer_action(self):
        """Describe manual steps and whether the optional motion interface may run."""
        if not self.computer_move or not self.game:
            return None
        move, board = self.computer_move, fen_board(self.game.fen())
        source = (int(move[1])-1)*8 + ord(move[0])-97
        target = (int(move[3])-1)*8 + ord(move[2])-97
        piece = board[source]
        steps = []
        removal = target if target in board else None
        if piece.lower() == "p" and source % 8 != target % 8 and removal is None:
            removal = target-8 if piece == "P" else target+8
        def name(square):
            return f"{chr(97 + square % 8)}{square // 8 + 1}"
        if removal is not None:
            steps.append(f"Remove the opponent's piece from {name(removal)}.")
        steps.append(f"Move your piece from {move[:2]} to {move[2:4]}.")
        coordinated = piece.lower() == "k" and abs(source-target) == 2
        if coordinated:
            rook_source = source // 8 * 8 + (7 if target > source else 0)
            rook_target = source + (1 if target > source else -1)
            steps.append(f"Move the rook from {name(rook_source)} to {name(rook_target)}.")
        replacement = {"q": "queen", "r": "rook", "b": "bishop", "n": "knight"}.get(move[4:])
        if replacement:
            steps.append(f"Replace the pawn on {move[2:4]} with a {replacement} of the same color.")
            steps.append("Confirm the replacement below after placing it.")
        else:
            steps.append("The game continues only after the sensed board matches.")
        return {"move": move, "source": move[:2], "destination": move[2:4], "steps": steps,
                "replacement": replacement, "execution": "manual",
                "placement_matches": self.fresh() and self.mask == expected_occupancy(self.game.fen(), move),
                "automatic_eligible": removal is None and not coordinated and not replacement}

    def begin_motion(self, move):
        # 只有已经校验的电脑普通走法，才可进入运动等待状态。
        action = self.computer_action()
        if (not self.active or self.paused or self.motion_active or not self.synchronized() or
                self.mode != "pvc" or self.game.fen().split()[1] == self.human or
                not action or move != action["move"] or not action["automatic_eligible"] or
                move not in self.game.legal_moves()):
            raise ValueError("Automatic motion requires a validated simple computer move and a synchronized board")
        self._reset_guidance()
        self.motion_active, self.motion_move = True, move
        self.feedback_command = "LED_CLEAR"
        self.message = "Automatic motion in progress. Human moves are blocked."

    def finish_motion(self, move, mask):
        # 调用方必须先收到 DONE，再取得请求之后新扫描的 SNAPSHOT。
        if not self.motion_active or self.motion_move != move or self.paused or move != self.computer_move:
            raise ValueError("The motion result is no longer valid")
        self.on_board(mask)
        self.motion_active, self.motion_move = False, ""
        if self.mask != expected_occupancy(self.game.fen(), move):
            self.pause("Motion completed but occupancy does not match. Restore the accepted position before resuming.")
            raise ValueError("Post-motion board mismatch")
        return self.commit(move)

    def cancel_motion(self):
        self.motion_active, self.motion_move = False, ""

    def commit(self, move, *, explicit=False):
        # 先查棋规与占用；数据库保存成功后才替换正式局面。
        self.tick_clock_only()
        accepted_at = self.last_tick
        if not self.active or self.paused or self.motion_active or not self.fresh() or self.restore:
            raise ValueError("Resume and synchronize the board before confirming a move")
        if self.ambiguous and not explicit:
            self.message = "Confirm the intended move before continuing."
            return False
        self._reset_guidance()
        legal = self.game.legal_moves()
        choices = [m for m in legal if m == move or (len(move) == 4 and m[:4] == move)]
        if not choices:
            self.pending = None
            self.restore = True
            if len(move) >= 4:
                self.feedback_command = f"MARK {move[:2]} {move[2:4]} ILLEGAL"
            self.message = "Illegal move. Restore the last accepted position; use View current position to check it."
            return False
        if len(choices) > 1:
            self.pending = move
            self.promotions = choices
            self.message = "Place the promoted piece, then choose Queen, Rook, Bishop or Knight."
            return False
        move = choices[0]
        if self.mode == "pvc" and self.game.fen().split()[1] != self.human:
            if not self.computer_move or move != self.computer_move:
                self.restore = True
                self.message = "Restore the board, then execute the displayed computer move."
                return False
        if len(move) == 5 and not explicit:
            self.pending = None
            self.promotions = choices
            self.message = "Place the indicated replacement piece and confirm it on screen."
            return False
        if expected_occupancy(self.game.fen(), move) != self.mask:
            # 模糊走法与替换棋子必须在摆好后重新人工确认，不能后台自动通过。
            self.pending = None if explicit or self.ambiguous else move
            self.message = "Waiting for the complete physical move."
            return False
        # Build a candidate first: a failed SQLite commit must not advance the live game.
        candidate = self.game_factory(fen=self.initial_fen) if self.starting_position == "custom" else self.game_factory()
        try:
            for prior in self.game.move_history:
                if not candidate.play(prior):
                    raise RuntimeError("Could not reconstruct the current position")
            if not candidate.play(move):
                raise ValueError("Rules rejected this move")
            status = candidate.status()
            result = "*"
            if status.startswith("Checkmate"):
                result = "0-1" if candidate.fen().split()[1] == "w" else "1-0"
            elif status and status != "Check.":
                result = "1/2-1/2"
            self.store.move(self.game_id, len(candidate.move_history), move, candidate.fen(), self.clock_values(), result, status)
        except BaseException:
            candidate.close()
            self.pause("Move was not saved. Restore the board before resuming.")
            self.restore = True
            raise
        self.game.close()
        self.game = candidate
        self.last_move, self.pending = move, None
        self.ambiguous = False
        self.legal_source, self.legal_destinations = "", []
        self.promotions = []
        self.computer_move = self.hint = self.hint_error = ""
        self.committed_generation = self.board_generation
        self.result, self.reason = result, status
        self.message = status or "Move accepted."
        self.feedback_command = f"MARK {move[:2]} {move[2:4]} LEGAL"
        if result != "*":
            self.active = self.ready = self.verified = False
            self.feedback_command = "LED_CLEAR"
        self.last_tick = accepted_at
        self._observe_guidance()
        self.maybe_search()
        return True

    def tick_clock_only(self):
        # A command received between timer ticks must charge elapsed time to the old turn.
        now = self.now()
        if self.active and not self.paused and self.minutes:
            i = 0 if self.game.fen().split()[1] == "w" else 1
            self.clocks[i] = max(0.0, self.clocks[i] - max(0.0, now - self.last_tick) * 1000)
            if not self.clocks[i]:
                self.pause("Time expired. End the game and record its result.")
        self.last_tick = now

    def pause(self, reason="Game paused."):
        # 停止游戏计时并保存状态；传感器通信仍继续。
        if not self.active:
            raise ValueError("There is no active game")
        self._reset_guidance()
        if not self.paused:
            self.paused = True
            self.store.checkpoint(self.game_id, self.clock_values(), "paused", reason)
        if self.feedback_command.startswith("GUIDE "):
            self.feedback_command = "LED_CLEAR"
        self.message = reason

    def resume(self):
        # 实体棋盘恢复到当前逻辑局面后才能继续。
        if not self.active or not self.paused or self.motion_active or not self.synchronized():
            raise ValueError("Restore the current position and reconnect before resuming")
        if self.minutes and any(value <= 0 for value in self.clocks):
            raise ValueError("A clock has expired. End the game and record its result")
        self.store.checkpoint(self.game_id, self.clock_values(), "active")
        self.paused = False
        self.pending = None
        self.restore = self.ambiguous = False
        self.last_tick = self.now()
        self.message = "Game resumed."
        self._observe_guidance()
        self.maybe_search()

    def end(self, result="*"):
        # 保存结束状态；* 表示未指定结果，不是和棋。
        if not self.active:
            raise ValueError("There is no active game")
        if result not in {"*", "1-0", "0-1", "1/2-1/2"}:
            raise ValueError("Invalid game result")
        self.tick_clock_only()
        reason = "Ended by players" if result == "*" else "Result confirmed by players"
        self.store.checkpoint(self.game_id, self.clock_values(), "completed", reason, result)
        self.active = self.paused = self.ready = self.verified = False
        self.result, self.reason, self.message = result, reason, reason
        self.generation += 1
        self.pending = None
        self.promotions = []
        self.feedback_command = "LED_CLEAR"
        self._reset_guidance()

    def _search_move(self, fen, legal, history, initial_fen=None):
        if self.engine is None:
            self.engine = self.engine_factory()
        if initial_fen is not None:
            return self.engine.best_move(fen, legal, 2000, history, initial_fen=initial_fen)
        return self.engine.best_move(fen, legal, 2000, history)

    def maybe_search(self, force_hint=False):
        # 将电脑走法或提示计算交给工作线程，避免阻塞通信。
        if not self.active or self.paused or self.motion_active or not self.synchronized() or self.search:
            return
        if self.hint_error and not force_hint:
            return
        computer = self.mode == "pvc" and self.game.fen().split()[1] != self.human
        coach = self.mode == "coach" and self.coaching[self.game.fen().split()[1]]
        if self.mode == "pvc" and not computer:
            return
        if not computer and not coach and not (self.mode == "pvp" and force_hint):
            return
        if computer and self.computer_move:
            return
        if not computer and self.hint and not force_hint:
            return
        fen = self.game.fen()
        self.search_key = (self.generation, fen)
        self.search_role = "computer" if computer else "coach" if coach else "hint"
        self.search_started = self.now()
        if coach:
            self.search = self.coach_worker.submit(self.coach_request, fen, tuple(self.game.legal_moves()))
        else:
            self.search = self.worker.submit(self._search_move, fen, tuple(self.game.legal_moves()), tuple(self.game.move_history),
                                             self.initial_fen if self.starting_position == "custom" else None)
        self.hint_error = ""
        self.message = "AI coach is thinking. You can keep playing." if coach else "Stockfish is thinking. Board input remains active."

    def poll_search(self):
        # 只采用仍对应当前对局和局面的结果，丢弃过期搜索。
        if self.search and self.search_role == "coach" and not self.search.done() and self.now() - self.search_started >= 10:
            self.search.cancel()
            self.search = None
            if self.search_key == (self.generation, self.game.fen()) and self.coaching[self.game.fen().split()[1]]:
                self.hint_error = "AI coaching timed out. Check the connection and retry."
                self.message = "AI coaching unavailable. Both players can continue."
        if not self.search or not self.search.done() or self.paused:
            return
        future, key, role = self.search, self.search_key, self.search_role
        self.search = None
        try:
            answer = future.result()
            move = answer.move if role == "coach" else answer
        except Exception as exc:
            if role != "coach" and self.engine:
                self.engine.close()
                self.engine = None
            if self.active and key == (self.generation, self.game.fen()):
                self.hint_error = str(exc)
                self.message = "AI coaching unavailable. Both players can continue; open AI coaching to retry." if role == "coach" else "Stockfish unavailable. Check engine installation, then retry Hint."
            return
        if not self.active or key != (self.generation, self.game.fen()):
            return
        if role == "coach" and not self.coaching[self.game.fen().split()[1]]:
            return
        if move not in self.game.legal_moves():
            self.hint_error = "AI coach returned an invalid move" if role == "coach" else "Engine returned an invalid move"
            self.message = "Advice rejected. Open AI coaching or Hint to retry."
            return
        if role == "computer":
            self.computer_move = move
            self.message = f"Computer move: {move}. Execute it on the physical board."
        elif role == "coach":
            side = "White" if self.game.fen().split()[1] == "w" else "Black"
            self.hint = f"AI coaching [{side}] / {move[:2]} - {move[2:]}\n{answer.hint}"
            self.message = "AI coaching ready. The suggestion is optional; play your own move."
        else:
            if not self.guidance:
                return
            names = {"p": "pawn", "n": "knight", "b": "bishop", "r": "rook", "q": "queen", "k": "king"}
            board = fen_board(self.game.fen())
            source = (int(move[1]) - 1) * 8 + ord(move[0]) - 97
            piece = names[board[source].lower()]
            self.hint = f"Stockfish recommends {piece} {move[:2]} - {move[2:4]}" + (f", promote to {names[move[4]]}." if len(move) == 5 else ".")
            self.message = "Hint ready. Choose your own move on the board."

    def board_correction(self):
        # 根据最后接受的局面（或等待完成的合法走法）逐格说明占用差异。
        # 只报告缺少或多出棋子的坐标，不判断棋种或颜色。
        if not self.active or self.motion_active or not (self.restore or self.paused or self.pending or self.ambiguous):
            return None
        if not self.fresh() or self.game is None:
            return {"available": False, "missing": [], "unexpected": [],
                    "text": "Board data unavailable. Reconnect and scan before correcting the position."}
        target = fen_board(self.game.fen())
        expected = occupancy(target)
        completing = bool(self.pending and not self.restore and not self.paused)
        if completing:
            expected = expected_occupancy(self.game.fen(), self.pending)
        missing, unexpected, steps = [], [], []
        for q in range(64):
            name = chr(97+q%8)+str(q//8+1)
            if (expected >> q) & 1 and not (self.mask >> q) & 1:
                missing.append(name)
                # 只显示坐标，不推断或要求具体棋种。
                if completing:
                    steps.append(f"{name}: missing piece - complete the displayed move to this square.")
                else:
                    steps.append(f"{name}: missing piece - place a piece on {name}.")
            elif (self.mask >> q) & 1 and not (expected >> q) & 1:
                unexpected.append(name)
                steps.append(f"{name}: unexpected piece - remove the piece from {name}.")
        if not steps:
            return None
        ambiguous = self.ambiguous and not self.restore and not self.paused
        title = ("Finish the requested move:" if completing else
                 "Differences from the last accepted position:" if ambiguous else
                 "Restore the last accepted position:")
        text = title+"\n"+"\n".join(steps)+"\nSensors check occupancy only; confirm piece types and colors yourself."
        if ambiguous:
            text += "\nRestore these squares, or finish the move and use Confirm move for validation."
        elif not completing:
            text += "\nPlay remains blocked until the board matches. If paused, press Resume after correction."
        return {"available": True, "target": "pending_move" if completing else "accepted_position",
                "missing": missing, "unexpected": unexpected, "text": text}

    def state(self):
        # 整理 UI 需要的状态；这里返回数据，不直接修改界面控件。
        return {"active": self.active, "paused": self.paused, "ready": self.ready and self.fresh(),
                "verified": self.verified, "synced": self.synchronized(), "restore": self.restore,
                "board_correction": self.board_correction(),
                "game_id": self.game_id, "mode": self.mode, "minutes": self.minutes,
                "initial_fen": self.initial_fen, "starting_position": self.starting_position,
                "fen": self.game.fen() if self.game else "", "white": self.white["name"] if self.white else "",
                "black": self.black["name"] if self.black else "", "white_ms": self.clock_values()[0],
                "black_ms": self.clock_values()[1], "last_move": self.last_move, "computer_move": self.computer_move,
                "hint": self.hint, "thinking": bool(self.search and not self.search.done()), "message": self.message,
                "result": self.result, "reason": self.reason, "promotions": self.promotions,
                "guidance": self.guidance,
                "guidance_white": self.guidance_sides["w"], "guidance_black": self.guidance_sides["b"],
                "guidance_human": self.mode == "pvc" and self.guidance_sides[self.human], "human": self.human,
                "legal_source": self.legal_source,
                "motion_active": self.motion_active, "motion_move": self.motion_move,
                "coach_white": self.coaching["w"], "coach_black": self.coaching["b"],
                "coaching_enabled": self.mode == "coach" and self.game is not None and self.coaching[self.game.fen().split()[1]],
                "legal_destinations": self.legal_destinations, "ambiguous": self.ambiguous,
                "computer_action": self.computer_action(), "game_status": self.game.status() if self.game else "",
                "moves": self.game.move_history[-8:] if self.game else []}

    def close(self):
        self._reset_guidance()
        if self.active:
            self.tick_clock_only()
            self.store.checkpoint(self.game_id, self.clock_values(), "interrupted", "UI service stopped")
            self.active = False
        self.worker.shutdown(wait=True, cancel_futures=True)
        self.coach_worker.shutdown(wait=True, cancel_futures=True)
        if self.engine:
            self.engine.close()
        if self.game:
            self.game.close()
````

## S02 — pi5/app/ui_service.py

Snapshot/subsystem: Before this task — baseline 9fe9b61. Original lines **1–674**. SHA-256: `1fcf771e907813f3caf0c3398757ca7fae15d12ed6f1d8a33329d5a7dd7841e4`.

Definitions (original line numbers): `socket_path` L31–L36; `ports` L39–L45; `fields` L48–L49; `UiCore` L53–L540; `UiCore.__init__` L54–L87; `UiCore.stop_motion` L89–L96; `UiCore.latch_fault` L98–L105; `UiCore.feedback_update` L107–L124; `UiCore.submit` L126–L131; `UiCore.handle` L133–L298; `UiCore.handle_led_diagnostic` L300–L328; `UiCore.poll_board` L330–L351; `UiCore.update` L353–L481; `UiCore.state` L483–L508; `UiCore.controller_lost` L510–L516; `UiCore.close` L518–L540; `Server` L543–L654; `Server.__init__` L545–L567; `Server.send` L569–L574; `Server.drop` L576–L583; `Server.run` L585–L641; `Server.now` L644–L645; `Server.close` L647–L654; `main` L657–L670.

````python
"""Local Unix-socket service connecting native UI, SQLite, chess rules and MCU.

Manual execution is the default. Automatic execution requires explicit runtime
opt-in and a user request. All rules/database mutations stay on the state loop.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
from pathlib import Path
import queue
import re
import selectors
import signal
import socket
import time
import threading

from game_store import GameStore
from scb_link import ScbLink, DeviceError
from board_coordinates import BoardCoordinateLink
from ui_game import GameSession
from ui_hardware import execute_motion, reset_fault, stopped_status, fresh_snapshot
from led_diagnostics import LedDiagnostics
from position_presets import PRESETS, validate_position
from user_position_presets import UserPositionPresets


def socket_path():
    # 本机进程间通道的文件路径，不是网络地址或 USB 设备路径。
    if os.environ.get("SCB_UI_SOCKET"):
        return Path(os.environ["SCB_UI_SOCKET"])
    base = Path(os.environ.get("XDG_RUNTIME_DIR") or Path.home() / ".local" / "share" / "scb")
    return base / "scb-ui.sock"


def ports():
    try:
        from serial.tools import list_ports
        return [{"port": p.device, "description": p.description or p.device}
                for p in list_ports.comports() if p.vid is not None][:8]
    except ImportError:
        return []


def fields(frame):
    return dict(token.split("=", 1) for token in frame.payload.split() if "=" in token)



class UiCore:
    def __init__(self, store, *, link_factory=None, session=None, now=time.monotonic, automatic_motion=None, preset_store=None):
        self.store, self.now = store, now
        self.presets = preset_store if preset_store is not None else UserPositionPresets(store.path.parent / "position_presets.json")
        self.session = session or GameSession(store, now=now)
        self.link_factory = link_factory or (lambda port: BoardCoordinateLink(ScbLink.open(port, exclusive=True)))
        self.link = None
        self.io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-usb")
        self.job = None
        self.job_kind = None
        self.motion_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-motion")
        self.led_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-led")
        self.led_diagnostics = LedDiagnostics(self.led_io, now)
        self.stop_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-stop")
        self.stop_job = None
        self.motion_job = self.led_job = None
        self.motion_cancel = threading.Event()
        self.motion_context = None
        self.led_sent = None
        self.led_context = None
        self.automatic_motion = (os.environ.get("SCB_AUTOMATIC_MOTION") == "1"
                                 if automatic_motion is None else automatic_motion)
        settings = store.board_settings()
        self.port = settings["port"]
        self.available_ports = []
        self.last_ports = -10.0
        self.last_poll = -10.0
        self.fault, self.notice = "", ""
        self.check_after = None
        self.board_status = {}
        self.scan_timing = {}
        self.scan_round_trip_ms = None
        self.sensor_rows = {}
        self.diagnostic_error = ""
        self.board_barrier = 0.0

    def stop_motion(self):
        # STOP uses the short-request worker, so a long MOVE wait cannot delay it.
        if self.motion_job or self.session.motion_active:
            self.motion_cancel.set()
            self.session.cancel_motion()
            if self.link and (not self.stop_job or self.stop_job.done()):
                link = self.link
                self.stop_job = self.stop_io.submit(lambda: link.request("STOP", timeout=0.6))

    def latch_fault(self, reason):
        self.fault = str(reason)
        self.led_diagnostics.stop(exit_mode=True)
        self.check_after = None
        self.session.ready = False
        self.stop_motion()
        if self.session.active:
            self.session.pause(f"Board fault: {reason}. Resolve it, reset fault, then Resume.")

    def feedback_update(self):
        if self.led_job and self.led_job.done():
            job, context = self.led_job, self.led_context
            self.led_job = self.led_context = None
            try:
                job.result()
                if context[0] is self.link:
                    self.led_sent = context[1]
            except Exception as exc:
                if context[0] is self.link:
                    self.latch_fault(f"LED feedback failed: {exc}")
        if self.led_diagnostics.owned:
            return  # Drain previous normal feedback, but never compete with diagnostic ownership.
        desired = self.session.feedback_command
        if self.link and not self.led_job and desired != self.led_sent and not self.fault:
            link = self.link
            self.led_context = (link, desired)
            self.led_job = self.led_io.submit(lambda: link.request(desired, timeout=0.4))

    def submit(self, kind, operation):
        # USB 请求可能等待回复，交给单独线程，主循环继续处理状态。
        if self.job:
            raise ValueError("USB operation in progress. Please wait.")
        self.job_kind = kind
        self.job = self.io.submit(operation)

    def handle(self, request):
        # 接收 UI 的 JSON 命令，分发给棋盘连接或游戏状态模块。
        cmd = request.get("cmd")
        if isinstance(cmd, str) and cmd.startswith("led_diag_"):
            return self.handle_led_diagnostic(request)
        if self.led_diagnostics.owned and cmd in {"prepare", "start", "resume", "execute_computer", "commit", "confirm_computer"}:
            raise ValueError("Exit LED diagnostics and wait for an acknowledged clear before gameplay")
        if cmd in {"preset_list", "preset_save", "preset_rename", "preset_delete"}:
            operation = cmd.removeprefix("preset_")
            try:
                if cmd == "preset_list":
                    payload = self.presets.page(request.get("section", "builtin"), request.get("offset", 0))
                elif cmd == "preset_save":
                    payload = self.presets.save(request.get("name"), request.get("fen"))
                elif cmd == "preset_rename":
                    payload = self.presets.rename(request.get("id"), request.get("name"))
                else:
                    payload = self.presets.delete(request.get("id"), request.get("confirmed"))
                return dict(type="presets", operation=operation, request_id=request.get("request_id"), success=True, **payload)
            except (OSError, ValueError, RuntimeError) as exc:
                return dict(type="presets", operation=operation, request_id=request.get("request_id"), success=False, error=str(exc))
        if cmd == "position_validate":
            try:
                result = validate_position(request.get("fen"))
                return dict(type="position", valid=True, revision=request.get("revision"), requested_fen=request.get("fen"), **result)
            except (ValueError, RuntimeError) as exc:
                return dict(type="position", valid=False, revision=request.get("revision"), requested_fen=request.get("fen"), error=str(exc))
        if cmd == "position_edit":
            if self.session.active or self.session.paused:
                raise ValueError("End the current game before changing the starting position")
            self.session.ready = self.session.verified = False
            # 编辑目标不等于实体传感器数据失效：保留仍新鲜的占用供红框比较。
            # 正式 prepare/check 仍要求新的扫描和身份确认，不能绕过开局门槛。
            self.last_poll = -10.0
            return None
        self.session.tick_clock_only()
        self.notice = ""
        if cmd == "connect":
            if self.link or (self.job and self.job_kind == "connect"):
                return None
            port = request.get("port", "") or os.environ.get("SCB_SERIAL_PORT", "")
            if not port and len(self.available_ports) == 1:
                port = self.available_ports[0]["port"]
            if not isinstance(port, str) or not port.startswith("/dev/") or len(port) > 128 or any(ord(c) < 32 for c in port):
                raise ValueError("Choose a USB serial port in board setup")
            self.port = port
            self.store.save_board_port(port)
            self.session.message = "Connecting to board..."
            self.submit("connect", lambda: self.link_factory(port))
        elif cmd == "disconnect":
            if not self.link or (self.job and self.job_kind == "disconnect"):
                return None
            if self.job:
                raise ValueError("USB operation in progress. Please wait.")
            self.latch_fault("USB disconnected")
            old, self.link = self.link, None
            self.session.connection(False)
            self.check_after = None
            self.board_status, self.scan_timing, self.sensor_rows = {}, {}, {}
            self.scan_round_trip_ms = None
            if old:
                self.submit("disconnect", old.close)
        elif cmd == "prepare":
            if self.motion_job:
                raise ValueError("Wait for motion to stop before preparing another game")
            self.session.prepare(request.get("mode"), request.get("white_id"), request.get("black_id"),
                                 request.get("human", "w"), request.get("minutes"), request.get("guidance"),
                                 request.get("coach_white"), request.get("coach_black"),
                                 starting_position=request.get("starting_position", "traditional"), fen=request.get("fen"),
                                 guidance_white=request.get("guidance_white"), guidance_black=request.get("guidance_black"),
                                 guidance_human=request.get("guidance_human"))
        elif cmd == "scan":
            if not self.link:
                raise ValueError("Connect the board before scanning")
            self.diagnostic_error = ""
            self.submit("poll", lambda: self.poll_board(diagnostics=True))
        elif cmd == "guidance":
            self.session.set_guidance(request.get("enabled"), side=request.get("side"))
        elif cmd == "coaching":
            self.session.set_coaching(request.get("side"), request.get("enabled"))
        elif cmd == "check":
            if not self.link:
                raise ValueError("Connect the board in game setup first")
            if self.job:
                raise ValueError("USB operation in progress. Please try again shortly.")
            if self.session.game is None or self.session.active:
                raise ValueError("Prepare a new game first")
            self.session.ready = self.session.verified = False
            self.check_after = self.session.board_generation
            self.session.message = "Checking a fresh full-board occupancy frame..."
            self.submit("poll", self.poll_board)
        elif cmd == "start":
            if self.session.active:
                return None
            if self.fault:
                raise ValueError("Resolve the board fault and use Reset fault before starting")
            self.session.start(request.get("verified"))
        elif cmd == "pause":
            if self.session.motion_active:
                self.latch_fault("Motion interrupted by Pause")
            self.session.pause()
        elif cmd == "resume":
            if self.session.active and not self.session.paused:
                return None
            if self.fault:
                raise ValueError("Resolve the board fault and use Reset fault before resuming")
            if not self.link or self.motion_job:
                raise ValueError("Reconnect and wait for motion to stop before resuming")
            if self.job and self.job_kind == "resume":
                return None
            link = self.link
            def verify_resume():
                stopped_status(link)
                mask = fresh_snapshot(link)
                stopped_status(link)
                return mask
            self.submit("resume", verify_resume)
        elif cmd == "reset_fault":
            if not self.link or self.motion_job:
                raise ValueError("Reconnect and wait for motion to stop before resetting faults")
            link = self.link
            self.submit("reset_fault", lambda: reset_fault(link))
        elif cmd == "execute_computer":
            if not self.automatic_motion:
                raise ValueError("Automatic motion is not enabled; execute the move manually")
            if self.fault or not self.link or self.motion_job or self.job:
                raise ValueError("Resolve faults and wait for board operations to finish")
            move = request.get("move")
            self.session.begin_motion(move)
            self.motion_cancel = threading.Event()
            self.motion_context = (self.link, self.session.generation, move)
            self.motion_job = self.motion_io.submit(execute_motion, self.link, move, self.motion_cancel)
        elif cmd == "end":
            if not self.session.active and self.session.game_id:
                return None
            if self.session.motion_active:
                self.latch_fault("Motion interrupted by End game")
            self.session.end(request.get("result", "*"))
        elif cmd == "hint":
            if not self.session.active or self.session.paused or not self.session.synchronized():
                raise ValueError("Resume and synchronize the current board before requesting a hint")
            if self.session.mode == "pvc":
                raise ValueError("Stockfish Hint is not available in Vs computer mode")
            if self.session.mode == "coach":
                if not self.session.coaching[self.session.game.fen().split()[1]]:
                    raise ValueError("The current player has AI coaching OFF")
            else:
                self.session.set_guidance(True)
            self.session.maybe_search(force_hint=True)
        elif cmd == "confirm_computer":
            move = request.get("move")
            if not self.session.computer_move or move != self.session.computer_move:
                raise ValueError("The requested computer move has changed")
            self.session.commit(move, explicit=True)
        elif cmd == "commit":
            move = request.get("move", "")
            if not isinstance(move, str) or not re.fullmatch(r"[a-h][1-8][a-h][1-8][qrbn]?", move):
                raise ValueError("Enter a UCI move such as e2e4 or e7e8q")
            self.session.commit(move, explicit=True)
        elif cmd == "history":
            return self.store.history(request.get("offset", 0))
        elif cmd == "review":
            return self.store.review(request.get("game_id"), request.get("ply", 0))
        elif cmd not in {"state", "ports"}:
            raise ValueError("Unknown UI command")
        return None

    def handle_led_diagnostic(self, request):
        """Diagnostic namespace: no GameSession mutator, clock tick or store write."""
        cmd = request.get("cmd")
        diagnostic = self.led_diagnostics
        if cmd in {"led_diag_exit", "led_diag_stop", "led_diag_clear"}:
            diagnostic.stop(exit_mode=cmd == "led_diag_exit")
            return None
        if (self.session.active or self.session.paused or self.motion_job or self.session.motion_active
                or self.stop_job or self.fault):
            raise ValueError("LED diagnostics unavailable: end the game and resolve board faults first")
        if not self.link:
            raise ValueError("Connect the board in Sensor Test first")
        if cmd == "led_diag_enter":
            diagnostic.enter(request.get("mode"), self.link)
        elif cmd in {"led_diag_start", "led_diag_restart"}:
            if not diagnostic.owned:
                diagnostic.enter("auto", self.link)
            diagnostic.start()
        elif cmd == "led_diag_pause":
            diagnostic.pause()
        elif cmd == "led_diag_resume":
            diagnostic.resume()
        elif cmd == "led_diag_manual":
            diagnostic.manual(request.get("square"), request.get("color"))
        elif cmd == "led_diag_pattern":
            diagnostic.load(request.get("pattern"))
        else:
            raise ValueError("Unknown LED diagnostic command")
        return None

    def poll_board(self, diagnostics=False):
        # 只请求对局需要的整盘数据和状态；MCU 持续独立扫描。
        result = {"owned_motion": self.session.motion_active}
        started = time.monotonic()
        try:
            self.link.request("SCAN", timeout=0.6)
        except DeviceError as exc:
            if str(exc) != "NOT_READY":
                raise
        result["round_trip_ms"] = round((time.monotonic() - started) * 1000, 3)
        result["status"] = fields(self.link.request("STATUS", timeout=0.6))
        if diagnostics:
            # MCU 扫描周期和 USB 往返时间是两个独立测量，不把它们混为一谈。
            try:
                raw = fields(self.link.request("TIMING", timeout=0.6))
                result["timing"] = {k: int(raw[k]) for k in
                                    ("frames", "frame_us", "max_us", "misses", "debounce_us")}
                if any(v < 0 for v in result["timing"].values()):
                    raise ValueError("Invalid timing counters")
            except (DeviceError, ValueError, KeyError) as exc:
                result["diagnostic_error"] = f"Scan timing unavailable: {exc}"
        return result

    def update(self):
        # 收取 USB 任务结果和 MCU 事件，再推进游戏时钟与提示。
        now = self.now()
        if now - self.last_ports > 2:
            self.available_ports = ports()
            configured = os.environ.get("SCB_SERIAL_PORT", "")
            if configured.startswith("/dev/") and Path(configured).exists() and not any(p["port"] == configured for p in self.available_ports):
                self.available_ports.insert(0, {"port": configured, "description": "Configured board port"})
            self.last_ports = now
        if self.job and self.job.done():
            future, kind = self.job, self.job_kind
            self.job = self.job_kind = None
            try:
                result = future.result()
                if kind == "connect":
                    self.link = result
                    self.session.connection(True)
                    self.session.message = "Board connected. Waiting for a full scan."
                    self.last_poll = -10.0
                    self.sensor_rows, self.scan_timing, self.board_status = {}, {}, {}
                    self.scan_round_trip_ms = None
                    self.diagnostic_error = ""
                    self.led_sent = None
                    if self.fault:
                        self.session.message = "Reconnected. Fault remains latched; resolve it and use Reset fault."
                elif kind == "poll":
                    self.board_status = result["status"]
                    self.scan_round_trip_ms = result["round_trip_ms"]
                    if "timing" in result or "diagnostic_error" in result:
                        self.scan_timing = result.get("timing", {})
                        self.diagnostic_error = result.get("diagnostic_error", "")
                    fault = result["status"].get("fault", "NONE")
                    if fault != "NONE":
                        self.latch_fault(fault)
                    if not result.get("owned_motion") and not self.session.motion_active and any(result["status"].get(key) == "1" for key in ("armed", "moving", "magnet")):
                        self.latch_fault("Unexpected active actuators")
                        self.submit("stop", lambda: self.link.request("STOP", timeout=0.6))
                elif kind in {"reset_fault", "resume"}:
                    mask, self.board_barrier = result
                    self.session.on_board(mask)
                    if self.session.game and not self.session.synchronized():
                        raise ValueError("Restore the accepted board position before reset or resume")
                    if kind == "reset_fault":
                        self.fault = ""
                        self.led_sent = None
                        self.session.message = "Fault reset verified; outputs are off. Press Resume to continue."
                    else:
                        self.session.resume()
            except Exception as exc:
                self.notice = f"Board communication failed: {exc}"
                self.latch_fault(str(exc))
                self.check_after = None
                if self.link and kind not in {"reset_fault", "resume"}:
                    old, self.link = self.link, None
                    try:
                        old.close()
                    except Exception:
                        pass
                if not self.link:
                    self.session.connection(False)
        if self.stop_job and self.stop_job.done():
            job, self.stop_job = self.stop_job, None
            try:
                job.result()
            except Exception as exc:
                self.notice = f"STOP not acknowledged: {exc}. Check actuator power and reconnect."
        if self.link:
            if self.link._failure:
                self.latch_fault("USB disconnected")
                self.notice = "Board disconnected. Reconnect in game setup."
                old, self.link = self.link, None
                old.close()
                self.session.connection(False)
            else:
                for _ in range(256):
                    try:
                        frame = self.link.events.get_nowait()
                    except queue.Empty:
                        break
                    try:
                        if frame.kind in {"BOARD", "EVENT", "SENSOR"} and frame.received_at <= self.board_barrier:
                            continue  # 已由更新的、请求关联的扫描覆盖，不能倒退到旧棋盘。
                        if frame.kind == "BOARD":
                            if not re.fullmatch(r"[0-9a-fA-F]{16}", frame.payload):
                                self.session.board_at = None
                                self.latch_fault("Invalid board data")
                                raise ValueError("Invalid board data")
                            raw = int(frame.payload, 16)
                            self.session.on_board(raw)
                            if self.check_after is not None and self.session.board_generation > self.check_after:
                                self.session.check()
                                self.check_after = None
                        elif frame.kind == "EVENT":
                            self.session.event(frame.payload)
                        elif frame.kind == "SENSOR":
                            row = fields(frame)
                            if re.fullmatch(r"[01]{3}", row.get("mux", "")) and re.fullmatch(r"[01]{8}", row.get("inputs", "")):
                                self.sensor_rows[row["mux"]] = row
                        elif frame.kind == "HELLO":
                            self.session.ready = False
                            if self.session.active:
                                self.latch_fault("Board restarted")
                        elif frame.kind == "FAULT":
                            self.latch_fault(frame.payload)
                    except Exception as exc:
                        self.notice = str(exc)
                if not self.job and now - self.last_poll >= 1.0:
                    self.last_poll = now
                    self.submit("poll", self.poll_board)
        if self.motion_job and self.motion_job.done():
            job, context = self.motion_job, self.motion_context
            self.motion_job = self.motion_context = None
            try:
                mask, barrier = job.result()
                if (context[0] is not self.link or context[1] != self.session.generation or
                        self.motion_cancel.is_set() or self.fault):
                    raise ValueError("Interrupted motion cannot advance the game")
                self.board_barrier = barrier
                self.session.finish_motion(context[2], mask)
            except Exception as exc:
                self.session.cancel_motion()
                self.latch_fault(str(exc))
        self.session.tick()
        if self.session.motion_active and (self.session.paused or not self.session.active):
            self.latch_fault("Motion interrupted by game pause or expiry")
        if self.session.active and not self.session.paused:
            self.session.maybe_search()
        self.feedback_update()
        self.led_diagnostics.update(self.link, normal_busy=self.led_job is not None)

    def state(self):
        # 诊断页面复用同一串口，不另开连接，也不会驱动电机或修改局面。
        state = self.session.state()
        age = None if self.session.board_at is None else max(0, round((self.now() - self.session.board_at) * 1000))
        state.update({"type": "state", "board_connected": self.link is not None,
                      "board_known": self.session.fresh(),
                      "board": f"{self.session.mask:016X}" if self.session.mask is not None and self.session.fresh() else None,
                      "board_age_ms": age, "port": self.port, "ports": self.available_ports,
                      "usb_busy": self.job is not None, "check_pending": self.check_after is not None,
                      "fault": self.fault, "error": self.notice,
                      "automatic_motion_enabled": self.automatic_motion,
                      "motion_busy": self.motion_job is not None,
                      "led_feedback_pending": self.led_job is not None,
                      "engine_error": self.session.hint_error})
        state["led_diagnostics"] = self.led_diagnostics.state()
        state["position_presets"] = PRESETS
        expected = None
        if self.session.game:
            from board_game import occupancy, fen_board
            expected = occupancy(fen_board(self.session.game.fen()))
        state.update({"expected_board": f"{expected:016X}" if expected is not None else None,
                      "board_status": self.board_status, "scan_timing": self.scan_timing,
                      "scan_round_trip_ms": self.scan_round_trip_ms,
                      "sensor_rows": self.sensor_rows if self.session.fresh() else {},
                      "diagnostic_error": self.diagnostic_error})
        return state

    def controller_lost(self):
        self.led_diagnostics.stop(exit_mode=True)
        if self.session.motion_active:
            self.latch_fault("UI disconnected during motion")
        if self.session.active and not self.session.paused:
            self.session.tick_clock_only()
            self.session.pause("UI disconnected. Reconnect and resume when ready.")

    def close(self):
        self.stop_motion()
        diagnostic_owned = self.led_diagnostics.owned
        if diagnostic_owned and self.led_job is not None:
            try:
                self.led_job.result()  # Drain older normal feedback before the final diagnostic clear.
            except Exception:
                pass
        self.led_diagnostics.close(self.link)
        if diagnostic_owned:
            print("LED diagnostics: " + self.led_diagnostics.message, flush=True)
        self.motion_io.shutdown(wait=True, cancel_futures=True)
        self.stop_io.shutdown(wait=True, cancel_futures=True)
        self.led_io.shutdown(wait=True, cancel_futures=True)
        self.io.shutdown(wait=True, cancel_futures=True)
        if self.job and self.job_kind == "connect":
            try:
                self.job.result().close()
            except Exception:
                pass
        if self.link:
            self.link.close()
        self.session.close()


class Server:
    # 一个本机控制端连接一个服务，统一管理串口和对局。
    def __init__(self, path, database=None):
        self.path = Path(path)
        if len(os.fsencode(path)) >= 100:
            raise ValueError("Unix socket path is too long")
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lock = open(str(path) + ".lock", "a")
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.path.unlink(missing_ok=True)
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.listener.bind(str(path))
        os.chmod(path, 0o600)
        self.listener.listen(1)
        self.listener.setblocking(False)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.listener, selectors.EVENT_READ)
        self.client = None
        self.incoming = bytearray()
        self.outgoing = bytearray()
        self.store = GameStore(database)
        self.store.interrupt_previous()
        self.core = UiCore(self.store)
        self.running = True
        self.last_state = -10.0

    def send(self, message):
        if not self.client:
            return
        self.outgoing.extend((json.dumps(message, ensure_ascii=True, separators=(",", ":")) + "\n").encode())
        if len(self.outgoing) > 131072:
            self.drop()

    def drop(self):
        if self.client:
            self.selector.unregister(self.client)
            self.client.close()
            self.client = None
            self.core.controller_lost()
        self.incoming.clear()
        self.outgoing.clear()

    def run(self):
        # 按换行拆分 JSON 请求，更新后台，并持续发送状态。
        while self.running:
            for key, _ in self.selector.select(0.005):
                if key.fileobj is self.listener:
                    client, _ = self.listener.accept()
                    client.setblocking(False)
                    if self.client:
                        client.close()
                    else:
                        self.client = client
                        self.selector.register(client, selectors.EVENT_READ)
                        self.send(self.core.state())
                else:
                    try:
                        chunk = self.client.recv(4096)
                        if not chunk:
                            self.drop()
                            continue
                        self.incoming.extend(chunk)
                        if len(self.incoming) > 16384:
                            self.drop()
                            continue
                        while b"\n" in self.incoming:
                            line, _, tail = self.incoming.partition(b"\n")
                            self.incoming[:] = tail
                            try:
                                request = json.loads(line)
                                if not isinstance(request, dict):
                                    raise ValueError("Expected a command object")
                                reply = self.core.handle(request)
                                if reply:
                                    self.send(reply)
                            except (ValueError, TypeError, OSError, RuntimeError) as exc:
                                self.core.notice = str(exc)
                            except Exception as exc:
                                self.core.notice = f"Operation failed: {type(exc).__name__}: {exc}"
                            self.send(self.core.state())
                    except (ConnectionError, OSError):
                        self.drop()
            board_generation = self.core.session.board_generation
            try:
                self.core.update()
            except Exception as exc:
                self.core.notice = f"Service error: {type(exc).__name__}: {exc}"
            # Push sensor changes immediately; clocks/status target a 20 Hz refresh.
            if self.core.session.board_generation != board_generation or self.now() - self.last_state >= 0.05:
                self.send(self.core.state())
                self.last_state = self.now()
            if self.client and self.outgoing:
                try:
                    sent = self.client.send(self.outgoing)
                    del self.outgoing[:sent]
                except BlockingIOError:
                    pass
                except (ConnectionError, OSError):
                    self.drop()

    @staticmethod
    def now():
        return time.monotonic()

    def close(self):
        self.drop()
        self.core.close()
        self.store.close()
        self.selector.close()
        self.listener.close()
        self.path.unlink(missing_ok=True)
        self.lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", type=Path, default=socket_path())
    parser.add_argument("--database")
    args = parser.parse_args()
    server = Server(args.socket, args.database)
    def stop(*_):
        server.running = False
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        server.run()
    finally:
        server.close()


if __name__ == "__main__":
    main()
````

## S03 — pi5/ui/src/scb_ui.c

Snapshot/subsystem: Before this task — baseline 9fe9b61. Original lines **1–1937**. SHA-256: `339b4e097e213cd3ca3cf8f14cb32861644cae765877034c4b158f0c5fde2ec3`.

Definitions (original line numbers): `font` L114; `root` L123; `box` L124; `text` L136; `clipped_text` L148; `button` L155; `disable` L181; `reload_players` L185; `shell` L196; `feature` L235; `home` L246; `setup` L262; `profiles` L333; `player_editor` L373; `history` L401; `dropdown_event` L441; `draw_position` L445; `board_setup` L483; `active_game` L524; `diagnostic_square` L601; `diagnostics` L607; `coaching_page` L659; `instructions` L674; `review` L700; `move_editor` L729; `delete_dialog` L754; `save_player` L764; `editor_event` L784; `operation_error` L788; `service_online` L801; `state_flag` L804; `label_value` L805; `button_value` L808; `command` L811; `request_history` L826; `end_dialog` L827; `refresh_live` L838; `click` L1069; `scb_ui_show` L1271; `scb_ui_init` L1316; `scb_ui_shutdown` L1336; `scb_ui_quit_requested` L1343; `scb_ui_preview_setup` L1344; `scb_ui_preview_feedback` L1350; `scb_ui_text_input` L1362; `scb_ui_backspace` L1365; `scb_ui_submit` L1368; `scb_ui_tick` L1374; `scb_ui_screen_name` L1416; `scb_ui_write_hotspots` L1417; `press` L1433; `label_bounds` L1443; `scb_ui_smoke_test` L1461; `wait_json` L1675; `scb_ui_service_test` L1688; `press_action` L1817; `feedback_test_stage` L1824; `wait_preset_ui` L1832; `scb_ui_custom_service_test` L1848.

````c
/* Native Pi UI: real players, local service events, physical games and saved review. */
#include "scb_ui.h"
#include "player_store.h"
#include "ui_bridge.h"
#include <inttypes.h>
#include <stdarg.h>
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BG 0xF8F7F3
#define PAPER 0xFFFFFF
#define INK 0x20231F
#define MUTED 0x666A60
#define GOLD 0xCEB888
#define SOFT 0xEEE8DB
#define RED 0xA94337

typedef enum {
    A_NONE, A_NAV, A_SELECT, A_NEW, A_EDIT, A_SAVE, A_CANCEL, A_DELETE,
    A_CONFIRM_DELETE, A_PAGE, A_RETRY, A_MODE, A_SIDE, A_CLOCK, A_PICK,
    A_USE_PLAYER, A_PREPARE, A_CHECK, A_VERIFIED, A_START, A_PAUSE, A_END,
    A_CONFIRM_END, A_HINT, A_CONFIRM_MOVE, A_PROMOTE, A_CONNECT,
    A_HISTORY_PAGE, A_REVIEW, A_REVIEW_STEP, A_GUIDANCE, A_SCAN, A_SQUARE, A_CONFIRM_COMPUTER, A_COACH, A_COACH_RETRY,
    A_RESET_FAULT, A_EXECUTE_COMPUTER, A_ROTATE_DIAGNOSTICS, A_QUIT,
    A_LED_OPEN, A_LED_START, A_LED_PAUSE, A_LED_RESUME, A_LED_STOP, A_LED_RESTART,
    A_LED_COLOR, A_LED_SQUARE, A_LED_CLEAR, A_LED_PATTERN,
    A_POSITION_KIND, A_CUSTOM_PIECE, A_CUSTOM_SQUARE, A_CUSTOM_CLEAR, A_CUSTOM_STANDARD,
    A_CUSTOM_TURN, A_CUSTOM_VALIDATE, A_PRESET_LOAD, A_FEN_APPLY, A_ADVANCED_APPLY, A_CUSTOM_CASTLE, A_CUSTOM_PAGE,
    A_PRESET_SAVE, A_PRESET_SECTION, A_PRESET_RENAME, A_PRESET_DELETE, A_PRESET_SUBMIT, A_PRESET_CANCEL
} Action;
typedef struct {
    lv_obj_t *obj;
    const char *id, *target;
    Action action;
    int64_t value;
} Hit;
static Hit hits[128];
static unsigned hit_count;
static UiScreen current;
static PlayerStore store;
static ScbPlayer rows[SCB_PLAYER_PAGE_SIZE], selected;
static int row_count, player_count, page_offset;
static bool data_ok;
static bool quit_requested;
static int64_t editing_id, deleting_id;
static lv_obj_t *name_input, *form_error;
static char database_path[4096];
static const char *screen_names[] = {"home", "setup", "profiles", "history", "player-editor", "board-setup", "game", "review", "move-editor", "diagnostics", "instructions", "coaching", "board-test", "led-test", "led-auto", "led-manual", "led-current", "custom-editor", "position-presets", "fen-import", "position-advanced", "required-pieces"};
static const char *mode_codes[] = {"pvp", "pvc", "coach"};
static const char *mode_titles[] = {"Two players", "Vs computer", "With coaching"};
static UiBridge bridge;
static struct {
    /* 界面中的临时选择；真正的对局状态由 Python 后台确认。 */
    int mode, human, minutes, pick_side, port_index, history_offset, review_return;
    ScbPlayer white, black;
    bool verified, show_hint, ending, review_pending, reconnecting, guidance[2], human_guidance;
    int selected_square, coach[2], diagnostic_rotation;
    int64_t review_id, review_ply, review_total;
    char instruction_move[8];
} config;
static lv_obj_t *title_label, *status_label, *clock_labels[2], *last_move_label;
static lv_obj_t *pause_button, *hint_button, *end_button, *move_button;
static lv_obj_t *check_button, *start_button, *verified_button, *connection_button;
static lv_obj_t *port_dropdown;
static lv_obj_t *review_count, *review_move, *review_previous, *review_next, *continue_button;
static lv_obj_t *piece_images[64], *sensor_tiles[64], *custom_tiles[64], *setup_tiles[64];
static uint64_t setup_expected;
static lv_obj_t *coaching_buttons[2], *coaching_text, *coaching_retry;
static lv_obj_t *guidance_buttons[3], *scan_button, *sensor_detail, *sensor_timing, *computer_confirm;
static lv_obj_t *fault_reset_button, *automatic_button;
static char local_notice[256], port_options[1600];
static unsigned last_changes;
static uint32_t last_live_refresh;
static bool end_dialog_open;
static int led_color_choice, led_pending_screen = -1;
static lv_obj_t *led_tiles[64], *led_summary, *led_message, *led_controls[8], *led_entry[3];
static struct {
    bool custom, valid, continue_after_validate, starting, displayed_known;
    uint64_t displayed_mask;
    unsigned revision;
    int piece, preset_offset, required_offset;
    int preset_section, preset_dialog;
    unsigned preset_request_id;
    bool save_after_validate, preset_loading, preset_pending;
    char preset_target[48];
    lv_obj_t *preset_error, *preset_submit, *preset_cancel;
    char fen[201], import_fen[201], cells[64], side, rights[8], ep[4], half[16], full[16], message[256];
    lv_obj_t *half_input, *full_input, *ep_input, *keyboard;
    int castle_bits;
} position;
static void position_reset(void);
static void position_action(Hit hit);
static void position_reply(void);
static void custom_editor(void);
static void preset_positions(void);
static void preset_request_list(void);
static void preset_dialog(bool rename, int index);
static void preset_delete_dialog(int index);
static void preset_reply(void);
static void preset_action(Hit hit);
static void fen_import(void);
static void position_advanced(void);
static void required_pieces(void);
static bool service_online(void);
static bool state_flag(const char *path);
static void refresh_live(void);
static void request_history(void);
static void draw_position(int x, int y, int size, const char *fen);
static int diagnostic_square(int row, int column, int quarter_turns);
static bool command(const char *format, ...);

static const lv_font_t *font(int size) {
    switch(size) {
        case 20: return &lv_font_montserrat_20;
        case 28: return &lv_font_montserrat_28;
        case 32: return &lv_font_montserrat_32;
        case 40: return &lv_font_montserrat_40;
        default: return &lv_font_montserrat_24;
    }
}
static lv_obj_t *root(void) { return lv_screen_active(); }
static lv_obj_t *box(lv_obj_t *parent, int x, int y, int w, int h, uint32_t fill, int radius) {
    /* 卡片的公共样式；坐标相对于 parent，而不是始终相对于屏幕。 */
    lv_obj_t *o = lv_obj_create(parent);
    lv_obj_remove_style_all(o);
    lv_obj_set_pos(o, x, y);
    lv_obj_set_size(o, w, h);
    lv_obj_set_style_bg_color(o, lv_color_hex(fill), 0);
    lv_obj_set_style_bg_opa(o, LV_OPA_COVER, 0);
    lv_obj_set_style_radius(o, radius, 0);
    lv_obj_remove_flag(o, LV_OBJ_FLAG_SCROLLABLE);
    return o;
}
static lv_obj_t *text(lv_obj_t *parent, const char *value, int x, int y, int w, int size, uint32_t color) {
    /* 创建文字控件，统一字体、颜色和自动换行。 */
    lv_obj_t *o = lv_label_create(parent);
    lv_obj_set_pos(o, x, y);
    lv_obj_set_width(o, w);
    lv_obj_set_style_text_font(o, font(size), 0);
    lv_obj_set_style_text_color(o, lv_color_hex(color), 0);
    lv_obj_set_style_text_line_space(o, 5, 0);
    lv_label_set_long_mode(o, LV_LABEL_LONG_WRAP);
    lv_label_set_text(o, value);
    return o;
}
static void clipped_text(lv_obj_t *parent, const char *value, int x, int y, int w, int size, uint32_t color) {
    lv_obj_t *label = text(parent, value, x, y, w, size, color);
    lv_label_set_long_mode(label, LV_LABEL_LONG_DOT);
    lv_obj_set_height(label, 40);
}
static void click(lv_event_t *event);
static void editor_event(lv_event_t *event);
static lv_obj_t *button(lv_obj_t *parent, const char *title, int x, int y, int w, int h,
                        bool primary, const char *id, Action action, int64_t value, const char *target) {
    /* 创建按钮并绑定动作；真正点击后统一进入 click()。 */
    lv_obj_t *b = lv_button_create(parent);
    lv_obj_remove_style_all(b);
    lv_obj_set_pos(b, x, y);
    lv_obj_set_size(b, w, h);
    lv_obj_set_style_radius(b, 20, 0);
    lv_obj_set_style_bg_color(b, lv_color_hex(primary ? INK : SOFT), 0);
    lv_obj_set_style_bg_opa(b, LV_OPA_COVER, 0);
    lv_obj_set_style_bg_color(b, lv_color_hex(primary ? 0x3A4035 : 0xDDD3BF), LV_STATE_PRESSED);
    lv_obj_set_style_bg_color(b, lv_color_hex(0xE6E5DF), LV_STATE_DISABLED);
    lv_obj_set_style_text_color(b, lv_color_hex(primary ? PAPER : INK), 0);
    lv_obj_set_style_text_color(b, lv_color_hex(0x92978C), LV_STATE_DISABLED);
    lv_obj_set_style_text_font(b, font(28), 0);
    lv_obj_t *label = lv_label_create(b);
    lv_label_set_text(label, title);
    lv_obj_set_width(label, w - 28);
    lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_CENTER, 0);
    lv_obj_center(label);
    if(hit_count >= sizeof(hits) / sizeof(hits[0])) abort();
    Hit *hit = &hits[hit_count++];
    *hit = (Hit){b, id, target, action, value};
    lv_obj_add_event_cb(b, click, LV_EVENT_CLICKED, hit);
    return b;
}
static void disable(lv_obj_t *o, bool condition) {
    if(condition) lv_obj_add_state(o, LV_STATE_DISABLED);
    else lv_obj_remove_state(o, LV_STATE_DISABLED);
}
static bool reload_players(void) {
    memset(&selected, 0, sizeof(selected));
    row_count = player_count = 0;
    data_ok = player_store_page(&store, page_offset, rows, &row_count, &player_count);
    if(data_ok && page_offset && page_offset >= player_count) {
        page_offset = player_count ? ((player_count - 1) / SCB_PLAYER_PAGE_SIZE) * SCB_PLAYER_PAGE_SIZE : 0;
        data_ok = player_store_page(&store, page_offset, rows, &row_count, &player_count);
    }
    if(data_ok) data_ok = player_store_selected(&store, &selected);
    return data_ok;
}
static void shell(const char *title, const char *subtitle) {
    /* 清理上一页控件并建立公共页头；后台的游戏状态不在这里删除。 */
    lv_obj_clean(root());
    hit_count = 0;
    name_input = form_error = NULL;
    title_label = status_label = last_move_label = NULL;
    clock_labels[0] = clock_labels[1] = NULL;
    pause_button = hint_button = end_button = move_button = NULL;
    check_button = start_button = verified_button = connection_button = NULL;
    port_dropdown = NULL;
    coaching_buttons[0] = coaching_buttons[1] = coaching_text = coaching_retry = NULL;
    for(int i = 0; i < 3; ++i) guidance_buttons[i] = NULL;
    scan_button = sensor_detail = sensor_timing = computer_confirm = NULL;
    fault_reset_button = automatic_button = NULL;
    memset(sensor_tiles, 0, sizeof(sensor_tiles));
    memset(custom_tiles, 0, sizeof(custom_tiles));
    memset(setup_tiles, 0, sizeof(setup_tiles));
    review_count = review_move = review_previous = review_next = continue_button = NULL;
    memset(piece_images, 0, sizeof(piece_images));
    end_dialog_open = false;
    lv_obj_set_style_bg_color(root(), lv_color_hex(BG), 0);
    lv_obj_set_style_text_color(root(), lv_color_hex(INK), 0);
    lv_obj_remove_flag(root(), LV_OBJ_FLAG_SCROLLABLE);
    button(root(), "Quit Game", 32, 16, 240, 56, false, "quit-game", A_QUIT, 0, "desktop");
    if(current != UI_HOME) {
        /* 回放可能从不同页面进入，返回时使用记住的来源。 */
        UiScreen back = current == UI_PLAYER_EDITOR ? UI_PROFILES :
            current == UI_CUSTOM_EDITOR ? UI_SETUP :
            current == UI_POSITION_PRESETS || current == UI_FEN_IMPORT || current == UI_POSITION_ADVANCED ? UI_CUSTOM_EDITOR :
            current == UI_REQUIRED_PIECES ? UI_BOARD_SETUP :
            current == UI_REVIEW ? (UiScreen)config.review_return : (current == UI_MOVE_EDITOR || current == UI_INSTRUCTIONS || current == UI_COACHING) ? UI_GAME :
            current == UI_BOARD_SETUP ? (config.reconnecting ? UI_GAME : UI_SETUP) :
            current == UI_DIAGNOSTICS || current == UI_LED_TEST ? UI_BOARD_TEST :
            current == UI_LED_AUTO || current == UI_LED_MANUAL || current == UI_LED_CURRENT ? UI_LED_TEST : UI_HOME;
        button(root(), LV_SYMBOL_LEFT, 32, 88, 80, 80, false, "back", A_NAV, back, screen_names[back]);
    }
    title_label = text(root(), title, current == UI_HOME ? 32 : 136, 104, current == UI_HOME ? 656 : 552, 40, INK);
    text(root(), subtitle, 32, 190, 656, 24, MUTED);
}
static void feature(const char *title, const char *description, const char *symbol,
                    int x, int y, const char *id, UiScreen destination, bool primary) {
    bool has_page = destination < UI_SCREEN_COUNT;
    lv_obj_t *b = button(root(), "", x, y, 320, 244, primary, id,
                         has_page ? A_NAV : A_NONE, has_page ? destination : 0,
                         has_page ? screen_names[destination] : NULL);
    uint32_t color = primary ? PAPER : INK;
    text(b, symbol, 24, 26, 100, 40, primary ? GOLD : MUTED);
    text(b, title, 24, 104, 272, 32, color);
    if(description[0]) text(b, description, 24, 158, 272, 20, primary ? 0xDCDDD4 : MUTED);
}
static void home(void) {
    /* 主菜单四个入口，加上实际选中的玩家和当前游戏状态。 */
    reload_players();
    shell("Smart Chess Board", "Play, manage players and review your recorded games.");
    feature("New game", "Two players, computer\nor AI coaching", LV_SYMBOL_PLAY, 32, 280, "new-game", UI_SETUP, true);
    feature("Players", "Create, select and\nmanage saved players", LV_SYMBOL_DIRECTORY, 368, 280, "players", UI_PROFILES, false);
    feature("History", "Recorded results\nand move-by-move review", LV_SYMBOL_LIST, 32, 544, "history", UI_HISTORY, false);
    feature("Board test", "Sensor view and\nisolated LED diagnostics", LV_SYMBOL_SETTINGS, 368, 544, "diagnostics", UI_BOARD_TEST, false);
    lv_obj_t *card = box(root(), 32, 836, 656, 144, PAPER, 24);
    text(card, "SELECTED PLAYER", 24, 22, 608, 20, MUTED);
    clipped_text(card, !data_ok ? "Database unavailable" : selected.id ? selected.name : "No player selected", 24, 68, 608, 32, INK);
    status_label = text(root(), "", 32, 1012, 656, 24, MUTED);
    lv_obj_set_height(status_label, 84);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    continue_button = button(root(), "Open current game", 32, 1120, 656, 88, false, "continue-game", A_NAV, UI_GAME, "game");
}
static void setup(void) {
    /* 读取玩家并显示模式、执棋颜色和时间；此时还没有正式开局。 */
    reload_players();
    if(config.white.id) player_store_get(&store, config.white.id, &config.white);
    if(config.black.id) player_store_get(&store, config.black.id, &config.black);
    if(config.mode != 1 && !config.white.id && selected.id) config.white = selected;
    if(config.mode == 1) {
        ScbPlayer *human = config.human ? &config.black : &config.white;
        if(!human->id && selected.id) *human = selected;
    }
    shell("New game", "Choose how to play and where to begin.");
    text(root(), "STARTING POSITION", 32, 242, 656, 20, MUTED);
    button(root(), "Traditional", 32, 280, 320, 56, !position.custom, "position-traditional", A_POSITION_KIND, 0, NULL);
    button(root(), "Custom Mode", 368, 280, 320, 56, position.custom, "position-custom", A_POSITION_KIND, 1, "custom-editor");
    text(root(), "GAME MODE", 32, 342, 656, 20, MUTED);
    const char *names[] = {"Two\nplayers", "Vs\ncomputer", "With\ncoaching"};
    for(int i = 0; i < 3; ++i)
        button(root(), names[i], 32+i*224, 376, 208, 76, config.mode == i,
               i == 0 ? "mode-pvp" : i == 1 ? "mode-computer" : "mode-coach", A_MODE, i, NULL);
    text(root(), "PLAYERS / TAP TO CHOOSE", 32, 460, 656, 20, MUTED);
    ScbPlayer *players[] = {&config.white, &config.black};
    for(int i = 0; i < 2; ++i) {
        bool computer = config.mode == 1 && i != config.human;
        lv_obj_t *b = button(root(), "", 32+i*336, 504, 320, 144, false,
                             i ? "choose-black" : "choose-white", A_PICK, i, "profiles");
        text(b, i ? "BLACK" : "WHITE", 24, 20, 272, 20, MUTED);
        clipped_text(b, computer ? "Stockfish" : players[i]->id ? players[i]->name : "Choose player", 24, 68, 272, 24, INK);
        disable(b, computer);
    }
    if(config.mode == 1) {
        text(root(), "YOUR SIDE", 32, 690, 656, 20, MUTED);
        button(root(), "White", 32, 736, 320, 80, !config.human, "side-white", A_SIDE, 0, NULL);
        button(root(), "Black", 368, 736, 320, 80, config.human != 0, "side-black", A_SIDE, 1, NULL);
    } else if(config.mode == 2) {
        text(root(), "AI COACHING / EACH PLAYER CHOOSES", 32, 678, 656, 20, MUTED);
        for(int i = 0; i < 2; ++i) {
            text(root(), i ? "Black" : "White", 32, 728+i*68, 140, 24, INK);
            button(root(), "ON", 200, 716+i*68, 224, 56, config.coach[i] == 1,
                   i ? "coach-black-on" : "coach-white-on", A_COACH, i*2+1, NULL);
            button(root(), "OFF", 440, 716+i*68, 248, 56, config.coach[i] == 0,
                   i ? "coach-black-off" : "coach-white-off", A_COACH, i*2, NULL);
        }
    } else {
        text(root(), "Two people playing on the physical board.", 32, 710, 656, 24, MUTED);
        text(root(), "Only legal, matching moves advance the game.", 32, 760, 656, 20, MUTED);
    }
    text(root(), "TIME CONTROL", 32, 860, 656, 20, MUTED);
    const int minutes[] = {5, 10, 0};
    const char *times[] = {"5 min", "10 min", "No clock"};
    for(int i = 0; i < 3; ++i)
        button(root(), times[i], 32+i*224, 904, 208, 88, config.minutes == minutes[i],
               i == 0 ? "clock-five" : i == 1 ? "clock-ten" : "clock-none", A_CLOCK, minutes[i], NULL);
    if(config.mode == 0) {
        for(int i = 0; i < 2; ++i) {
            char label[40];
            snprintf(label, sizeof(label), "%s Guidance: %s", i ? "Black" : "White", config.guidance[i] ? "ON" : "OFF");
            lv_obj_t *control = button(root(), label, 32+i*336, 1010, 320, 64, false,
                                      i ? "setup-guidance-black" : "setup-guidance", A_GUIDANCE, i, NULL);
            lv_obj_set_style_text_font(control, font(20), 0);
        }
    } else if(config.mode == 1) {
        lv_obj_t *control = button(root(), config.human_guidance ? "Human Player Guidance: ON" : "Human Player Guidance: OFF",
                                  32, 1010, 656, 64, false, "setup-guidance-human", A_GUIDANCE, 2, NULL);
        lv_obj_set_style_text_font(control, font(24), 0);
    } else if(config.mode == 2)
        text(root(), "Online AI advice is optional for each player.", 32, 1020, 656, 20, MUTED);
    status_label = text(root(), "", 32, 1084, 656, 20, RED);
    lv_obj_set_height(status_label, 36);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    button(root(), "Set up the board  " LV_SYMBOL_RIGHT, 32, 1128, 656, 96, true, "prepare", A_PREPARE, 0, "board-setup");
}
static void profiles(void) {
    /* 每次从数据库读取玩家；没有记录时显示空状态，不填入示例。 */
    reload_players();
    shell("Players", "Create and manage your saved player profiles.");
    char count[64];
    snprintf(count, sizeof(count), "%d saved player%s", player_count, player_count == 1 ? "" : "s");
    text(root(), data_ok ? count : "Player database unavailable", 32, 260, 656, 24, data_ok ? MUTED : RED);
    if(!data_ok || !player_count) {
        lv_obj_t *empty = box(root(), 32, 314, 656, 332, PAPER, 24);
        text(empty, data_ok ? "No players yet" : "Could not load players", 24, 32, 608, 32, INK);
        text(empty, data_ok ? "Create your first player below.\nNames are saved on this Pi." : store.error,
             24, 112, 608, 24, data_ok ? MUTED : RED);
    } else {
        for(int i = 0; i < row_count; ++i) {
            bool active = selected.id == rows[i].id;
            lv_obj_t *b = button(root(), "", 32, 314 + i * 114, 656, 100, active,
                                 "select-player", A_SELECT, rows[i].id, NULL);
            clipped_text(b, rows[i].name, 24, 14, 608, 28, active ? PAPER : INK);
            text(b, active ? "Selected" : "Tap to select", 24, 60, 608, 20, active ? 0xDCDDD4 : MUTED);
        }
    }
    disable(button(root(), LV_SYMBOL_LEFT, 32, 784, 120, 64, false, "previous-players", A_PAGE, -1, NULL), !data_ok || !page_offset);
    disable(button(root(), LV_SYMBOL_RIGHT, 568, 784, 120, 64, false, "next-players", A_PAGE, 1, NULL), !data_ok || page_offset + row_count >= player_count);
    char page[64];
    snprintf(page, sizeof(page), "Page %d / %d", page_offset / SCB_PLAYER_PAGE_SIZE + 1,
             player_count ? (player_count - 1) / SCB_PLAYER_PAGE_SIZE + 1 : 1);
    lv_obj_t *page_label = text(root(), data_ok ? page : "Unavailable", 178, 800, 364, 24, MUTED);
    lv_obj_set_style_text_align(page_label, LV_TEXT_ALIGN_CENTER, 0);
    char choice[80];
    snprintf(choice, sizeof(choice), "Selected: %s", selected.id ? selected.name : "None");
    ScbPlayerStats stats = {0};
    bool stats_ok = data_ok && selected.id && player_store_stats(&store, selected.id, &stats);
    if(stats_ok) snprintf(choice, sizeof(choice), "Completed: %d   W: %d   L: %d   Draw: %d", stats.completed, stats.wins, stats.losses, stats.draws);
    clipped_text(root(), !data_ok ? "Selection unavailable" : stats_ok ? choice : "Select a player to view game counts", 32, 850, 656, 20, MUTED);
    button(root(), data_ok ? "Create player" : "Retry database", 32, 892, 656, 84, true,
           data_ok ? "create-player" : "retry-database", data_ok ? A_NEW : A_RETRY, 0, "player-editor");
    disable(button(root(), "Rename", 32, 996, 320, 80, false, "rename-player", A_EDIT, 0, "player-editor"), !data_ok || !selected.id);
    disable(button(root(), "Delete", 368, 996, 320, 80, false, "delete-player", A_DELETE, selected.id, NULL), !data_ok || !selected.id);
    disable(button(root(), "Use selected player", 32, 1112, 656, 88, true, "use-player", A_USE_PLAYER, 0, "setup"), !data_ok || !selected.id);
}
static void player_editor(void) {
    /* 新建和改名共用输入页，将屏幕键盘绑定到名字输入框。 */
    shell(editing_id ? "Rename player" : "Create player", "Save a player name to your local database.");
    text(root(), "PLAYER NAME", 32, 272, 656, 20, MUTED);
    name_input = lv_textarea_create(root());
    lv_obj_set_pos(name_input, 32, 316);
    lv_obj_set_size(name_input, 656, 104);
    lv_obj_set_style_text_font(name_input, font(28), 0);
    lv_textarea_set_one_line(name_input, true);
    lv_obj_set_height(name_input, 104);
    lv_textarea_set_max_length(name_input, SCB_PLAYER_NAME_MAX);
    lv_textarea_set_placeholder_text(name_input, "Enter a name");
    lv_textarea_set_text(name_input, editing_id ? selected.name : "");
    lv_obj_add_event_cb(name_input, editor_event, LV_EVENT_READY, NULL);
    form_error = text(root(), "", 32, 448, 656, 24, RED);
    lv_obj_set_height(form_error, 88);
    lv_label_set_long_mode(form_error, LV_LABEL_LONG_DOT);
    text(root(), "1-24 characters. Use English letters, numbers,\nspaces or punctuation. Names must be unique.", 32, 552, 656, 20, MUTED);
    lv_obj_t *keyboard = lv_keyboard_create(root());
    lv_obj_set_align(keyboard, LV_ALIGN_TOP_LEFT);
    lv_obj_set_pos(keyboard, 16, 684);
    lv_obj_set_size(keyboard, 688, 420);
    lv_obj_set_style_text_font(keyboard, font(24), 0);
    lv_keyboard_set_textarea(keyboard, name_input);
    lv_obj_add_event_cb(keyboard, editor_event, LV_EVENT_CANCEL, NULL);
    button(root(), "Save player", 32, 1140, 320, 88, true, "save-player", A_SAVE, 0, NULL);
    button(root(), "Cancel", 368, 1140, 320, 88, false, "cancel-editor", A_CANCEL, 0, "profiles");
}
static void history(void) {
    /* 显示后台查询出的真实对局；点击卡片后请求这局的回放。 */
    shell("Game history", "Real recorded games, including unfinished sessions.");
    int64_t total = ui_json_int(&bridge, bridge.history, "$.total", -1);
    int64_t offset = ui_json_int(&bridge, bridge.history, "$.offset", config.history_offset);
    if(total <= 0) {
        lv_obj_t *card = box(root(), 32, 320, 656, 320, PAPER, 24);
        text(card, total == 0 ? "No saved games yet" : "History is not loaded", 24, 36, 608, 32, INK);
        text(card, total == 0 ? "Completed and interrupted games will appear here." : "Waiting for the local game service.", 24, 124, 608, 24, MUTED);
    } else {
        for(int i = 0; i < 4; ++i) {
            char path[80], white[40], black[40], result[32], state[32], title[128], date[40], mode[16];
            snprintf(path, sizeof(path), "$.games[%d].id", i);
            int64_t id = ui_json_int(&bridge, bridge.history, path, 0);
            if(!id) break;
            snprintf(path, sizeof(path), "$.games[%d].white", i);
            ui_json_text(&bridge, bridge.history, path, white, sizeof(white));
            snprintf(path, sizeof(path), "$.games[%d].black", i);
            ui_json_text(&bridge, bridge.history, path, black, sizeof(black));
            snprintf(path, sizeof(path), "$.games[%d].result", i);
            ui_json_text(&bridge, bridge.history, path, result, sizeof(result));
            snprintf(path, sizeof(path), "$.games[%d].status", i);
            ui_json_text(&bridge, bridge.history, path, state, sizeof(state));
            lv_obj_t *b = button(root(), "", 32, 290+i*190, 656, 166, false, "review-game", A_REVIEW, id, "review");
            snprintf(title, sizeof(title), "%s vs %s", white, black);
            clipped_text(b, title, 24, 22, 608, 28, INK);
            snprintf(title, sizeof(title), "%s / %s", result, state);
            text(b, title, 24, 66, 608, 24, MUTED);
            snprintf(path, sizeof(path), "$.games[%d].created_at", i);
            ui_json_text(&bridge, bridge.history, path, date, sizeof(date));
            snprintf(path, sizeof(path), "$.games[%d].mode", i);
            ui_json_text(&bridge, bridge.history, path, mode, sizeof(mode));
            snprintf(title, sizeof(title), "%s / %s", date, mode);
            clipped_text(b, title, 24, 112, 608, 20, MUTED);
        }
    }
    disable(button(root(), LV_SYMBOL_LEFT " Previous", 32, 1090, 320, 88, false, "previous-history", A_HISTORY_PAGE, -4, NULL), total < 0 || offset <= 0);
    disable(button(root(), "Next " LV_SYMBOL_RIGHT, 368, 1090, 320, 88, false, "next-history", A_HISTORY_PAGE, 4, NULL), total < 0 || offset + 4 >= total);
    status_label = text(root(), "", 32, 1192, 656, 20, RED);
}
static void dropdown_event(lv_event_t *event) {
    lv_obj_t *o = lv_event_get_target(event);
    if(o == port_dropdown) config.port_index = (int)lv_dropdown_get_selected(o);
}
static void draw_position(int x, int y, int size, const char *fen) {
    /* 按 FEN 绘制棋子，用于开局目标图和历史回放。 */
    char pieces[64];
    memset(pieces, '.', sizeof(pieces));
    if(fen) {
        unsigned index = 0;
        for(const char *p = fen; *p && *p != ' ' && index < 64; ++p) {
            if(*p >= '1' && *p <= '8') index += (unsigned)(*p - '0');
            else if(*p != '/') pieces[index++] = *p;
        }
    }
    int cell = size / 8;
    if(current == UI_BOARD_SETUP) setup_expected = 0;
    for(int r = 0; r < 8; ++r) {
        char rank[2] = {(char)('8'-r), 0};
        text(root(), rank, x-24, y+r*cell+cell/2-12, 20, 20, MUTED);
        for(int c = 0; c < 8; ++c) {
            int square = diagnostic_square(r, c, config.diagnostic_rotation);
            int index = (7-square/8)*8+square%8; /* 所有棋盘共用传感器页方向；FEN 存储不变。 */
            if(current == UI_BOARD_SETUP && pieces[index]!='.') setup_expected |= UINT64_C(1)<<square;
            lv_obj_t *tile = box(root(), x+c*cell, y+r*cell, cell, cell, ((square/8+square%8)&1) ? 0xA49B85 : 0xE9E3D5, 0);
            piece_images[index] = lv_image_create(tile);
            lv_obj_center(piece_images[index]);
            if(pieces[index] == '.') lv_obj_add_flag(piece_images[index], LV_OBJ_FLAG_HIDDEN);
            else {
                char path[2048];
                bool white = pieces[index] >= 'A' && pieces[index] <= 'Z';
                char piece = white ? (char)(pieces[index] + ('a'-'A')) : pieces[index];
                snprintf(path, sizeof(path), "P:%s/%s-%c.png", SCB_UI_ASSET_DIR, white ? "white" : "black", piece);
                lv_image_set_src(piece_images[index], path);
            }
        }
    }
    for(int c = 0; c < 8; ++c) {
        char file[2] = {(char)('a'+c), 0};
        text(root(), file, x+c*cell+cell/2-6, y+size+10, 22, 20, MUTED);
    }
}
static void board_setup(void) {
    /* 图中是目标摆放，不是传感器实况；检查占用后还需人工确认棋种。 */
    config.reconnecting = state_flag("$.active");
    shell(config.reconnecting ? "Board connection" : "Set up the board",
          config.reconnecting ? "Reconnect and restore the last accepted position." :
          "Target layout / sensors detect presence, not piece type.");
    text(root(), mode_titles[config.mode], 32, 252, 656, 20, MUTED);
    button(root(), "Pieces / differences", 368, 860, 320, 48, false, "required-pieces", A_NAV, UI_REQUIRED_PIECES, "required-pieces");
    /* 此处是开局连接，独立 Board test 页复用同一个后台连接。 */
    port_dropdown = lv_dropdown_create(root());
    lv_obj_set_pos(port_dropdown, 32, 300);
    lv_obj_set_size(port_dropdown, 432, 64);
    lv_obj_set_style_text_font(port_dropdown, font(24), 0);
    lv_dropdown_set_options(port_dropdown, "No USB serial ports");
    lv_obj_add_event_cb(port_dropdown, dropdown_event, LV_EVENT_VALUE_CHANGED, NULL);
    port_options[0] = '\0';
    connection_button = button(root(), "Connect board", 480, 300, 208, 64, true, "connect-board", A_CONNECT, 0, NULL);
    lv_obj_set_style_text_font(connection_button, font(24), 0);
    char fen[201];
    bool saved_position = config.reconnecting && ui_json_text(&bridge, bridge.state, "$.fen", fen, sizeof(fen));
    draw_position(144, 390, 432, saved_position ? fen : position.custom ? position.fen : "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR");
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int square=diagnostic_square(row,col,config.diagnostic_rotation);
        /* 在棋子上方绘制透明边框，避免图片遮住红框。 */
        setup_tiles[square]=box(root(),144+col*54,390+row*54,54,54,PAPER,0);
        lv_obj_set_style_bg_opa(setup_tiles[square],LV_OPA_TRANSP,0);
        lv_obj_remove_flag(setup_tiles[square],LV_OBJ_FLAG_CLICKABLE);
    }
    status_label = text(root(), "", 32, 914, 656, 20, MUTED);
    lv_obj_set_height(status_label, 60);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    if(config.reconnecting) {
        /* 对局断线时复用连接入口；不会创建新对局或重置当前棋局。 */
        button(root(), "Return to game", 32, 988, 656, 72, true, "return-game", A_NAV, UI_GAME, "game");
        return;
    }
    check_button = button(root(), "Check position", 32, 988, 656, 72, false, "check-position", A_CHECK, 0, NULL);
    verified_button = button(root(), "I verified piece types and colors", 32, 1080, 656, 64, false, "verify-pieces", A_VERIFIED, 0, NULL);
    lv_obj_set_style_text_font(verified_button, font(24), 0);
    start_button = button(root(), "Start game", 32, 1160, 656, 64, true, "start-game", A_START, 0, "game");
}
static void active_game(void) {
    /* 先创建时钟和状态控件，后续由 refresh_live() 更新内容。 */
    shell("Current game", "Live turns, clocks and accepted physical moves.");
    for(int i = 0; i < 2; ++i) {
        lv_obj_t *card = box(root(), 32+i*336, 266, 320, 180, PAPER, 24);
        text(card, i ? "BLACK" : "WHITE", 24, 18, 272, 20, MUTED);
        char name[40];
        ui_json_text(&bridge, bridge.state, i ? "$.black" : "$.white", name, sizeof(name));
        clipped_text(card, name[0] ? name : "Not started", 24, 55, 272, 24, INK);
        clock_labels[i] = text(card, "--:--", 24, 100, 272, 40, INK);
    }
    lv_obj_t *last = box(root(), 32, 472, 656, 96, SOFT, 20);
    text(last, "LAST MOVE", 24, 18, 240, 20, MUTED);
    last_move_label = text(last, "No moves yet", 286, 28, 346, 28, INK);
    lv_obj_t *info = box(root(), 32, 590, 656, 310, PAPER, 24);
    text(info, "GAME STATUS / MOVE FEEDBACK", 24, 20, 608, 20, MUTED);
    /* 多个错误格子可上下滚动查看，不能用省略号截掉恢复指引。 */
    lv_obj_t *feedback = box(info, 24, 76, 608, 160, PAPER, 0);
    lv_obj_add_flag(feedback, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_scroll_dir(feedback, LV_DIR_VER);
    lv_obj_set_scrollbar_mode(feedback, LV_SCROLLBAR_MODE_AUTO);
    status_label = text(feedback, "", 0, 0, 608, 24, INK);
    lv_obj_set_height(status_label, LV_SIZE_CONTENT);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_WRAP);
    char mode[16];
    ui_json_text(&bridge, bridge.state, "$.mode", mode, sizeof(mode));
    if(!strcmp(mode, "coach")) {
        for(int i = 0; i < 2; ++i) {
            coaching_buttons[i] = button(info, "", 24+i*312, 248, 296, 48, false,
                                         i ? "game-coach-black" : "game-coach-white", A_COACH, i, NULL);
            lv_obj_set_style_text_font(coaching_buttons[i], font(20), 0);
        }
        hint_button = button(root(), "AI coaching", 32, 940, 208, 80, false, "ai-coaching", A_NAV, UI_COACHING, "coaching");
        lv_obj_set_style_text_font(hint_button, font(24), 0);
    } else if(!strcmp(mode, "pvc")) {
        guidance_buttons[2] = button(info, "Human Player Guidance: OFF", 24, 248, 608, 48, false,
                                     "game-guidance-human", A_GUIDANCE, 2, NULL);
        lv_obj_set_style_text_font(guidance_buttons[2], font(20), 0);
    } else {
        for(int i = 0; i < 2; ++i) {
            guidance_buttons[i] = button(info, i ? "Black Guidance: OFF" : "White Guidance: OFF",
                                         24+i*312, 248, 296, 48, false,
                                         i ? "game-guidance-black" : "game-guidance", A_GUIDANCE, i, NULL);
            lv_obj_set_style_text_font(guidance_buttons[i], font(20), 0);
        }
        hint_button = button(root(), "Hint", 32, 940, 208, 80, false, "hint", A_HINT, 0, NULL);
    }
    if(!strcmp(mode, "pvc")) {
        pause_button = button(root(), "Pause", 32, 940, 320, 80, true, "pause", A_PAUSE, 0, NULL);
        end_button = button(root(), "End", 368, 940, 320, 80, false, "end", A_END, 0, NULL);
    } else {
    pause_button = button(root(), "Pause", 256, 940, 208, 80, true, "pause", A_PAUSE, 0, NULL);
    end_button = button(root(), "End", 480, 940, 208, 80, false, "end", A_END, 0, NULL);
    }
    move_button = button(root(), "Confirm move", 32, 1040, 656, 80, false, "confirm-move", A_CONFIRM_MOVE, 0, "move-editor");
    char first[8];
    bool promotions = ui_json_text(&bridge, bridge.state, "$.promotions[0]", first, sizeof(first));
    if(promotions) {
        lv_obj_add_flag(move_button, LV_OBJ_FLAG_HIDDEN);
        const char *names[] = {"Queen", "Rook", "Bishop", "Knight"};
        const char pieces[] = {'q','r','b','n'};
        char wanted[8];
        ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
        if(wanted[0]) {
            button(root(), "Computer move / confirm placement", 32, 1040, 656, 80, false,
                   "computer-instructions", A_NAV, UI_INSTRUCTIONS, "instructions");
        } else {
            for(int i = 0; i < 4; ++i) button(root(), names[i], 32+i*168, 1040, 152, 80, false, "promote", A_PROMOTE, pieces[i], NULL);
        }
    }
    lv_obj_t *position = button(root(), "View position", 32, 1140, 320, 80, false, "view-position", A_REVIEW,
                                ui_json_int(&bridge, bridge.state, "$.game_id", 0), "review");
    disable(position, ui_json_int(&bridge, bridge.state, "$.game_id", 0) <= 0);
    disable(button(root(), "Board connection", 368, 1140, 320, 80, false, "game-connection", A_NAV, UI_BOARD_SETUP, "board-setup"),
            !state_flag("$.active"));
}
/* 将屏幕格子反算为原始棋盘坐标；旋转只改变显示，不修改传感器数据。 */
static int diagnostic_square(int row, int column, int quarter_turns) {
    /* 后台已将 MCU 上起编号换成标准棋局坐标；所有页面左下角为 a1。
     * 传感器 O 的实物屏幕位置不变，只改编号及棋子赋值。 */
    (void)quarter_turns;
    return (7-row)*8+column;
}
static void diagnostics(void) {
    /* 固定实物显示方向：横轴 a-h、纵轴从下到上 1-8。 */
    shell("Board / Sensor Test", "Live occupancy only / piece types are not detected.");
    port_dropdown = lv_dropdown_create(root());
    lv_obj_set_pos(port_dropdown, 32, 270);
    lv_obj_set_size(port_dropdown, 432, 72);
    lv_obj_set_style_text_font(port_dropdown, font(24), 0);
    lv_dropdown_set_options(port_dropdown, "No USB serial ports");
    lv_obj_add_event_cb(port_dropdown, dropdown_event, LV_EVENT_VALUE_CHANGED, NULL);
    port_options[0] = '\0';
    connection_button = button(root(), "Connect", 480, 270, 208, 72, true, "connect-board", A_CONNECT, 0, NULL);
    lv_obj_set_style_text_font(connection_button, font(24), 0);
    text(root(), "O occupied / blank empty / ? unknown", 32, 358, 432, 20, MUTED);
    char rotation[48];
    snprintf(rotation, sizeof(rotation), "View: %d CW " LV_SYMBOL_REFRESH, config.diagnostic_rotation*90);
    lv_obj_t *rotate = button(root(), rotation, 480, 350, 208, 48, false,
                             "rotate-board", A_ROTATE_DIAGNOSTICS, 0, NULL);
    lv_obj_set_style_text_font(rotate, font(20), 0);
    lv_obj_add_flag(rotate, LV_OBJ_FLAG_HIDDEN);
    for(int r = 0; r < 8; ++r) {
        char rank[2] = {(char)('8'-r), 0};
        text(root(), rank, 82, 420+r*62, 24, 20, MUTED);
        for(int c = 0; c < 8; ++c) {
            int square = diagnostic_square(r, c, config.diagnostic_rotation);
            sensor_tiles[square] = button(root(), "?", 112+c*62, 400+r*62, 62, 62, false,
                                         "sensor-square", A_SQUARE, square, NULL);
            lv_obj_set_style_radius(sensor_tiles[square], 0, 0);
        }
    }
    for(int c = 0; c < 8; ++c) {
        char file[2] = {(char)('a'+c), 0};
        text(root(), file, 136+c*62, 908, 24, 20, MUTED);
    }
    sensor_detail = text(root(), "", 32, 950, 656, 24, INK);
    lv_obj_set_height(sensor_detail, 64);
    sensor_timing = text(root(), "", 32, 1022, 656, 20, MUTED);
    lv_obj_set_height(sensor_timing, 92);
    lv_label_set_long_mode(sensor_timing, LV_LABEL_LONG_DOT);
    scan_button = button(root(), "Scan now", 32, 1132, 208, 80, true, "scan-board", A_SCAN, 0, NULL);
    fault_reset_button = button(root(), "Reset fault", 256, 1132, 208, 80, false, "reset-fault", A_RESET_FAULT, 0, NULL);
    lv_obj_t *current_game = button(root(), "Current game", 480, 1132, 208, 80, false, "sensor-game", A_NAV, UI_GAME, "game");
    lv_obj_set_style_text_font(scan_button, font(20), 0);
    lv_obj_set_style_text_font(fault_reset_button, font(20), 0);
    lv_obj_set_style_text_font(current_game, font(20), 0);
    status_label = text(root(), "", 32, 1220, 656, 20, RED);
    lv_obj_set_height(status_label, 48);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
}
#include "led_test_ui.inc"
#include "custom_position_ui.inc"
#include "user_preset_ui.inc"

static void coaching_page(void) {
    shell("AI coaching", "Optional online advice / each player decides independently.");
    for(int i = 0; i < 2; ++i) {
        coaching_buttons[i] = button(root(), "", 32+i*336, 278, 320, 80, false,
                                     i ? "game-coach-black" : "game-coach-white", A_COACH, i, NULL);
        lv_obj_set_style_text_font(coaching_buttons[i], font(24), 0);
    }
    lv_obj_t *panel = box(root(), 32, 400, 656, 630, PAPER, 24);
    lv_obj_add_flag(panel, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_scroll_dir(panel, LV_DIR_VER);
    coaching_text = text(panel, "", 24, 28, 608, 24, INK);
    coaching_retry = button(root(), "Request AI advice", 32, 1060, 656, 80, true,
                            "retry-ai-coach", A_COACH_RETRY, 0, NULL);
    text(root(), "Advice does not move pieces or change the game.\nYou can continue if the service is unavailable.", 32, 1166, 656, 20, MUTED);
}
static void instructions(void) {
    shell("Computer move", "Follow the steps on the physical board.");
    char move[8];
    ui_json_text(&bridge, bridge.state, "$.computer_move", move, sizeof(move));
    snprintf(config.instruction_move, sizeof(config.instruction_move), "%s", move);
    text(root(), move[0] ? move : "No computer move pending", 32, 274, 656, 40, INK);
    lv_obj_t *card = box(root(), 32, 352, 656, 600, PAPER, 24);
    char lines[1400] = "", step[256], path[80];
    for(int i = 0; i < 5; ++i) {
        snprintf(path, sizeof(path), "$.computer_action.steps[%d]", i);
        if(!ui_json_text(&bridge, bridge.state, path, step, sizeof(step))) break;
        size_t used = strlen(lines);
        snprintf(lines+used, sizeof(lines)-used, "%d. %s\n\n", i+1, step);
    }
    text(card, lines[0] ? lines : "Waiting for a validated computer move.", 24, 32, 608, 28, INK);
    status_label = text(root(), "", 32, 976, 656, 24, MUTED);
    lv_obj_set_height(status_label, 104);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    computer_confirm = button(root(), "I placed the specified replacement", 32, 1100, 656, 80, true,
                              "confirm-computer", A_CONFIRM_COMPUTER, 0, NULL);
    lv_obj_set_style_text_font(computer_confirm, font(24), 0);
    automatic_button = button(root(), "Execute automatically", 32, 1100, 656, 80, true,
                              "execute-computer", A_EXECUTE_COMPUTER, 0, NULL);
    lv_obj_set_style_text_font(automatic_button, font(24), 0);
    text(root(), "Hall sensors check occupancy; confirm the actual piece yourself.", 32, 1200, 656, 20, MUTED);
}
static void review(void) {
    /* 显示已保存的局面，Previous/Next 只改变查看的步数。 */
    shell("Review game", "Saved positions / the physical board is not moved.");
    char fen[128], names[120], white[40], black[40];
    bool loaded = ui_json_text(&bridge, bridge.review, "$.fen", fen, sizeof(fen)) &&
                  ui_json_int(&bridge, bridge.review, "$.game_id", 0) == config.review_id;
    ui_json_text(&bridge, bridge.review, "$.white", white, sizeof(white));
    ui_json_text(&bridge, bridge.review, "$.black", black, sizeof(black));
    snprintf(names, sizeof(names), "%s vs %s", white, black);
    text(root(), loaded ? names : "Loading saved game...", 32, 260, 656, 24, MUTED);
    draw_position(64, 330, 592, loaded ? fen : NULL);
    review_move = text(root(), "", 32, 968, 656, 28, INK);
    lv_obj_set_height(review_move, 40);
    lv_label_set_long_mode(review_move, LV_LABEL_LONG_DOT);
    review_count = text(root(), "", 32, 1022, 656, 24, MUTED);
    review_previous = button(root(), LV_SYMBOL_LEFT " Previous", 32, 1100, 320, 96, false, "previous-move", A_REVIEW_STEP, -1, NULL);
    review_next = button(root(), "Next " LV_SYMBOL_RIGHT, 368, 1100, 320, 96, true, "next-move", A_REVIEW_STEP, 1, NULL);
    if(loaded) {
        config.review_ply = ui_json_int(&bridge, bridge.review, "$.ply", 0);
        config.review_total = ui_json_int(&bridge, bridge.review, "$.total", 0);
        char value[96], move[8];
        ui_json_text(&bridge, bridge.review, "$.move", move, sizeof(move));
        lv_label_set_text(review_move, move[0] ? move : "Starting position");
        snprintf(value, sizeof(value), "Position %" PRId64 " of %" PRId64, config.review_ply+1, config.review_total+1);
        lv_label_set_text(review_count, value);
    }
    disable(review_previous, !loaded || config.review_ply <= 0 || config.review_pending);
    disable(review_next, !loaded || config.review_ply >= config.review_total || config.review_pending);
}
static void move_editor(void) {
    /* 传感器走法不明确时输入 UCI；后台仍会检查合法性与实际占用。 */
    shell("Confirm move", "Use this for an ambiguous or special physical move.");
    text(root(), "UCI MOVE / FOR EXAMPLE e2e4", 32, 272, 656, 20, MUTED);
    name_input = lv_textarea_create(root());
    lv_obj_set_pos(name_input, 32, 316);
    lv_obj_set_style_text_font(name_input, font(28), 0);
    lv_obj_set_width(name_input, 656);
    lv_textarea_set_one_line(name_input, true);
    lv_obj_set_height(name_input, 104);
    lv_textarea_set_max_length(name_input, 5);
    lv_textarea_set_placeholder_text(name_input, "e2e4");
    lv_obj_add_event_cb(name_input, editor_event, LV_EVENT_READY, NULL);
    form_error = text(root(), "", 32, 448, 656, 20, RED);
    text(root(), "Finish moving the real pieces first. The service\nchecks legality and the matching occupied squares.", 32, 490, 656, 24, MUTED);
    lv_obj_t *keyboard = lv_keyboard_create(root());
    lv_obj_set_align(keyboard, LV_ALIGN_TOP_LEFT);
    lv_obj_set_pos(keyboard, 16, 684);
    lv_obj_set_size(keyboard, 688, 420);
    lv_obj_set_style_text_font(keyboard, font(24), 0);
    lv_keyboard_set_textarea(keyboard, name_input);
    lv_obj_add_event_cb(keyboard, editor_event, LV_EVENT_CANCEL, NULL);
    button(root(), "Confirm", 32, 1140, 320, 88, true, "save-move", A_SAVE, 0, "game");
    button(root(), "Cancel", 368, 1140, 320, 88, false, "cancel-move", A_NAV, UI_GAME, "game");
}
static void delete_dialog(void) {
    lv_obj_t *overlay = box(root(), 0, 0, 720, 1280, 0x30342D, 0);
    lv_obj_set_style_bg_opa(overlay, 190, 0);
    lv_obj_t *dialog = box(overlay, 32, 390, 656, 450, PAPER, 30);
    text(dialog, "Delete this player?", 32, 32, 592, 32, INK);
    clipped_text(dialog, selected.name, 32, 112, 592, 28, INK);
    text(dialog, "This removes the saved player from this Pi.", 32, 180, 592, 24, MUTED);
    button(dialog, "Delete", 32, 326, 280, 88, true, "confirm-delete", A_CONFIRM_DELETE, deleting_id, NULL);
    button(dialog, "Cancel", 328, 326, 296, 88, false, "cancel-delete", A_CANCEL, 0, "profiles");
}
static void save_player(void) {
    /* 两个表单共用保存入口：走法发给后台，玩家写入 SQLite。 */
    if(current == UI_MOVE_EDITOR && name_input) {
        const char *move = lv_textarea_get_text(name_input);
        size_t n = strlen(move);
        if((n == 4 || n == 5) && move[0] >= 'a' && move[0] <= 'h' && move[1] >= '1' && move[1] <= '8' &&
           move[2] >= 'a' && move[2] <= 'h' && move[3] >= '1' && move[3] <= '8' && (n == 4 || strchr("qrbn", move[4]))) {
            if(command("{\"cmd\":\"commit\",\"move\":\"%s\"}", move)) scb_ui_show(UI_GAME);
            else if(form_error) lv_label_set_text(form_error, local_notice);
        } else if(form_error) lv_label_set_text(form_error, "Use e2e4 or e7e8q (lowercase).");
        return;
    }
    if(!name_input || current != UI_PLAYER_EDITOR) return;
    const char *name = lv_textarea_get_text(name_input);
    bool ok = editing_id ? player_store_rename(&store, editing_id, name) : player_store_create(&store, name);
    if(ok) {
        page_offset = 0;
        scb_ui_show(UI_PROFILES);
    } else lv_label_set_text(form_error, store.error);
}
static void editor_event(lv_event_t *event) {
    if(lv_event_get_code(event) == LV_EVENT_CANCEL) scb_ui_show(current == UI_MOVE_EDITOR ? UI_GAME : UI_PROFILES);
    else save_player();
}
static void operation_error(const char *message) {
    char saved[sizeof(store.error)];
    snprintf(saved, sizeof(saved), "%s", message);
    scb_ui_show(UI_PROFILES);
    lv_obj_t *overlay = box(root(), 0, 0, 720, 1280, 0x30342D, 0);
    lv_obj_set_style_bg_opa(overlay, 190, 0);
    lv_obj_t *dialog = box(overlay, 32, 390, 656, 450, PAPER, 30);
    text(dialog, "Player could not be updated", 32, 32, 592, 28, INK);
    lv_obj_t *detail = text(dialog, saved, 32, 112, 592, 24, RED);
    lv_obj_set_height(detail, 180);
    lv_label_set_long_mode(detail, LV_LABEL_LONG_DOT);
    button(dialog, "Close", 32, 326, 592, 88, true, "close-error", A_CANCEL, 0, "profiles");
}
static bool service_online(void) {
    return bridge.connected && bridge.state[0] && (uint32_t)(lv_tick_get() - bridge.last_state) < 2000;
}
static bool state_flag(const char *path) { return service_online() && ui_json_int(&bridge, bridge.state, path, 0) != 0; }
static void label_value(lv_obj_t *label, const char *value) {
    if(label && strcmp(lv_label_get_text(label), value)) lv_label_set_text(label, value);
}
static void button_value(lv_obj_t *button_object, const char *value) {
    if(button_object) label_value(lv_obj_get_child(button_object, 0), value);
}
static bool command(const char *format, ...) {
    /* 把用户操作排入本机通信队列；发送成功不等于后台执行成功。 */
    char request[1024];
    va_list arguments;
    va_start(arguments, format);
    int n = vsnprintf(request, sizeof(request), format, arguments);
    va_end(arguments);
    local_notice[0] = '\0';
    if(n < 0 || (size_t)n >= sizeof(request) || !ui_bridge_send(&bridge, "%s", request)) {
        snprintf(local_notice, sizeof(local_notice), "%s", bridge.error[0] ? bridge.error : "Game service unavailable.");
        label_value(status_label, local_notice);
        return false;
    }
    return true;
}
static void request_history(void) { command("{\"cmd\":\"history\",\"offset\":%d}", config.history_offset); }
static void end_dialog(void) {
    end_dialog_open = true;
    lv_obj_t *overlay = box(root(), 0, 0, 720, 1280, 0x30342D, 0);
    lv_obj_set_style_bg_opa(overlay, 190, 0);
    lv_obj_t *dialog = box(overlay, 32, 280, 656, 740, PAPER, 30);
    text(dialog, "End game / record result", 32, 32, 592, 28, INK);
    const char *names[] = {"End without a result", "White wins", "Black wins", "Draw"};
    for(int i = 0; i < 4; ++i)
        button(dialog, names[i], 32, 120+i*112, 592, 88, i != 0, "confirm-end", A_CONFIRM_END, i, NULL);
    button(dialog, "Cancel", 32, 600, 592, 88, false, "cancel-end", A_CANCEL, 0, NULL);
}
static void refresh_live(void) {
    /* 根据后台状态更新文字和按钮，避免每次更新都重建整个页面。 */
    bool online = service_online(), active = state_flag("$.active"), paused = state_flag("$.paused");
    bool known = state_flag("$.board_known"), board_connected = state_flag("$.board_connected");
    char message[8192], error[512], value[256], mode[16];
    ui_json_text(&bridge, bridge.state, "$.mode", mode, sizeof(mode));
    message[0] = error[0] = '\0';
    if(local_notice[0]) snprintf(message, sizeof(message), "%s", local_notice);
    else if(!online) snprintf(message, sizeof(message), "Game service unavailable. Launch with pi5/start.sh ui.");
    else if(ui_json_text(&bridge, bridge.state, "$.error", error, sizeof(error)) && error[0]) snprintf(message, sizeof(message), "%s", error);
    else ui_json_text(&bridge, bridge.state, "$.message", message, sizeof(message));
    if(current == UI_HOME) {
        if(!local_notice[0] && online && !error[0]) snprintf(message, sizeof(message), "%s / %s", board_connected ? "Board connected" : "Board not connected", active ? paused ? "Game paused" : "Game in progress" : "No active game");
        if(continue_button) disable(continue_button, !online || ui_json_int(&bridge, bridge.state, "$.game_id", 0) <= 0);
    }
    if(current == UI_SETUP) for(unsigned i=0;i<hit_count;++i)
        if(hits[i].action==A_POSITION_KIND) disable(hits[i].obj, active || paused || state_flag("$.led_diagnostics.owned"));
    if(current == UI_REQUIRED_PIECES) {
        char mask[20]; ui_json_text(&bridge,bridge.state,"$.board",mask,sizeof(mask));
        if(position.displayed_known!=known || position.displayed_mask!=strtoull(mask,NULL,16)) required_pieces();
    }
    if(current == UI_CUSTOM_EDITOR) {
        disable(scan_button,!online || !board_connected || state_flag("$.usb_busy"));
        char sensor_status[96];
        custom_sensor_refresh(sensor_status, sizeof(sensor_status));
        snprintf(message, sizeof(message), "%s\n%s", sensor_status,
                 position.message[0] ? position.message : "Sensors check presence, not piece type/color.");
    }
    if(current == UI_POSITION_PRESETS) {
        char storage_error[512];ui_json_text(&bridge,bridge.presets,"$.storage_error",storage_error,sizeof(storage_error));
        snprintf(message,sizeof(message),"%s",storage_error[0] ? storage_error:position.message);
    }
    if(current == UI_BOARD_SETUP) {
        /* 新鲜占用匹配且人工确认后才启用 Start，后台还会再次检查。 */
        bool ready = state_flag("$.ready") && known;
        if(!ready) config.verified = false;
        if(check_button) disable(check_button, !online || !board_connected || state_flag("$.usb_busy"));
        if(start_button) disable(start_button, !ready || !config.verified || active);
        if(verified_button) {
            disable(verified_button, !ready);
            button_value(verified_button, config.verified ? "Verified: piece types and colors" : "I verified piece types and colors");
            lv_obj_set_style_bg_color(verified_button, lv_color_hex(config.verified ? 0xE6EEE7 : SOFT), 0);
        }
    }
    if(current == UI_GAME) {
        char fen[128], move[8], hint[1400], promotion[8], wanted[8], engine_error[512];
        ui_json_text(&bridge, bridge.state, "$.fen", fen, sizeof(fen));
        ui_json_text(&bridge, bridge.state, "$.last_move", move, sizeof(move));
        ui_json_text(&bridge, bridge.state, "$.hint", hint, sizeof(hint));
        ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
        ui_json_text(&bridge, bridge.state, "$.engine_error", engine_error, sizeof(engine_error));
        if(!online) label_value(title_label, "Service disconnected");
        else if(!active) label_value(title_label, ui_json_int(&bridge, bridge.state, "$.game_id", 0) > 0 ? "Game ended" : "No active game");
        else label_value(title_label, paused ? "Game paused" : strstr(fen, " w ") ? "White to move" : "Black to move");
        for(int i = 0; i < 2; ++i) {
            int64_t ms = ui_json_int(&bridge, bridge.state, i ? "$.black_ms" : "$.white_ms", -1);
            if(ms < 0 || !online) snprintf(value, sizeof(value), "--:--");
            else snprintf(value, sizeof(value), "%02" PRId64 ":%02" PRId64, (ms+999)/60000, ((ms+999)/1000)%60);
            label_value(clock_labels[i], value);
        }
        label_value(last_move_label, move[0] ? move : "No moves yet");
        if(active && !paused && !state_flag("$.motion_active") && !state_flag("$.restore") && !state_flag("$.ambiguous") && !error[0] && !local_notice[0]) {
            if(engine_error[0]) snprintf(message, sizeof(message), "%s unavailable: %s", !strcmp(mode, "coach") ? "AI coaching" : "Stockfish", engine_error);
            else if(wanted[0] && !state_flag("$.restore"))
                snprintf(message, sizeof(message), "Stockfish plays %s.\nOpen Computer move for physical steps.", wanted);
            else if((config.show_hint || !strcmp(mode, "coach")) && hint[0] && !state_flag("$.restore")) snprintf(message, sizeof(message), "%s", hint);
        }
        char game_status[160], source[8], destination[8], path[80];
        ui_json_text(&bridge, bridge.state, "$.game_status", game_status, sizeof(game_status));
        if(game_status[0] && !paused && !state_flag("$.restore") && !error[0]) {
            size_t used = strlen(message);
            snprintf(message+used, sizeof(message)-used, "\n%s", game_status);
        }
        if(state_flag("$.guidance") && !state_flag("$.restore") && !paused && !error[0] &&
           ui_json_text(&bridge, bridge.state, "$.legal_source", source, sizeof(source)) && source[0]) {
            snprintf(message, sizeof(message), "Lifted %s / legal destinations:", source);
            bool any = false;
            for(int i = 0; i < 27; ++i) {
                snprintf(path, sizeof(path), "$.legal_destinations[%d]", i);
                if(!ui_json_text(&bridge, bridge.state, path, destination, sizeof(destination))) break;
                size_t used = strlen(message);
                snprintf(message+used, sizeof(message)-used, "%s%s", any ? ", " : " ", destination);
                any = true;
            }
            if(!any) strncat(message, " none", sizeof(message)-strlen(message)-1);
        }
        char correction[6400];
        if(online && active && ui_json_text(&bridge, bridge.state, "$.board_correction.text", correction, sizeof(correction)) && correction[0]) {
            /* 保留原错误原因，把具体缺少/多出的格子放在其后；不改变恢复门槛。 */
            size_t used = strlen(message);
            snprintf(message+used, sizeof(message)-used, "\n%s", correction);
        }
        bool has_promotion = ui_json_text(&bridge, bridge.state, "$.promotions[0]", promotion, sizeof(promotion));
        bool promotion_controls = false;
        for(unsigned i = 0; i < hit_count; ++i) if(hits[i].action == A_PROMOTE || !strcmp(hits[i].id, "computer-instructions")) promotion_controls = true;
        if(!end_dialog_open && has_promotion != promotion_controls) {
            scb_ui_show(UI_GAME);
            return;
        }
        if(hint_button) disable(hint_button, !active || (strcmp(mode, "coach") && (paused || !state_flag("$.synced") || state_flag("$.thinking"))));
        bool clock_expired = ui_json_int(&bridge, bridge.state, "$.white_ms", -1) == 0 ||
                             ui_json_int(&bridge, bridge.state, "$.black_ms", -1) == 0;
        disable(pause_button, !active || (paused && (!state_flag("$.synced") || clock_expired)));
        disable(end_button, !active);
        disable(move_button, !active || paused || !known || state_flag("$.motion_busy"));
        button_value(pause_button, paused ? "Resume" : "Pause");
        for(int i = 0; i < 3; ++i) if(guidance_buttons[i]) {
            const char *path = i == 2 ? "$.guidance_human" : i ? "$.guidance_black" : "$.guidance_white";
            snprintf(value, sizeof(value), "%s Guidance: %s", i == 2 ? "Human Player" : i ? "Black" : "White",
                     state_flag(path) ? "ON" : "OFF");
            button_value(guidance_buttons[i], value);
            disable(guidance_buttons[i], !active);
        }
        button_value(move_button, wanted[0] ? "Computer move / instructions" : "Confirm move");
    }
    if(current == UI_GAME || current == UI_COACHING) {
        for(int i = 0; i < 2; ++i) if(coaching_buttons[i]) {
            snprintf(value, sizeof(value), "%s AI: %s", i ? "Black" : "White", state_flag(i ? "$.coach_black" : "$.coach_white") ? "ON" : "OFF");
            button_value(coaching_buttons[i], value);
            disable(coaching_buttons[i], !active || !online || strcmp(mode, "coach"));
        }
    }
    if(current == UI_COACHING) {
        char hint[1400], problem[512];
        ui_json_text(&bridge, bridge.state, "$.hint", hint, sizeof(hint));
        ui_json_text(&bridge, bridge.state, "$.engine_error", problem, sizeof(problem));
        const char *advice = !online ? "Game service unavailable." : !active ? "No active coaching game." :
            strcmp(mode, "coach") ? "AI coaching is available in With coaching mode." :
            !state_flag("$.coaching_enabled") ? "The current player has AI coaching OFF." :
            problem[0] ? problem : state_flag("$.thinking") ? "AI coach is thinking. You can keep playing." : hint[0] ? hint :
            "No AI advice yet. Request advice when the board is synchronized.";
        label_value(coaching_text, advice);
        disable(coaching_retry, !online || !active || paused || !state_flag("$.coaching_enabled") || !state_flag("$.synced") || state_flag("$.thinking"));
        button_value(coaching_retry, problem[0] ? "Retry AI advice" : "Request AI advice");
    }
    if(current == UI_BOARD_SETUP || current == UI_DIAGNOSTICS) {
        char options[sizeof(port_options)] = "", path[80], port[128];
        int count = 0;
        for(int i = 0; i < 8; ++i) {
            snprintf(path, sizeof(path), "$.ports[%d].port", i);
            if(!ui_json_text(&bridge, bridge.state, path, port, sizeof(port))) break;
            size_t used = strlen(options);
            snprintf(options+used, sizeof(options)-used, "%s%s", i ? "\n" : "", port);
            ++count;
        }
        if(!count) snprintf(options, sizeof(options), "No USB serial ports");
        if(strcmp(options, port_options)) {
            snprintf(port_options, sizeof(port_options), "%s", options);
            lv_dropdown_set_options(port_dropdown, options);
            if(config.port_index >= count) config.port_index = 0;
            lv_dropdown_set_selected(port_dropdown, (uint32_t)config.port_index);
        }
        disable(port_dropdown, !online || board_connected || state_flag("$.usb_busy") || !count);
        disable(connection_button, !online || state_flag("$.usb_busy") || (!count && !board_connected));
        button_value(connection_button, board_connected ? "Disconnect" : current == UI_DIAGNOSTICS ? "Connect" : "Connect board");
        if(online && !error[0] && !local_notice[0] && !board_connected)
            snprintf(message, sizeof(message), "Choose a USB port above, then connect the board.");
    }
    if(current == UI_BOARD_SETUP) {
        char sensor_status[96], previous[256];
        occupancy_borders(setup_tiles,setup_expected,sensor_status,sizeof(sensor_status));
        snprintf(previous,sizeof(previous),"%.255s",message);
        snprintf(message,sizeof(message),"%s\n%s",sensor_status,previous);
    }
    if(current == UI_DIAGNOSTICS) {
        char mask_text[32], expected_text[32];
        uint64_t mask = 0, expected = 0;
        if(known && ui_json_text(&bridge, bridge.state, "$.board", mask_text, sizeof(mask_text))) mask = strtoull(mask_text, NULL, 16);
        bool compare = known && ui_json_text(&bridge, bridge.state, "$.expected_board", expected_text, sizeof(expected_text));
        if(compare) expected = strtoull(expected_text, NULL, 16);
        for(int i = 0; i < 64; ++i) {
            bool occupied = known && ((mask >> i) & 1);
            button_value(sensor_tiles[i], !known ? "?" : occupied ? "O" : "");
            uint32_t color = !known ? 0xE6E5DF : occupied ? 0xCEDECE : ((i/8+i%8)&1) ? 0xA49B85 : 0xE9E3D5;
            lv_obj_set_style_bg_color(sensor_tiles[i], lv_color_hex(color), 0);
            lv_obj_set_style_border_width(sensor_tiles[i], compare && (((mask ^ expected) >> i) & 1) ? 3 : 0, 0);
            lv_obj_set_style_border_color(sensor_tiles[i], lv_color_hex(RED), 0);
        }
        int q = config.selected_square;
        int pcb_row = 0, pcb_col = 0;
        for(int r = 0; r < 8; ++r)
            for(int c = 0; c < 8; ++c)
                if(diagnostic_square(r, c, config.diagnostic_rotation) == q) {
                    pcb_row = r; pcb_col = c;
                }
        snprintf(value, sizeof(value), "Board %c%d / MCU raw %c%d: %s / %s", 'a'+pcb_col, 8-pcb_row, 'a'+q%8, 8-q/8, !known ? "Unavailable" : ((mask>>q)&1) ? "Occupied" : "Empty",
                 !known ? "No fresh sensor data" : compare ? mask == expected ? "Board matches" : "Red border = mismatch" : "No game position to compare");
        label_value(sensor_detail, value);
        int64_t period = ui_json_int(&bridge, bridge.state, "$.scan_timing.frame_us", -1);
        int64_t debounce = ui_json_int(&bridge, bridge.state, "$.scan_timing.debounce_us", -1);
        int64_t round_trip = ui_json_int(&bridge, bridge.state, "$.scan_round_trip_ms", -1);
        if(online && board_connected && period > 0)
            snprintf(value, sizeof(value), "MCU scan period: %.2f ms / %.1f Hz\nDebounce: %.2f ms / USB round trip: %" PRId64 " ms", period/1000.0, 1000000.0/period, debounce/1000.0, round_trip);
        else snprintf(value, sizeof(value), "Scan timing unavailable. Connect and press Scan now.");
        label_value(sensor_timing, value);
        disable(scan_button, !online || !board_connected || state_flag("$.usb_busy"));
        char fault[256];
        ui_json_text(&bridge, bridge.state, "$.fault", fault, sizeof(fault));
        disable(fault_reset_button, !online || !board_connected || !fault[0] || state_flag("$.usb_busy") || state_flag("$.motion_busy"));
        char diagnostic_error[160];
        if(ui_json_text(&bridge, bridge.state, "$.diagnostic_error", diagnostic_error, sizeof(diagnostic_error)) && diagnostic_error[0])
            snprintf(message, sizeof(message), "%s", diagnostic_error);
        else if(online && !error[0]) snprintf(message, sizeof(message), "%s", !known ? "Occupancy unavailable / no fresh scan" : mask ? "Live sensor data / tap a square" : "Empty board / valid sensor data");
    }
    if(current == UI_INSTRUCTIONS) {
        char wanted[8], replacement[32];
        ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
        if(online && strcmp(wanted, config.instruction_move)) {
            scb_ui_show(UI_GAME);
            return;
        }
        bool replacement_needed = ui_json_text(&bridge, bridge.state, "$.computer_action.replacement", replacement, sizeof(replacement));
        if(replacement_needed) {
            lv_obj_remove_flag(computer_confirm, LV_OBJ_FLAG_HIDDEN);
            snprintf(value, sizeof(value), "I placed the %s", replacement);
            button_value(computer_confirm, value);
        } else lv_obj_add_flag(computer_confirm, LV_OBJ_FLAG_HIDDEN);
        disable(computer_confirm, !active || paused || !known || !replacement_needed || state_flag("$.restore") || !state_flag("$.computer_action.placement_matches"));
        bool automatic = state_flag("$.automatic_motion_enabled") && state_flag("$.computer_action.automatic_eligible");
        if(automatic) lv_obj_remove_flag(automatic_button, LV_OBJ_FLAG_HIDDEN);
        else lv_obj_add_flag(automatic_button, LV_OBJ_FLAG_HIDDEN);
        disable(automatic_button, !online || !active || paused || !state_flag("$.synced") || state_flag("$.motion_busy") || state_flag("$.usb_busy"));
        if(!wanted[0] && online && !error[0]) snprintf(message, sizeof(message), "No computer move pending. Return to the game.");
    }
    if(current == UI_BOARD_TEST || current == UI_LED_TEST || is_led_page(current)) refresh_led_page();
    if(current == UI_REVIEW && error[0]) label_value(review_move, error);
    char board_fault[256];
    if((current == UI_BOARD_SETUP || current == UI_GAME || current == UI_DIAGNOSTICS || current == UI_INSTRUCTIONS) && ui_json_text(&bridge, bridge.state, "$.fault", board_fault, sizeof(board_fault)) && board_fault[0])
        snprintf(message, sizeof(message), "Fault: %.150s. Resolve it; Board Test > Reset fault, then Resume.", board_fault);
    label_value(status_label, message);
}
static void click(lv_event_t *event) {
    /* 按绑定的 Action 分发点击；改设置、切页面或向后台发请求。 */
    Hit hit = *(Hit *)lv_event_get_user_data(event);
    if(lv_obj_has_state(hit.obj, LV_STATE_DISABLED)) return;
    switch(hit.action) {
        case A_NONE: break;
        /* 交给主循环正常退出，继续执行窗口、数据库及后台清理。 */
        case A_QUIT: quit_requested = true; break;
        case A_NAV:
            if(hit.value == UI_PROFILES && current == UI_HOME) config.pick_side = -1;
            scb_ui_show((UiScreen)hit.value);
            if(hit.value == UI_HISTORY) request_history();
            break;
        case A_SELECT:
            if(!player_store_select(&store, hit.value)) operation_error(store.error);
            else scb_ui_show(UI_PROFILES);
            break;
        case A_NEW: editing_id = 0; scb_ui_show(UI_PLAYER_EDITOR); break;
        case A_EDIT: editing_id = selected.id; scb_ui_show(UI_PLAYER_EDITOR); break;
        case A_SAVE: save_player(); break;
        case A_CANCEL: scb_ui_show(current == UI_PLAYER_EDITOR ? UI_PROFILES : current); break;
        case A_DELETE: deleting_id = hit.value; delete_dialog(); break;
        case A_CONFIRM_DELETE:
            if(!player_store_delete(&store, hit.value)) operation_error(store.error);
            else scb_ui_show(UI_PROFILES);
            break;
        case A_PAGE:
            page_offset += (int)hit.value * SCB_PLAYER_PAGE_SIZE;
            if(page_offset < 0) page_offset = 0;
            scb_ui_show(UI_PROFILES);
            break;
        case A_RETRY:
            player_store_close(&store);
            player_store_open(&store, database_path);
            scb_ui_show(UI_PROFILES);
            break;
        case A_MODE: config.mode = (int)hit.value; scb_ui_show(UI_SETUP); break;
        case A_SIDE: {
            ScbPlayer human = config.human ? config.black : config.white;
            config.human = (int)hit.value;
            if(config.human) config.black = human;
            else config.white = human;
            scb_ui_show(UI_SETUP); break;
        }
        case A_CLOCK: config.minutes = (int)hit.value; scb_ui_show(UI_SETUP); break;
        case A_PICK: config.pick_side = (int)hit.value; scb_ui_show(UI_PROFILES); break;
        case A_USE_PLAYER:
            if(config.pick_side == 1 || (config.pick_side < 0 && config.mode == 1 && config.human)) config.black = selected;
            else config.white = selected;
            config.pick_side = -1;
            scb_ui_show(UI_SETUP); break;
        case A_PRESET_SAVE: case A_PRESET_SECTION: case A_PRESET_RENAME: case A_PRESET_DELETE:
        case A_PRESET_SUBMIT: case A_PRESET_CANCEL:
            preset_action(hit); break;
        case A_POSITION_KIND: case A_CUSTOM_PIECE: case A_CUSTOM_SQUARE: case A_CUSTOM_CLEAR:
        case A_CUSTOM_STANDARD: case A_CUSTOM_TURN: case A_CUSTOM_VALIDATE: case A_PRESET_LOAD:
        case A_FEN_APPLY: case A_ADVANCED_APPLY: case A_CUSTOM_CASTLE: case A_CUSTOM_PAGE:
            position_action(hit); break;
        case A_PREPARE: {
            if(position.custom && !position.valid) {
                snprintf(local_notice, sizeof(local_notice), "Validate the custom position before board setup.");
                label_value(status_label, local_notice);
                break;
            }
            if(config.mode == 2 && (config.coach[0] < 0 || config.coach[1] < 0)) {
                snprintf(local_notice, sizeof(local_notice), "White and Black must each choose AI coaching ON or OFF.");
                label_value(status_label, local_notice);
                break;
            }
            if((config.mode != 1 && (!config.white.id || !config.black.id || config.white.id == config.black.id)) ||
               (config.mode == 1 && !(config.human ? config.black.id : config.white.id))) {
                snprintf(local_notice, sizeof(local_notice), "%s", config.mode == 1 ? "Choose a saved human player." : "Choose two different saved players.");
                label_value(status_label, local_notice);
                break;
            }
            config.verified = false;
            config.show_hint = config.mode == 2;
            char quoted_fen[450];
            if(!ui_json_quote(&bridge, position.fen, quoted_fen, sizeof(quoted_fen))) break;
            if(command("{\"cmd\":\"prepare\",\"mode\":\"%s\",\"white_id\":%" PRId64 ",\"black_id\":%" PRId64 ",\"human\":\"%s\",\"minutes\":%d,\"guidance_white\":%s,\"guidance_black\":%s,\"guidance_human\":%s,\"coach_white\":%s,\"coach_black\":%s,\"starting_position\":\"%s\",\"fen\":%s}",
                mode_codes[config.mode], config.white.id, config.black.id, config.human ? "b" : "w", config.minutes, config.guidance[0] ? "true" : "false", config.guidance[1] ? "true" : "false", config.human_guidance ? "true" : "false",
                config.coach[0] == 1 ? "true" : "false", config.coach[1] == 1 ? "true" : "false", position.custom ? "custom" : "traditional", quoted_fen)) scb_ui_show(UI_BOARD_SETUP);
            break;
        }
        case A_CHECK: config.verified = false; command("{\"cmd\":\"check\"}"); break;
        case A_VERIFIED: config.verified = !config.verified; refresh_live(); break;
        case A_START: position.starting = command("{\"cmd\":\"start\",\"verified\":%s}", config.verified ? "true" : "false"); break;
        case A_PAUSE: command(state_flag("$.paused") ? "{\"cmd\":\"resume\"}" : "{\"cmd\":\"pause\"}"); break;
        case A_END: end_dialog(); break;
        case A_CONFIRM_END: {
            const char *results[] = {"*", "1-0", "0-1", "1/2-1/2"};
            if(command("{\"cmd\":\"end\",\"result\":\"%s\"}", results[hit.value])) {
                config.ending = true;
                scb_ui_show(UI_GAME);
            }
            break;
        }
        case A_COACH:
            if(current == UI_SETUP) {
                config.coach[hit.value / 2] = (int)(hit.value % 2);
                scb_ui_show(UI_SETUP);
            } else command("{\"cmd\":\"coaching\",\"side\":\"%s\",\"enabled\":%s}", hit.value ? "b" : "w",
                           state_flag(hit.value ? "$.coach_black" : "$.coach_white") ? "false" : "true");
            break;
        case A_COACH_RETRY: command("{\"cmd\":\"hint\"}"); break;
        case A_HINT: config.show_hint = true; command("{\"cmd\":\"hint\"}"); break;
        case A_GUIDANCE:
            if(current == UI_SETUP) {
                if(hit.value == 2) config.human_guidance = !config.human_guidance;
                else config.guidance[hit.value] = !config.guidance[hit.value];
                scb_ui_show(UI_SETUP);
            } else {
                char human[4];
                ui_json_text(&bridge, bridge.state, "$.human", human, sizeof(human));
                const char *side = hit.value == 2 ? human : hit.value ? "b" : "w";
                const char *path = hit.value == 2 ? "$.guidance_human" : hit.value ? "$.guidance_black" : "$.guidance_white";
                command("{\"cmd\":\"guidance\",\"side\":\"%s\",\"enabled\":%s}", side, state_flag(path) ? "false" : "true");
            }
            break;
        case A_SCAN: command("{\"cmd\":\"scan\"}"); break;
        case A_RESET_FAULT: command("{\"cmd\":\"reset_fault\"}"); break;
        case A_EXECUTE_COMPUTER: {
            char move[8];
            if(ui_json_text(&bridge, bridge.state, "$.computer_move", move, sizeof(move)))
                command("{\"cmd\":\"execute_computer\",\"move\":\"%s\"}", move);
            break;
        }
        case A_SQUARE: config.selected_square = (int)hit.value; refresh_live(); break;
        case A_ROTATE_DIAGNOSTICS:
            /* Fixed PCB view: rotation is disabled. */
            scb_ui_show(UI_DIAGNOSTICS);
            break;
        case A_LED_OPEN: {
            const char *modes[] = {"auto", "manual", "current"};
            if(command("{\"cmd\":\"led_diag_enter\",\"mode\":\"%s\"}", modes[hit.value]))
                scb_ui_show((UiScreen)(UI_LED_AUTO + hit.value));
            break;
        }
        case A_LED_START: command("{\"cmd\":\"led_diag_start\"}"); break;
        case A_LED_PAUSE: command("{\"cmd\":\"led_diag_pause\"}"); break;
        case A_LED_RESUME: command("{\"cmd\":\"led_diag_resume\"}"); break;
        case A_LED_STOP: command("{\"cmd\":\"led_diag_stop\"}"); break;
        case A_LED_RESTART: command("{\"cmd\":\"led_diag_restart\"}"); break;
        case A_LED_CLEAR: command("{\"cmd\":\"led_diag_clear\"}"); break;
        case A_LED_COLOR: led_color_choice = (int)hit.value; refresh_led_page(); break;
        case A_LED_SQUARE: {
            char square[3] = {(char)('a'+hit.value%8), (char)('1'+hit.value/8), 0};
            const char *colors[] = {"red", "green", "blue", "white", "off"};
            command("{\"cmd\":\"led_diag_manual\",\"square\":\"%s\",\"color\":\"%s\"}", square, colors[led_color_choice]);
            break;
        }
        case A_LED_PATTERN: {
            const char *patterns[] = {"maximum", "red", "green", "blue", "white", "transition"};
            command("{\"cmd\":\"led_diag_pattern\",\"pattern\":\"%s\"}", patterns[hit.value]);
            break;
        }
        case A_CONFIRM_COMPUTER: {
            char move[8];
            if(ui_json_text(&bridge, bridge.state, "$.computer_move", move, sizeof(move)))
                command("{\"cmd\":\"confirm_computer\",\"move\":\"%s\"}", move);
            break;
        }
        case A_CONFIRM_MOVE:
            { char wanted[8];
              ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
              scb_ui_show(wanted[0] ? UI_INSTRUCTIONS : UI_MOVE_EDITOR); }
            break;
        case A_PROMOTE: {
            char move[8];
            if(ui_json_text(&bridge, bridge.state, "$.promotions[0]", move, sizeof(move))) {
                move[4] = (char)hit.value; move[5] = '\0';
                command("{\"cmd\":\"commit\",\"move\":\"%s\"}", move);
            }
            break;
        }
        case A_CONNECT:
            if(state_flag("$.board_connected")) command("{\"cmd\":\"disconnect\"}");
            else {
                char path[80], port[128], quoted[800];
                snprintf(path, sizeof(path), "$.ports[%d].port", config.port_index);
                if(ui_json_text(&bridge, bridge.state, path, port, sizeof(port)) && ui_json_quote(&bridge, port, quoted, sizeof(quoted)))
                    command("{\"cmd\":\"connect\",\"port\":%s}", quoted);
            }
            break;
        case A_HISTORY_PAGE:
            config.history_offset += (int)hit.value;
            if(config.history_offset < 0) config.history_offset = 0;
            request_history(); break;
        case A_REVIEW:
            config.review_return = current == UI_GAME ? UI_GAME : UI_HISTORY;
            config.review_id = hit.value;
            config.review_ply = current == UI_GAME ? 1000000 : 0;
            config.review_pending = true;
            bridge.review[0] = '\0';
            command("{\"cmd\":\"review\",\"game_id\":%" PRId64 ",\"ply\":%" PRId64 "}", config.review_id, config.review_ply);
            scb_ui_show(UI_REVIEW); break;
        case A_REVIEW_STEP:
            config.review_pending = true;
            command("{\"cmd\":\"review\",\"game_id\":%" PRId64 ",\"ply\":%" PRId64 "}", config.review_id, config.review_ply+hit.value);
            disable(review_previous, true); disable(review_next, true); break;
    }
}
void scb_ui_show(UiScreen screen) {
    /* 页面编号相当于路由，决定调用哪个页面创建函数。 */
    if(is_led_page(current) && screen != current) {
        char phase[32];
        ui_json_text(&bridge, bridge.state, "$.led_diagnostics.phase", phase, sizeof(phase));
        if(led_pending_screen < 0) command("{\"cmd\":\"led_diag_exit\"}");
        if(state_flag("$.led_diagnostics.owned") && strcmp(phase, "disconnected") && strcmp(phase, "error")) {
            led_pending_screen = (int)screen;
            return; /* Keep this page until the final clear is acknowledged. */
        }
        /* Disconnected/error mode has no sequence timer. Allow access to Sensor
         * Test for reconnection; backend ownership still blocks gameplay. */
    }
    bool entering_presets=screen==UI_POSITION_PRESETS && current!=screen;
    position.preset_dialog=0;
    position.preset_pending=false;
    position.preset_error=position.preset_submit=position.preset_cancel=NULL;
    current = screen;
    if(entering_presets) preset_request_list();
    switch(screen) {
        case UI_HOME: home(); break;
        case UI_SETUP: setup(); break;
        case UI_PROFILES: profiles(); break;
        case UI_HISTORY: history(); break;
        case UI_PLAYER_EDITOR: player_editor(); break;
        case UI_BOARD_SETUP: board_setup(); break;
        case UI_GAME: active_game(); break;
        case UI_REVIEW: review(); break;
        case UI_MOVE_EDITOR: move_editor(); break;
        case UI_DIAGNOSTICS: diagnostics(); break;
        case UI_INSTRUCTIONS: instructions(); break;
        case UI_COACHING: coaching_page(); break;
        case UI_CUSTOM_EDITOR: custom_editor(); break;
        case UI_POSITION_PRESETS: preset_positions(); break;
        case UI_FEN_IMPORT: fen_import(); break;
        case UI_POSITION_ADVANCED: position_advanced(); break;
        case UI_REQUIRED_PIECES: required_pieces(); break;
        case UI_BOARD_TEST: board_test_menu(); break;
        case UI_LED_TEST: led_test_menu(); break;
        case UI_LED_AUTO: case UI_LED_MANUAL: case UI_LED_CURRENT: led_test_page(); break;
        default: break;
    }
    refresh_live();
    lv_obj_update_layout(root());
}
void scb_ui_init(const char *path) {
    /* 打开玩家库、初始化本机通信，再显示首页。 */
    page_offset = 0;
    quit_requested = false;
    led_color_choice = 0;
    led_pending_screen = -1;
    editing_id = deleting_id = 0;
    memset(&config, 0, sizeof(config));
    position_reset();
    config.minutes = 10;
    config.diagnostic_rotation = 3; /* Fixed final Pi Terminal view. */
    config.coach[0] = config.coach[1] = -1;
    config.pick_side = -1;
    config.review_return = UI_HISTORY;
    local_notice[0] = '\0';
    player_store_open(&store, path);
    snprintf(database_path, sizeof(database_path), "%s", store.path);
    ui_bridge_init(&bridge, getenv("SCB_UI_TEST_MODE") != NULL);
    scb_ui_show(UI_HOME);
}
void scb_ui_shutdown(void) {
    if(state_flag("$.led_diagnostics.owned")) {
        ui_bridge_send(&bridge, "{\"cmd\":\"led_diag_exit\"}");
        ui_bridge_poll(&bridge, lv_tick_get());
    }
    ui_bridge_close(&bridge); player_store_close(&store);
}
bool scb_ui_quit_requested(void) { return quit_requested; }
void scb_ui_preview_setup(int mode) {
    /* 仅供离线版式渲染，不向后台发送设置。 */
    if(!bridge.disabled || mode < 0 || mode > 2) return;
    config.mode = mode;
    scb_ui_show(UI_SETUP);
}
void scb_ui_preview_feedback(UiScreen screen, int state) {
    /* 只供 --snapshots 的隔离预览，模拟数据绝不进入正常应用或真实数据库。 */
    if(!bridge.disabled || (screen!=UI_CUSTOM_EDITOR && screen!=UI_BOARD_SETUP)) return;
    position.custom=true;
    position_load("K6k/8/8/8/8/8/P7/6N1 w - - 0 1");
    snprintf(position.message,sizeof(position.message),"Preview fixture / simulated sensor data.");
    uint64_t expected=(UINT64_C(1)<<56)|(UINT64_C(1)<<63)|(UINT64_C(1)<<8)|(UINT64_C(1)<<6);
    uint64_t mask=state==2 ? (expected & ~(UINT64_C(1)<<8))|(UINT64_C(1)<<27):expected;
    bridge.connected=true; bridge.last_state=lv_tick_get();
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":%s,\"board\":\"%016" PRIX64 "\",\"message\":\"Preview fixture / simulated sensor data.\"}",state ? "true":"false",mask);
    scb_ui_show(screen);
}
void scb_ui_text_input(const char *value) {
    if((position.preset_dialog==1 || position.preset_dialog==2 || current == UI_PLAYER_EDITOR || current == UI_MOVE_EDITOR || current == UI_FEN_IMPORT || current == UI_POSITION_ADVANCED) && name_input) lv_textarea_add_text(name_input, value);
}
void scb_ui_backspace(void) {
    if((position.preset_dialog==1 || position.preset_dialog==2 || current == UI_PLAYER_EDITOR || current == UI_MOVE_EDITOR || current == UI_FEN_IMPORT || current == UI_POSITION_ADVANCED) && name_input) lv_textarea_delete_char(name_input);
}
void scb_ui_submit(void) {
    if(position.preset_dialog) preset_action((Hit){.action=A_PRESET_SUBMIT});
    else if(current == UI_FEN_IMPORT) position_action((Hit){.action=A_FEN_APPLY});
    else if(current == UI_POSITION_ADVANCED) position_action((Hit){.action=A_ADVANCED_APPLY});
    else save_player();
}
void scb_ui_tick(void) {
    /* 主循环反复调用：收后台消息，按结果跳转并更新实时显示。 */
    last_changes = ui_bridge_poll(&bridge, lv_tick_get());
    if(last_changes & SCB_BRIDGE_POSITION) position_reply();
    if(last_changes & SCB_BRIDGE_PRESETS) preset_reply();
    if(position.preset_pending && !service_online()) {
        position.preset_pending=false;
        disable(position.preset_submit,true);disable(position.preset_cancel,false);
        label_value(position.preset_error,"Connection lost. Changes may have been saved. Cancel and reopen My Presets before retrying.");
    }
    if(led_pending_screen >= 0) {
        char phase[32];
        ui_json_text(&bridge, bridge.state, "$.led_diagnostics.phase", phase, sizeof(phase));
        if(!state_flag("$.led_diagnostics.owned") || !service_online() ||
           !strcmp(phase, "disconnected") || !strcmp(phase, "error")) {
            UiScreen target = (UiScreen)led_pending_screen;
            led_pending_screen = -1;
            scb_ui_show(target);
        }
    }
    if((last_changes & SCB_BRIDGE_HISTORY) && current == UI_HISTORY) scb_ui_show(UI_HISTORY);
    if((last_changes & SCB_BRIDGE_REVIEW) && current == UI_REVIEW) {
        config.review_pending = false;
        scb_ui_show(UI_REVIEW);
    }
    if(current == UI_BOARD_SETUP && !config.reconnecting && (state_flag("$.active") ||
       (position.starting && ui_json_int(&bridge, bridge.state, "$.game_id", 0)>0))) {
        position.starting=false;
        scb_ui_show(UI_GAME);
    }
    if(config.ending && service_online() && !state_flag("$.active")) {
        config.ending = false;
        config.history_offset = 0;
        scb_ui_show(UI_HISTORY);
        request_history();
    }
    uint32_t now = lv_tick_get();
    if(last_changes || (uint32_t)(now - last_live_refresh) >= 200) {
        refresh_live();
        last_live_refresh = now;
    }
}
const char *scb_ui_screen_name(UiScreen screen) { return screen_names[screen]; }
void scb_ui_write_hotspots(FILE *out) {
    fputc('[', out);
    bool first = true;
    for(unsigned i = 0; i < hit_count; ++i) {
        Hit *hit = &hits[i];
        if(!hit->target) continue;
        lv_area_t a;
        lv_obj_get_coords(hit->obj, &a);
        if(!first) fputc(',', out);
        first = false;
        fprintf(out, "{\"id\":\"%s\",\"target\":\"%s\",\"x\":%d,\"y\":%d,\"w\":%d,\"h\":%d,\"disabled\":%s}",
                hit->id, hit->target, (int)a.x1, (int)a.y1, (int)(a.x2-a.x1+1), (int)(a.y2-a.y1+1),
                lv_obj_has_state(hit->obj, LV_STATE_DISABLED) ? "true" : "false");
    }
    fputc(']', out);
}
static bool press(const char *id) {
    for(unsigned i = 0; i < hit_count; ++i) {
        if(!strcmp(hits[i].id, id)) {
            lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
            return true;
        }
    }
    fprintf(stderr, "Missing UI action: %s\n", id);
    return false;
}
static bool label_bounds(lv_obj_t *parent) {
    lv_area_t bounds;
    lv_obj_get_coords(parent, &bounds);
    for(uint32_t i = 0; i < lv_obj_get_child_count(parent); ++i) {
        lv_obj_t *child = lv_obj_get_child(parent, i);
        if(lv_obj_check_type(child, &lv_label_class) && lv_label_get_text(child)[0]) {
            lv_area_t a;
            lv_obj_get_coords(child, &a);
            if(a.x1 < bounds.x1 || a.x2 > bounds.x2 ||
               (!lv_obj_has_flag(parent, LV_OBJ_FLAG_SCROLLABLE) && (a.y1 < bounds.y1 || a.y2 > bounds.y2))) {
                fprintf(stderr, "Text outside parent: %s\n", lv_label_get_text(child));
                return false;
            }
        }
        if(!label_bounds(child)) return false;
    }
    return true;
}
bool scb_ui_smoke_test(void) {
    /* The host supplies an isolated temporary database for this test. */
    if(!data_ok || player_count || selected.id) return false;
    if(!press("diagnostics") || current != UI_BOARD_TEST || !press("sensor-test") || current != UI_DIAGNOSTICS || config.diagnostic_rotation != 3) return false;
    const int corners[4][4] = {{56,63,0,7}, {56,63,0,7}, {56,63,0,7}, {56,63,0,7}};
    for(int turn = 0; turn < 4; ++turn) {
        int rotation = config.diagnostic_rotation;
        bool seen[64] = {false};
        for(int row = 0; row < 8; ++row) for(int col = 0; col < 8; ++col) {
            int square = diagnostic_square(row, col, rotation);
            if(square < 0 || square >= 64 || seen[square]) return false;
            seen[square] = true;
            if(lv_obj_get_x(sensor_tiles[square]) != 112+col*62 ||
               lv_obj_get_y(sensor_tiles[square]) != 400+row*62) return false;
        }
        if(diagnostic_square(0,0,rotation) != corners[rotation][0] ||
           diagnostic_square(0,7,rotation) != corners[rotation][1] ||
           diagnostic_square(7,0,rotation) != corners[rotation][2] ||
           diagnostic_square(7,7,rotation) != corners[rotation][3]) return false;
        /* 点击旋转后的左上格，仍须选中其真正逻辑坐标。 */
        lv_obj_send_event(sensor_tiles[corners[rotation][0]], LV_EVENT_CLICKED, NULL);
        if(config.selected_square != corners[rotation][0] || !label_bounds(root())) return false;
        if(!press("rotate-board")) return false;
    }
    if(config.diagnostic_rotation != 3 || !press("back") || current != UI_BOARD_TEST || !press("back") || current != UI_HOME) return false;
    if(!press("new-game") || current != UI_SETUP) return false;
    if(!press("mode-computer") || config.mode != 1) return false;
    unsigned guidance_count = 0;
    for(unsigned i = 0; i < hit_count; ++i) if(hits[i].action == A_GUIDANCE) {
        if(hits[i].value != 2) return false;
        ++guidance_count;
    }
    if(guidance_count != 1 || config.human_guidance) return false;
    if(!press("setup-guidance-human") || !config.human_guidance || !press("side-black") || !config.human_guidance) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("side-white") || !press("setup-guidance-human") || config.human_guidance) return false;
    if(!press("mode-pvp") || config.guidance[0] || config.guidance[1]) return false;
    if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
    if(!press("setup-guidance-black") || !config.guidance[0] || !config.guidance[1]) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("setup-guidance") || config.guidance[0] || !config.guidance[1]) return false;
    if(!press("setup-guidance-black") || config.guidance[0] || config.guidance[1] || !press("mode-computer")) return false;
    if(!press("clock-five") || config.minutes != 5) return false;
    if(!press("choose-white") || current != UI_PROFILES) return false;
    if(!press("create-player") || !name_input) return false;
    lv_textarea_set_text(name_input, "   ");
    if(!press("save-player") || current != UI_PLAYER_EDITOR || !lv_label_get_text(form_error)[0]) return false;
    lv_textarea_set_text(name_input, "UI test player");
    if(!press("save-player") || current != UI_PROFILES || strcmp(selected.name, "UI test player")) return false;
    int64_t id = selected.id;
    if(!press("rename-player") || !name_input) return false;
    lv_textarea_set_text(name_input, "Renamed test player");
    if(!press("save-player") || strcmp(selected.name, "Renamed test player")) return false;
    char path[sizeof(database_path)];
    snprintf(path, sizeof(path), "%s", database_path);
    scb_ui_shutdown();
    scb_ui_init(path);
    if(selected.id != id || strcmp(selected.name, "Renamed test player")) return false;
    if(!press("players") || !press("delete-player") || !press("cancel-delete") || player_count != 1) return false;
    if(!press("delete-player") || !press("confirm-delete") || selected.id || player_count) return false;
    for(int i = 0; i < 6; ++i) {
        char name[25];
        snprintf(name, sizeof(name), "Long player name %07d", i);
        if(!player_store_create(&store, name)) return false;
    }
    scb_ui_show(UI_PROFILES);
    if(row_count != 4 || !press("next-players") || page_offset != 4 || row_count != 2) return false;
    if(!press("select-player") || selected.id != rows[0].id) return false;
    if(!press("previous-players") || page_offset) return false;
    if(!press("delete-player")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("cancel-delete")) return false;
    for(int i = 0; i < UI_SCREEN_COUNT; ++i) {
        scb_ui_show((UiScreen)i);
        lv_refr_now(NULL);
        if(!label_bounds(root())) return false;
        for(unsigned j = 0; j < hit_count; ++j) {
            lv_area_t a;
            lv_obj_get_coords(hits[j].obj, &a);
            if(a.x1 < 0 || a.y1 < 0 || a.x2 >= 720 || a.y2 >= 1280) return false;
        }
        if(scb_ui_quit_requested() || !press("quit-game") || !scb_ui_quit_requested()) return false;
        quit_requested = false;
    }
    scb_ui_show(UI_SETUP);
    if(!press("mode-coach") || config.coach[0] != -1 || config.coach[1] != -1) return false;
    if(!press("prepare") || current != UI_SETUP || !strstr(lv_label_get_text(status_label), "each choose")) return false;
    if(!press("coach-white-on") || !press("coach-black-off") || config.coach[0] != 1 || config.coach[1] != 0) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 仅在隔离测试里注入长名字、长说明和占用，检查有数据时的版式。 */
    bridge.connected = true;
    bridge.last_state = lv_tick_get();
    snprintf(bridge.state, sizeof(bridge.state), "{\"active\":true,\"board_connected\":true,\"board_known\":true,\"board\":\"FFFF00000000FFFF\",\"expected_board\":\"FFFF00000000FFFF\",\"guidance\":true,\"white\":\"Long player name 12345678\",\"black\":\"Another long player name\",\"fen\":\"8/8/8/8/8/8/8/8 w - - 0 1\",\"computer_move\":\"b7a8q\",\"computer_action\":{\"move\":\"b7a8q\",\"replacement\":\"queen\",\"steps\":[\"Remove the opponent's piece from a8.\",\"Move your piece from b7 to a8.\",\"Replace the pawn on a8 with a queen of the same color.\",\"Confirm the replacement below after placing it.\"]}}");
    const UiScreen populated[] = {UI_GAME, UI_DIAGNOSTICS, UI_INSTRUCTIONS};
    for(unsigned i = 0; i < sizeof(populated)/sizeof(populated[0]); ++i) {
        scb_ui_show(populated[i]);
        lv_refr_now(NULL);
        if(!label_bounds(root())) return false;
    }
    /* 对局恢复指引必须保留坐标；长列表在状态卡片内滚动，不能被截成省略号。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"restore\":true,\"board_connected\":true,\"board_known\":true,\"message\":\"Illegal move. Restore the last accepted position.\",\"board_correction\":{\"text\":\"b7: missing piece - place a piece on b7.\\nc6: unexpected piece - remove the piece from c6.\"}}");
    bridge.last_state=lv_tick_get();
    scb_ui_show(UI_GAME);
    lv_refr_now(NULL);
    if(!strstr(lv_label_get_text(status_label),"b7: missing piece") ||
       !strstr(lv_label_get_text(status_label),"c6: unexpected piece") ||
       lv_label_get_long_mode(status_label)!=LV_LABEL_LONG_WRAP ||
       !lv_obj_has_flag(lv_obj_get_parent(status_label),LV_OBJ_FLAG_SCROLLABLE) || !label_bounds(root())) return false;
    /* Diagnostic page guards and logical board corners, software fixture only. */
    scb_ui_show(UI_LED_TEST);
    for(int i=0; i<3; ++i) if(!lv_obj_has_state(led_entry[i], LV_STATE_DISABLED)) return false;
    snprintf(bridge.state, sizeof(bridge.state), "{\"board_connected\":true,\"led_diagnostics\":{\"owned\":false}}");
    bridge.last_state = lv_tick_get();
    scb_ui_show(UI_LED_MANUAL);
    for(int row=0; row<8; ++row) for(int col=0; col<8; ++col) {
        int index=diagnostic_square(row,col,config.diagnostic_rotation);
        if(lv_obj_get_x(led_tiles[index]) != 112+col*62 || lv_obj_get_y(led_tiles[index]) != 400+row*62) return false;
        char square[3]={(char)('a'+col),(char)('8'-row),0};
        if(strcmp(lv_label_get_text(lv_obj_get_child(led_tiles[index],0)), square)) return false;
    }
    scb_ui_show(UI_LED_TEST);
    for(int i=0; i<3; ++i) if(lv_obj_has_state(led_entry[i], LV_STATE_DISABLED)) return false;
    if(!press("back") || current != UI_BOARD_TEST || !press("back") || current != UI_HOME) return false;
    /* Custom editor and sensing must share all 64 screen positions and click mappings. */
    position_load("8/8/8/8/8/8/8/8 w - - 0 1");
    scb_ui_show(UI_CUSTOM_EDITOR);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(custom_tiles[q])!=128+col*58 || lv_obj_get_y(custom_tiles[q])!=396+row*58) return false;
        position.piece=5;
        lv_obj_send_event(custom_tiles[q],LV_EVENT_CLICKED,NULL);
        if(position.cells[index]!='P') return false;
        if(lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=128+col*58 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=396+row*58) return false;
        position.piece=12;
        lv_obj_send_event(custom_tiles[q],LV_EVENT_CLICKED,NULL);
        if(position.cells[index]!='.') return false;
    }
    /* Draft e2 expected, but sensed a1: both missing and unexpected squares get borders. */
    position.cells[52]='P'; position_build();
    bridge.connected=true; bridge.last_state=lv_tick_get();
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\",\"expected_board\":\"0000000000000001\"}");
    scb_ui_show(UI_CUSTOM_EDITOR);
    for(int q=0;q<64;++q)
        if(lv_obj_get_style_border_width(custom_tiles[q],0)!=((q==0 || q==12) ? 3:0)) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000001000\"}");
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    if(!strstr(lv_label_get_text(status_label),"matches the target")) return false;
    const char *unavailable[]={
        "{\"board_connected\":false,\"board_known\":true,\"board\":\"0000000000000000\"}",
        "{\"board_connected\":true,\"board_known\":false,\"board\":\"0000000000000000\"}",
        "{\"board_connected\":true,\"board_known\":true,\"board\":\"invalid\"}"};
    for(unsigned i=0;i<sizeof(unavailable)/sizeof(unavailable[0]);++i) {
        snprintf(bridge.state,sizeof(bridge.state),"%s",unavailable[i]); refresh_live();
        if(!strstr(lv_label_get_text(status_label),"unavailable")) return false;
        for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    }
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000000\"}");
    refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[12],0)!=3) return false;
    bridge.last_state=lv_tick_get()-3000; refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[12],0) || !strstr(lv_label_get_text(status_label),"unavailable")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 后续摆棋页也必须复用同一映射和红框，而不只是编辑页。 */
    position.custom=true;
    bridge.last_state=lv_tick_get();
    scb_ui_show(UI_BOARD_SETUP);
    if(setup_expected!=(UINT64_C(1)<<12)) return false;
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(setup_tiles[q])!=144+col*54 || lv_obj_get_y(setup_tiles[q])!=390+row*54 ||
           lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=144+col*54 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=390+row*54) return false;
        if(lv_obj_get_style_border_width(setup_tiles[q],0)!=(q==12 ? 3:0)) return false;
    }
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\"}");
    refresh_live();
    for(int q=0;q<64;++q)
        if(lv_obj_get_style_border_width(setup_tiles[q],0)!=((q==0 || q==12) ? 3:0)) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000001000\"}");
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    /* 断线和过期的旧占用均不得继续显示红框。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":false,\"board_known\":false}"); refresh_live();
    if(!strstr(lv_label_get_text(status_label),"unavailable")) return false;
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    /* 重连时比较最后接受的局面，不误用仍在编辑的草稿。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\",\"fen\":\"8/8/8/8/8/8/8/K7 w - - 0 1\"}");
    scb_ui_show(UI_BOARD_SETUP);
    if(setup_expected!=1 || !config.reconnecting) return false;
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 历史回放也使用传感器页映射，但绝不操作实物或修改历史。 */
    scb_ui_show(UI_REVIEW);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=64+col*74 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=330+row*74) return false;
    }
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    puts("PASS: custom editor/sensor alignment, all 64 clicks, live draft mismatch borders and unavailable data.");
    puts("PASS: SQLite player creation, validation, rename, reopen, selection, delete confirmation and page bounds.");
    return true;
}

/* Full native-widget exercise against a separately started, isolated test service. */
static bool wait_json(const char *document, const char *path, const char *expected) {
    uint32_t started = lv_tick_get();
    while((uint32_t)(lv_tick_get() - started) < 8000) {
        scb_ui_tick();
        lv_timer_handler();
        char value[128];
        if(ui_json_text(&bridge, document, path, value, sizeof(value)) && !strcmp(value, expected)) return true;
        struct timespec delay = {0, 5000000};
        nanosleep(&delay, NULL);
    }
    fprintf(stderr, "Service UI test timed out: %s=%s. Reply: %s\nState: %s\n", path, expected, document, bridge.state);
    return false;
}
bool scb_ui_service_test(void) {
    if(!wait_json(bridge.state, "$.type", "state")) return false;
    if(!press("players") || !press("create-player")) return false;
    lv_textarea_set_text(name_input, "Alpha integration");
    if(!press("save-player") || !press("create-player")) return false;
    lv_textarea_set_text(name_input, "Beta integration");
    if(!press("save-player") || !press("use-player")) return false;
    if(!press("choose-black") || !press("select-player") || !press("use-player")) return false;
    if(!press("clock-none") || !press("prepare") || current != UI_BOARD_SETUP) return false;
    if(!wait_json(bridge.state, "$.ports[0].description", "Configured board port")) return false;
    if(!press("connect-board") || !wait_json(bridge.state, "$.board_known", "1")) return false;
    /* A periodic scan may still be completing, so wait before requesting the check. */
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position")) return false;
    if(!wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game")) return false;
    if(!wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
    if(!wait_json(bridge.state, "$.last_move", "e2e4")) return false;
    char accepted_fen[128];
    if(!ui_json_text(&bridge, bridge.state, "$.fen", accepted_fen, sizeof(accepted_fen))) return false;
    if(!press("view-position") || !wait_json(bridge.review, "$.move", "e2e4")) return false;
    if(!press("back") || current != UI_GAME) return false;
    if(!press("pause") || !wait_json(bridge.state, "$.paused", "1")) return false;
    /* 棋盘测试复用串口；进入、扫描和返回不更改已接受的对局。 */
    if(!press("back") || !press("diagnostics") || !press("sensor-test") || current != UI_DIAGNOSTICS) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("scan-board")) return false;
    if(!wait_json(bridge.state, "$.scan_timing.frame_us", "10000")) return false;
    if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[28], 0)), "O")) return false;
    if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[12], 0)), "")) return false;
    for(int i = 0; i < 4; ++i) {
        if(!press("rotate-board") || !state_flag("$.active") || !state_flag("$.paused")) return false;
        if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[28], 0)), "O") ||
           strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[12], 0)), "")) return false;
    }
    if(config.diagnostic_rotation != 3) return false;
    if(!press("back") || !press("back") || !press("continue-game") || current != UI_GAME || !state_flag("$.paused")) return false;
    /* Black is now to move. White's independent preference must not affect it. */
    if(!press("game-guidance") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance")) return false;
    if(!press("game-guidance") || !wait_json(bridge.state, "$.guidance_white", "0")) return false;
    if(!press("game-guidance-black") || !wait_json(bridge.state, "$.guidance", "1")) return false;
    if(!state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
    if(!press("game-guidance-black") || !wait_json(bridge.state, "$.guidance", "0")) return false;
    /* 已开始的对局仍可通过连接入口断开并重新连接，不重置时钟。 */
    if(!press("game-connection") || current != UI_BOARD_SETUP || !config.reconnecting) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("connect-board")) return false;
    if(!wait_json(bridge.state, "$.board_connected", "0") || !wait_json(bridge.state, "$.usb_busy", "0")) return false;
    if(!press("connect-board") || !wait_json(bridge.state, "$.board_known", "1")) return false;
    if(!press("return-game") || current != UI_GAME || !state_flag("$.paused")) return false;
    /* Reconnection is not fault recovery: reset must be explicitly verified. */
    if(!press("back") || !press("diagnostics") || !press("sensor-test")) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("reset-fault")) return false;
    if(!wait_json(bridge.state, "$.fault", "") || !state_flag("$.paused")) return false;
    if(!press("sensor-game") || current != UI_GAME) return false;
    if(!press("pause") || !wait_json(bridge.state, "$.paused", "0")) return false;
    if(!press("end") || !press("cancel-end") || !state_flag("$.active")) return false;
    if(!press("end") || !press("confirm-end")) return false;
    if(!wait_json(bridge.history, "$.total", "1") || current != UI_HISTORY) return false;
    if(!press("review-game") || !wait_json(bridge.review, "$.total", "1")) return false;
    if(!press("next-move") || !wait_json(bridge.review, "$.move", "e2e4")) return false;
    if(!press("previous-move") || !wait_json(bridge.review, "$.ply", "0")) return false;
    if(!press("back") || current != UI_HISTORY || !press("back") || current != UI_HOME) return false;
    /* Exercise the real diagnostic socket path after ending the test game. */
    if(!press("diagnostics") || !press("led-test") || current != UI_LED_TEST) return false;
    if(!press("led-manual") || !wait_json(bridge.state, "$.led_diagnostics.known", "1") || current != UI_LED_MANUAL) return false;
    for(unsigned i=0; i<hit_count; ++i) if(hits[i].action == A_LED_COLOR && hits[i].value == 1)
        lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
    if(led_color_choice != 1) return false;
    lv_obj_send_event(led_tiles[28], LV_EVENT_CLICKED, NULL);
    if(!wait_json(bridge.state, "$.led_diagnostics.active_leds", "1")) return false;
    char pixels[80];
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.pixels", pixels, sizeof(pixels));
    if(strlen(pixels)!=64 || pixels[28]!='G') return false;
    if(!press("led-clear") || !wait_json(bridge.state, "$.led_diagnostics.active_leds", "0")) return false;
    if(!press("back") || !wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST || !press("led-auto")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle") || !press("led-start")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.running", "1") || !press("led-pause")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.paused", "1") || !press("led-resume")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.paused", "0") || !press("led-stop")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle") || !press("back")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST || !press("led-current")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle")) return false;
    for(unsigned i=0; i<hit_count; ++i) if(hits[i].action == A_LED_PATTERN && hits[i].value == 0)
        lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
    if(!wait_json(bridge.state, "$.led_diagnostics.active_leds", "64")) return false;
    if(!press("led-stop") || !wait_json(bridge.state, "$.led_diagnostics.phase", "idle")) return false;
    if(!press("back") || !wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST) return false;
    /* Verify PvC setup serialization for both selected human colors, without
     * starting another game or asking the emulator to impersonate gameplay. */
    if(!press("back") || !press("back") || !press("new-game") || !press("mode-computer")) return false;
    if(!press("setup-guidance-human") || !press("side-black") || !config.human_guidance || !press("prepare")) return false;
    if(!wait_json(bridge.state, "$.mode", "pvc") || !wait_json(bridge.state, "$.human", "b") ||
       !wait_json(bridge.state, "$.guidance_human", "1") || state_flag("$.guidance_white")) return false;
    if(!press("back") || !press("side-white") || !config.human_guidance || !press("prepare")) return false;
    if(!wait_json(bridge.state, "$.human", "w") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance_black")) return false;
    if(!press("back") || !press("setup-guidance-human") || !press("prepare") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
    /* The PTY still reports the accepted e2e4 board. Reuse that actual saved
     * position as a Custom game, with Black human to move, to exercise the
     * real Human Guidance runtime control without a computer search. */
    if(!press("back") || !press("side-black") || !press("position-custom") || !press("custom-fen")) return false;
    lv_textarea_set_text(name_input, accepted_fen);
    if(!press("fen-apply") || !wait_json(bridge.position, "$.valid", "1") ||
       current != UI_CUSTOM_EDITOR || !press("custom-continue")) return false;
    uint32_t settings_started = lv_tick_get();
    while(current != UI_SETUP && lv_tick_get() - settings_started < 3000) {
        scb_ui_tick(); struct timespec delay = {0, 5000000}; nanosleep(&delay, NULL);
    }
    if(current != UI_SETUP || !press("prepare") || !wait_json(bridge.state, "$.human", "b") ||
       !wait_json(bridge.state, "$.initial_fen", accepted_fen)) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position") ||
       !wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game") ||
       !wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
    if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "1") ||
       !state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
    if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("end") || !press("confirm-end") ||
       !wait_json(bridge.history, "$.total", "2")) return false;
    puts("PASS: per-player PvP runtime controls and PvC human-side setup settings synchronize with the real backend.");
    puts("PASS: native LED navigation, manual selection, auto controls, capped full load and acknowledged exit (emulated MCU only).");
    puts("PASS: native UI -> Unix socket -> real rules/SQLite -> emulated serial -> accepted move -> saved replay.");
    return true;
}

/* Full native custom-position workflow, only launched with an explicit temporary
 * database/socket and a PTY emulator by custom_position_ui_tests.py. */
static bool press_action(Action action, int64_t value) {
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==action && hits[i].value==value) {
        lv_obj_send_event(hits[i].obj,LV_EVENT_CLICKED,NULL);
        return true;
    }
    return false;
}
static bool feedback_test_stage(const char *value) {
    const char *path=getenv("SCB_UI_FEEDBACK_MARKER");
    if(!path) return false;
    FILE *file=fopen(path,"w");
    if(!file) return false;
    fputs(value,file);
    return fclose(file)==0;
}
static bool wait_preset_ui(int dialog, bool library) {
    uint32_t began=lv_tick_get();
    while(lv_tick_get()-began<5000) {
        scb_ui_tick();lv_timer_handler();
        if(position.preset_dialog==dialog && !position.preset_pending &&
           (!library || (current==UI_POSITION_PRESETS && !position.preset_loading &&
             ui_json_int(&bridge,bridge.presets,"$.request_id",-1)==(int64_t)position.preset_request_id &&
             ui_json_int(&bridge,bridge.presets,"$.success",0)))) {
            lv_refr_now(NULL);
            return label_bounds(root());
        }
        struct timespec delay={0,5000000};nanosleep(&delay,NULL);
    }
    fprintf(stderr,"Preset UI timeout: dialog=%d state=%s\n",position.preset_dialog,bridge.presets);
    return false;
}
bool scb_ui_custom_service_test(void) {
    if(!wait_json(bridge.state,"$.type","state") || position.custom || !press("new-game")) return false;
    if(!press("position-custom") || current!=UI_CUSTOM_EDITOR || !press("custom-presets")) return false;
    if(!wait_json(bridge.presets,"$.section","builtin") || !press_action(A_PRESET_LOAD,1) || current!=UI_CUSTOM_EDITOR) return false;
    const char *knight="K6k/8/8/8/8/8/P7/6N1 w - - 0 1";
    if(strcmp(position.fen,knight)) return false;
    // Save before connecting the PTY board: neither occupancy nor a game is needed.
    if(state_flag("$.board_connected") || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Saved Knight");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || current!=UI_CUSTOM_EDITOR ||
       !strstr(position.message,"Preset saved") || state_flag("$.board_connected")) return false;
    if(!press("custom-presets") || !wait_preset_ui(0,true)) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_PRESET_RENAME || hits[i].action==A_PRESET_DELETE) return false;
    if(!press("presets-user") || !wait_preset_ui(0,true) || ui_json_int(&bridge,bridge.presets,"$.total",0)!=1) return false;
    if(!press_action(A_PRESET_RENAME,0) || !wait_preset_ui(2,false)) return false;
    lv_textarea_set_text(name_input,"Renamed Knight");
    if(!press("preset-submit") || !wait_preset_ui(0,true)) return false;
    if(!press_action(A_PRESET_DELETE,0) || !wait_preset_ui(3,false) || !press("preset-cancel")) return false;
    if(!press_action(A_PRESET_LOAD,0) || strcmp(position.fen,knight)) return false;
    // Editing a loaded preset and Save as Preset always creates a new entry.
    if(!press("custom-black") || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Black Practice");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || !press("custom-presets") || !wait_preset_ui(0,true)) return false;
    if(ui_json_int(&bridge,bridge.presets,"$.total",0)!=2 || !press_action(A_PRESET_DELETE,1) || !wait_preset_ui(3,false)) return false;
    if(!press("preset-submit") || !wait_preset_ui(0,true) || ui_json_int(&bridge,bridge.presets,"$.total",0)!=1) return false;
    if(!press_action(A_PRESET_LOAD,0) || strcmp(position.fen,knight)) return false;
    char port[512];
    if(!getenv("SCB_SERIAL_PORT") || !ui_json_quote(&bridge,getenv("SCB_SERIAL_PORT"),port,sizeof(port)) ||
       !command("{\"cmd\":\"connect\",\"port\":%s}",port) || !wait_json(bridge.state,"$.board_known","1") ||
       !wait_json(bridge.state,"$.usb_busy","0")) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    /* 从 PTY MCU 经后台/socket 注入变化，验证真实刷新会点亮和清除红框。 */
    char baseline[20], mismatch[20];
    if(!ui_json_text(&bridge,bridge.state,"$.board",baseline,sizeof(baseline))) return false;
    snprintf(mismatch,sizeof(mismatch),"%016" PRIX64,(uint64_t)(strtoull(baseline,NULL,16)^UINT64_C(1)));
    if(!feedback_test_stage("mismatch") || !wait_json(bridge.state,"$.board",mismatch)) return false;
    refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[0],0)!=3) return false;
    if(!feedback_test_stage("restore") || !wait_json(bridge.state,"$.board",baseline)) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    if(!press_action(A_CUSTOM_PIECE,1) || !press_action(A_CUSTOM_SQUARE,56) ||
       lv_obj_get_style_border_width(custom_tiles[0],0)!=3) return false;
    if(!press_action(A_CUSTOM_PIECE,12) || !press_action(A_CUSTOM_SQUARE,56) ||
       lv_obj_get_style_border_width(custom_tiles[0],0) || strcmp(position.fen,knight)) return false;
    // Clear, place, replace, erase and restore through actual native widgets.
    if(!press("custom-clear")) return false;
    const int cells[]={0,48,62,7}, choices[]={0,5,4,6};
    for(int i=0;i<4;++i)
        if(!press_action(A_CUSTOM_PIECE,choices[i]) || !press_action(A_CUSTOM_SQUARE,cells[i])) return false;
    if(strcmp(position.fen,knight)) return false;
    if(!press_action(A_CUSTOM_PIECE,1) || !press_action(A_CUSTOM_SQUARE,62) || position.cells[62]!='Q') return false;
    if(!press_action(A_CUSTOM_PIECE,12) || !press_action(A_CUSTOM_SQUARE,62) || position.cells[62]!='.') return false;
    if(!press_action(A_CUSTOM_PIECE,4) || !press_action(A_CUSTOM_SQUARE,62) || strcmp(position.fen,knight)) return false;
    if(!press("custom-black") || position.side!='b' || !press("custom-white")) return false;
    if(!press("custom-advanced") || !press("advanced-apply") || strcmp(position.fen,knight)) return false;
    if(!press("custom-fen")) return false;
    lv_textarea_set_text(name_input,"invalid FEN");
    if(!press("fen-apply") || !wait_json(bridge.position,"$.valid","0") || current!=UI_FEN_IMPORT || strcmp(position.fen,knight)) return false;
    lv_textarea_set_text(name_input,knight);
    if(!press("fen-apply") || !wait_json(bridge.position,"$.valid","1")) return false;
    scb_ui_tick();
    if(current!=UI_CUSTOM_EDITOR || !position.valid || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Imported Practice");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Renamed Knight");
    if(!press("preset-submit") || !wait_json(bridge.presets,"$.success","0") || position.preset_dialog!=1) return false;
    if(!strstr(lv_label_get_text(position.preset_error),"already exists") || !press("preset-cancel")) return false;
    if(!press("custom-continue")) return false;
    // wait_json may find the previous valid reply; wait for the actual route.
    uint32_t began=lv_tick_get();
    while(current!=UI_SETUP && lv_tick_get()-began<3000) { scb_ui_tick(); struct timespec d={0,5000000}; nanosleep(&d,NULL); }
    if(current!=UI_SETUP || !press("choose-white") || !press_action(A_SELECT,1) || !press("use-player")) return false;
    if(!press("choose-black") || !press_action(A_SELECT,2) || !press("use-player") || !press("clock-five")) return false;
    if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
    if(!press("prepare") || current!=UI_BOARD_SETUP || !wait_json(bridge.state,"$.starting_position","custom")) return false;
    if(!wait_json(bridge.state,"$.guidance_white","1") || state_flag("$.guidance_black")) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    if(!press("required-pieces") || current!=UI_REQUIRED_PIECES || !press("pieces-next") || !press("back")) return false;
    if(!wait_json(bridge.state,"$.board_known","1") || !wait_json(bridge.state,"$.usb_busy","0")) return false;
    if(!press("check-position") || !wait_json(bridge.state,"$.ready","1") || !press("verify-pieces") || !press("start-game")) return false;
    if(!wait_json(bridge.state,"$.last_move","g1f3") || current!=UI_GAME) return false;
    if(!press("end") || !press("confirm-end") || !wait_json(bridge.history,"$.total","1")) return false;
    if(!press("review-game") || !wait_json(bridge.review,"$.fen",knight)) return false;
    if(!press("next-move") || !wait_json(bridge.review,"$.move","g1f3")) return false;
    puts("PASS: native Custom Mode preset/edit/FEN/advanced -> physical occupancy fixture -> real rules/SQLite -> saved custom replay (PTY only).");
    return true;
}
````

## S04 — pi5/tests/ui_hardware_tests.py

Snapshot/subsystem: Before this task — baseline 9fe9b61. Original lines **1–218**. SHA-256: `57f4748f108241aca966c7912040fcde230933cee74426efc6ccd9927df53613`.

Definitions (original line numbers): `Mcu` L20–L55; `Mcu.__init__` L22–L31; `Mcu.request` L33–L52; `Mcu.close` L54–L55; `HardwareFlowTests` L58–L215; `HardwareFlowTests.setUp` L59–L68; `HardwareFlowTests.tearDown` L70–L74; `HardwareFlowTests.start` L76–L80; `HardwareFlowTests.update_until` L82–L88; `HardwareFlowTests.leds` L90–L91; `HardwareFlowTests.computer_turn` L93–L99; `HardwareFlowTests.test_led_guidance_accepted_illegal_restore_and_end` L101–L126; `HardwareFlowTests.test_motion_waits_for_done_and_fresh_matching_snapshot` L128–L147; `HardwareFlowTests.test_motion_wrong_final_board_pauses_without_commit` L149–L155; `HardwareFlowTests.test_reconnect_does_not_clear_fault_explicit_reset_then_resume` L157–L174; `HardwareFlowTests.test_fault_during_motion_sends_stop_and_ignores_late_done` L176–L186; `HardwareFlowTests.test_no_runtime_opt_in_and_no_calibration_block_motion` L188–L198; `HardwareFlowTests.test_ack_is_not_motion_completion` L200–L205; `HardwareFlowTests.test_clock_or_internal_pause_stops_motion` L207–L215.

````python
"""Motion/fault/LED integration with real rules and SQLite, simulated MCU only."""
import os
from pathlib import Path
import queue
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from board_game import expected_occupancy
from game_store import GameStore
from scb_link import Frame
from ui_game import START_OCCUPANCY
from ui_service import UiCore
from ui_hardware import execute_motion


class Mcu:
    _failure = None
    def __init__(self):
        self.events = queue.Queue()
        self.commands = []
        self.mask = START_OCCUPANCY
        self.fault = "NONE"
        self.calibrated = True
        self.finish = threading.Event()
        self.entered = threading.Event()
        self.finish.set()
        self.motion_reply = "DONE"

    def request(self, cmd, **kwargs):
        self.commands.append(cmd)
        if cmd == "STATUS":
            return Frame("STATUS", 1, f"armed=0 moving=0 magnet=0 origin={int(self.calibrated)} steps=10 fault={self.fault}")
        if cmd == "SNAPSHOT":
            return Frame("SNAPSHOT", 1, f"occupy={self.mask:016X} frame=100 fault={self.fault}")
        if cmd == "CLEAR_FAULT":
            self.fault = "NONE"
        if cmd.startswith("MOVE "):
            self.entered.set()
            if not self.finish.wait(2):
                raise TimeoutError("Simulated motion timeout")
            return Frame(self.motion_reply, 1, "MOVE")
        if cmd.startswith("GOTO "):
            return Frame("DONE", 1, "GOTO")
        if cmd == "STOP":
            self.finish.set()
        if cmd == "SCAN":
            self.events.put(Frame("BOARD", None, f"{self.mask:016X}"))
        return Frame("ACK", 1, cmd)

    def close(self):
        self.finish.set()


class HardwareFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = GameStore(Path(self.temp.name) / "players.sqlite3")
        self.store.db.executescript("INSERT INTO players(name) VALUES('White'); INSERT INTO players(name) VALUES('Black');")
        self.link = Mcu()
        self.core = UiCore(self.store, link_factory=lambda _: self.link, automatic_motion=True)
        self.core.link = self.link
        self.core.last_ports = self.core.last_poll = self.core.now()
        self.s = self.core.session
        self.s.connection(True)

    def tearDown(self):
        self.link.finish.set()
        self.core.close()
        self.store.close()
        self.temp.cleanup()

    def start(self, mode="pvp"):
        self.s.prepare(mode, 1, 2, "w", 0, True)
        self.s.on_board(START_OCCUPANCY)
        self.s.check()
        self.s.start(True)

    def update_until(self, predicate):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            self.core.update()
            if predicate(): return
            time.sleep(.005)
        self.fail(f"Timed out: {self.core.state()}")

    def leds(self, command):
        self.update_until(lambda: self.core.led_sent == command and not self.core.led_job)

    def computer_turn(self):
        self.start("pvc")
        self.s.maybe_search = lambda **_: None
        self.s.on_board(expected_occupancy(self.s.game.fen(), "e2e4"))
        self.s.commit("e2e4", explicit=True)
        self.s.computer_move = "e7e5"
        self.link.mask = self.s.mask

    def test_led_guidance_accepted_illegal_restore_and_end(self):
        self.start()
        self.leds("LED_CLEAR")
        self.s.on_board(START_OCCUPANCY & ~(1 << 12))
        self.s.event("LIFT e2")
        self.leds("GUIDE 0000000010100000")
        self.assertEqual(self.s.legal_destinations, ["e3", "e4"])
        self.s.on_board(START_OCCUPANCY)
        self.leds("LED_CLEAR")
        self.s.on_board(expected_occupancy(self.s.game.fen(), "e2e4"))
        self.s.event("MOVE e2e4")
        self.leds("MARK e2 e4 LEGAL")
        self.s.on_board(self.s.mask)  # A periodic SCAN must not erase accepted feedback.
        self.assertEqual(self.s.feedback_command, "MARK e2 e4 LEGAL")
        accepted = self.s.mask
        self.s.on_board(accepted ^ (1 << 52) ^ (1 << 28))
        self.s.event("MOVE e7e4")
        self.leds("MARK e7 e4 ILLEGAL")
        self.s.event("LIFT d7")
        self.s.set_guidance(False)
        self.assertEqual(self.s.feedback_command, "MARK e7 e4 ILLEGAL")
        self.assertEqual(self.s.game.move_history, ["e2e4"])
        self.s.on_board(accepted)
        self.leds("LED_CLEAR")
        self.s.end()
        self.assertEqual(self.s.feedback_command, "LED_CLEAR")

    def test_motion_waits_for_done_and_fresh_matching_snapshot(self):
        self.computer_turn()
        target = expected_occupancy(self.s.game.fen(), "e7e5")
        self.link.finish.clear()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertTrue(self.link.entered.wait(1))
        self.s.on_board(target)
        self.s.event("MOVE e7e5")
        with self.assertRaises(ValueError): self.s.commit("e7e5", explicit=True)
        self.assertEqual(self.s.game.move_history, ["e2e4"])
        self.assertNotIn("SNAPSHOT", self.link.commands)
        self.link.mask = target
        # A queued old frame cannot undo the post-motion snapshot.
        self.link.events.put(Frame("BOARD", None, f"{START_OCCUPANCY:016X}"))
        self.link.finish.set()
        self.update_until(lambda: self.core.motion_job is None)
        self.assertEqual(self.s.game.move_history, ["e2e4", "e7e5"])
        self.assertEqual(self.s.mask, target)
        self.assertFalse(self.s.motion_active)
        self.assertLess(self.link.commands.index("MOVE e7 e5"), self.link.commands.index("SNAPSHOT"))

    def test_motion_wrong_final_board_pauses_without_commit(self):
        self.computer_turn()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.update_until(lambda: self.core.motion_job is None)
        self.assertTrue(self.s.paused)
        self.assertIn("mismatch", self.core.fault)
        self.assertEqual(self.s.game.move_history, ["e2e4"])

    def test_reconnect_does_not_clear_fault_explicit_reset_then_resume(self):
        self.start()
        self.core.latch_fault("MOTION_TIMEOUT")
        self.core.handle({"cmd": "disconnect"})
        self.update_until(lambda: self.core.job is None)
        self.core.handle({"cmd": "connect", "port": "/dev/test"})
        self.update_until(lambda: self.core.link is not None)
        self.assertTrue(self.core.fault)
        self.assertTrue(self.s.paused)
        with self.assertRaises(ValueError): self.core.handle({"cmd": "resume"})
        self.update_until(lambda: not self.core.job)
        self.core.handle({"cmd": "reset_fault"})
        self.update_until(lambda: not self.core.job)
        self.assertFalse(self.core.fault)
        self.assertTrue(self.s.paused)  # Reset does not restart clocks/play.
        self.core.handle({"cmd": "resume"})
        self.update_until(lambda: not self.core.job)
        self.assertFalse(self.s.paused)

    def test_fault_during_motion_sends_stop_and_ignores_late_done(self):
        self.computer_turn()
        self.link.finish.clear()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertTrue(self.link.entered.wait(1))
        self.link.events.put(Frame("FAULT", None, "MOTION_TIMEOUT"))
        self.update_until(lambda: self.core.motion_job is None)
        self.assertIn("STOP", self.link.commands)
        self.assertEqual(self.s.game.move_history, ["e2e4"])
        self.assertTrue(self.s.paused)
        self.assertTrue(self.core.fault)

    def test_no_runtime_opt_in_and_no_calibration_block_motion(self):
        self.computer_turn()
        self.core.automatic_motion = False
        with self.assertRaises(ValueError): self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertNotIn("ARM", self.link.commands)
        self.core.automatic_motion = True
        self.link.calibrated = False
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.update_until(lambda: self.core.motion_job is None)
        self.assertNotIn("ARM", self.link.commands)
        self.assertTrue(self.core.fault)

    def test_ack_is_not_motion_completion(self):
        self.link.motion_reply = "ACK"
        with self.assertRaisesRegex(ValueError, "completion"):
            execute_motion(self.link, "e2e4", threading.Event())
        self.assertIn("STOP", self.link.commands)
        self.assertNotIn("SNAPSHOT", self.link.commands)

    def test_clock_or_internal_pause_stops_motion(self):
        self.computer_turn()
        self.link.finish.clear()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertTrue(self.link.entered.wait(1))
        self.s.pause("Time expired")
        self.update_until(lambda: self.core.motion_job is None)
        self.assertIn("STOP", self.link.commands)
        self.assertEqual(self.s.game.move_history, ["e2e4"])


if __name__ == "__main__": unittest.main()
````

## S05 — esp32/main/board_pins.h

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–72**. SHA-256: `0ed682351c867edce5ca42d3cef2757fecca65e70b06755347fb3795bc507b67`.

````c
#ifndef SCB_BOARD_PINS_H
#define SCB_BOARD_PINS_H
#ifdef ESP_PLATFORM
#include "sdkconfig.h"
#endif

/* SCBMasterPCBV3 + SCBSensorPCBV2.2, KiCad schematic AND PCB checked 2026-11-24.
 * GPIO numbers are not QFN pad numbers. Default IDC16 cable: pin n -> pin n.
 */
#define SCB_PIN_LED 21 /* LED_IN_3V3 -> U5 level shifter -> J4.9 */
#define SCB_MASTER_MUX_IN1 8
#define SCB_MASTER_MUX_IN2 9
#define SCB_MASTER_MUX_IN3 10
#if defined(CONFIG_SCB_SENSOR_NAMED_WIRING) && CONFIG_SCB_SENSOR_NAMED_WIRING
/* Custom cable crossed by signal NAME; not the default straight cable. */
#define SCB_PIN_ROW_A0 8
#define SCB_PIN_ROW_A1 9
#define SCB_PIN_ROW_A2 10
#else
#define SCB_PIN_ROW_A0 10 /* sensor J1.11 <- master J4.11 MUX_IN3 */
#define SCB_PIN_ROW_A1 9
#define SCB_PIN_ROW_A2 8 /* sensor J1.15 <- master J4.15 MUX_IN1 */
#endif
/* Sensor DIG_OUT1..8, also matching V3 master signal names. */
#define SCB_COLUMN_PINS {13, 14, 4, 5, 11, 12, 6, 7}
#define SCB_PIN_MAGNET 33
/* V3 schematic and PCB agree; obsolete V2 STEP/DIR selection removed. */
#define SCB_PIN_X_STEP 35
#define SCB_PIN_X_DIR 34
#define SCB_PIN_Y_STEP 37
#define SCB_PIN_Y_DIR 36
#define SCB_PIN_MOTOR_EN 38 /* active LOW */
#define SCB_PIN_UART_TX 17 /* J6.1, application UART1, NOT ROM UART0 */
#define SCB_PIN_UART_RX 18 /* J6.2 */
#define SCB_PIN_USB_DM 19
#define SCB_PIN_USB_DP 20
#define SCB_PIN_PCB_TEST 46 /* D6 anode, QFN pad 52; HIGH after app startup. */
#define SCB_UART_BAUD 115200
#define SCB_GPIO_COUNT 49U


#define SCB_SENSOR_REVERSE_ROWS 0
#define SCB_SENSOR_REVERSE_COLUMNS 0
/* DRV5053 -> diode column -> LM339 non-inverting input, external pull-up.
 * HIGH occupancy assumes the tested magnet orientation raises the column above
 * the fixed reference. Re-verify on the assembled PCB; do not auto-mask faults.
 */
#define SCB_SENSOR_ACTIVE_LOW 0
#define SCB_LED_REVERSE_ROWS 0
#define SCB_LED_REVERSE_COLUMNS 0
#define SCB_INVERT_X_DIR 0
#define SCB_INVERT_Y_DIR 0

#define SCB_SCAN_SETTLE_US 1000U
#define SCB_SCAN_FRAME_US 10000U /* 100 Hz nominal, complete 64-square frames. */
#define SCB_SCAN_LIMIT_US 20000U
#define SCB_CONTROL_TICK_MS 1U
#define SCB_DEBOUNCE_SCANS 2U
/* Coalesce automatic sensor traces to at most 5 snapshots/second. SCAN forces one. */
#define SCB_SENSOR_TRACE_INTERVAL_US 200000LL
#define SCB_FEEDBACK_LIMIT_US 100000U
#define SCB_LED_CHANNEL_LIMIT 32U
#define SCB_LINK_TIMEOUT_US 2000000LL
#define SCB_MAGNET_MAX_US 5000000LL
#define SCB_MOVE_TIMEOUT_US 30000000LL
#define SCB_STEP_INTERVAL_US 10000U
#define SCB_STEP_HIGH_US 5U
#define SCB_MAGNET_SETTLE_US 100000U
#define SCB_MAX_STEPS_PER_TILE 2000U
#define SCB_MAX_JOG_STEPS 1000

#endif
````

## S06 — esp32/main/scb_core.h

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–57**. SHA-256: `b40059a6237efd566cefe60fc8208d31215cfa93b79a72455457e05c8c78ebd6`.

````c
#ifndef SCB_CORE_H
#define SCB_CORE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "scb/sensor_matrix.h"
#include "scb/led_grid.h"

#define SCB_LINE_CAPACITY 128U
typedef struct {
    unsigned led_last_us, led_max_us, led_late, led_failed;
    unsigned heap_free, heap_min;
} ScbPlatformStats;
typedef struct {
    void *ctx;
    bool (*write)(void *, unsigned pin, bool high);
    bool (*read)(void *, unsigned pin);
    bool (*pulse)(void *, unsigned pin); /* One HIGH/LOW pulse, >=5 us HIGH. */
    bool (*show_leds)(void *, const ScbLedGrid *);
    void (*emit)(void *, const char *line); /* Whole newline-terminated frames. */
    bool (*stats)(void *, ScbPlatformStats *); /* Optional, platform measurements. */
} ScbIo;

typedef struct {
    ScbIo io;
    ScbDebouncer debounce;
    ScbMoveTracker tracker;
    ScbLedGrid leds;
    bool sampled[64], raw_frame[64], stable[64], board_ready, active_low;
    uint8_t sampled_inputs[8], raw_inputs[8], stable_inputs[8];
    unsigned stable_frame;
    bool sensor_trace_pending;
    uint8_t sensor_trace_rows; /* Occupied or changed physical MUX rows awaiting a trace. */
    uint64_t sensor_reported_bits;
    int64_t sensor_trace_at;
    unsigned row;
    int64_t row_ready_at;
    int64_t frame_started_at, last_frame_at, debounce_started_at;
    unsigned scan_frames, frame_us, max_frame_us, scan_misses, debounce_us;
    bool armed, moving, magnet, origin_valid, magnet_wanted;
    char fault[20]; /* Latched until an explicit safe CLEAR_FAULT command. */
    bool snapshot_pending;
    unsigned snapshot_id, snapshot_after;
    unsigned steps_per_tile, move_id, ignore_frames;
    int x, y, target_x, target_y;
    int64_t last_ping, next_step_at, move_started, magnet_started;
    char input[SCB_LINE_CAPACITY];
    size_t input_len;
    bool discard_line;
} ScbCore;

bool scb_core_init(ScbCore *, ScbIo, int64_t now_us);
void scb_core_tick(ScbCore *, int64_t now_us);
void scb_core_feed(ScbCore *, const void *, size_t, int64_t now_us);
/* For platform-level failures, also invalidates the carriage reference. */
void scb_core_fault(ScbCore *, const char *reason);
#endif
````

## S07 — esp32/main/scb_core.c

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–529**. SHA-256: `ed6b86fd648191fce4188d48ba464bc655f429d34fb95dfe6656dca354b91550`.

Definitions (original line numbers): `emit` L17; `reply` L28; `power_off` L33; `scb_core_fault` L44; `set_row` L59; `scb_core_init` L66; `occupancy_bits` L88; `board_report` L95; `sensor_row_report` L114; `sensor_trace` L128; `scan_tick` L148; `integer` L225; `require_armed` L233; `begin_motion` L243; `command` L258; `scb_core_feed` L465; `motion_tick` L485; `scb_core_tick` L526.

````c
#include "scb_core.h"
#include "board_pins.h"
#include <errno.h>
#include <limits.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned columns[8] = SCB_COLUMN_PINS;
static const unsigned address[3] = {SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2};
_Static_assert(SCB_SCAN_FRAME_US >= 8U * SCB_SCAN_SETTLE_US, "Frame shorter than row settling");
_Static_assert(SCB_SCAN_FRAME_US < SCB_SCAN_LIMIT_US, "Full-board scan must exceed 50 Hz");
_Static_assert(SCB_DEBOUNCE_SCANS >= 2U, "Require repeated stable observations");
static void motion_tick(ScbCore *c, int64_t now);

static void emit(ScbCore *c, const char *fmt, ...) {
    char out[SCB_LINE_CAPACITY];
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(out, sizeof(out) - 1U, fmt, ap);
    va_end(ap);
    if (n < 0 || (size_t)n >= sizeof(out) - 1U) return;
    out[n] = '\n'; out[n + 1] = 0;
    c->io.emit(c->io.ctx, out);
}

static void reply(ScbCore *c, const char *kind, unsigned id, const char *what) {
    emit(c, "%s %u %s", kind, id, what);
}

/* Release the magnet, disable motor drivers and clear STEP outputs. */
static bool power_off(ScbCore *c) {
    bool ok = c->io.write(c->io.ctx, SCB_PIN_MAGNET, false);
    ok = c->io.write(c->io.ctx, SCB_PIN_MOTOR_EN, true) && ok;
    ok = c->io.write(c->io.ctx, SCB_PIN_X_STEP, false) && ok;
    ok = c->io.write(c->io.ctx, SCB_PIN_Y_STEP, false) && ok;
    c->magnet = false;
    c->magnet_wanted = false;
    return ok;
}

/* Stop actuators, invalidate position and report the failure. */
void scb_core_fault(ScbCore *c, const char *reason) {
    bool interrupted = c->moving;
    unsigned id = c->move_id;
    if (!power_off(c)) reason = "GPIO";
    snprintf(c->fault, sizeof(c->fault), "%s", reason);
    c->armed = c->moving = c->origin_valid = false;
    c->tracker.initialized = false;
    c->tracker.pending_count = 0;
    if (interrupted) reply(c, "ERR", id, reason);
    if (c->snapshot_pending) reply(c, "ERR", c->snapshot_id, reason);
    c->snapshot_pending = false;
    emit(c, "FAULT %s", reason);
}

/* Write the three address bits that select one of eight sensor rows. */
static bool set_row(ScbCore *c, unsigned row) {
    for (unsigned i = 0; i < 3; ++i)
        if (!c->io.write(c->io.ctx, address[i], (row & (1U << i)) != 0)) return false;
    return true;
}

/* Initialize safe outputs, sensor polarity, debounce and move-tracking state. */
bool scb_core_init(ScbCore *c, ScbIo io, int64_t now) {
    if (!c || !io.write || !io.read || !io.pulse || !io.show_leds || !io.emit) return false;
    memset(c, 0, sizeof(*c)); c->io = io; c->active_low = SCB_SENSOR_ACTIVE_LOW != 0;
    /* Must be the first outputs written: motor disable and magnet OFF. */
    if (!io.write(io.ctx, SCB_PIN_MOTOR_EN, true) ||
        !io.write(io.ctx, SCB_PIN_MAGNET, false) ||
        !io.write(io.ctx, SCB_PIN_X_STEP, false) ||
        !io.write(io.ctx, SCB_PIN_Y_STEP, false)) return false;
    scb_led_grid_init(&c->leds);
    c->leds.first_row_is_rank_eight = SCB_LED_REVERSE_ROWS;
    c->leds.first_column_is_file_h = SCB_LED_REVERSE_COLUMNS;
    scb_move_tracker_initialize(&c->tracker);
    if (scb_debouncer_initialize(&c->debounce, SCB_DEBOUNCE_SCANS) < 0 ||
        !set_row(c, 0)) return false;
    c->row_ready_at = now + SCB_SCAN_SETTLE_US;
    c->frame_started_at = now;
    if (!io.show_leds(io.ctx, &c->leds)) return false;
    emit(c, "HELLO SCB_MASTER_PCB_V3_S3 1");
    return true;
}

/* Pack 64 logical occupied flags into a mask: bit0=a1, bit63=h8. */
static uint64_t occupancy_bits(const bool map[64]) {
    uint64_t bits = 0;
    for (unsigned i = 0; i < 64; ++i) if (map[i]) bits |= UINT64_C(1) << i;
    return bits;
}

/* Send a stable BOARD or a complete pre-debounce RAW occupancy mask. */
static void board_report(ScbCore *c, bool raw) {
    uint64_t bits = occupancy_bits(raw ? c->raw_frame : c->stable);
    emit(c, "%s %016llX", raw ? "RAW" : "BOARD", (unsigned long long)bits);
    if (!raw) {
        /* Include vacated rows, including removal of the last magnet. Keep rows
         * pending through coalescing so a later change cannot hide the update.
         */
        uint64_t relevant = bits | (bits ^ c->sensor_reported_bits);
        c->sensor_reported_bits = bits;
        for (unsigned row = 0; row < 8; ++row) {
            unsigned rank = SCB_SENSOR_REVERSE_ROWS ? 7U - row : row;
            if ((relevant >> (rank * 8U)) & 0xffU)
                c->sensor_trace_rows |= (uint8_t)(1U << row);
        }
        c->sensor_trace_pending = c->sensor_trace_rows != 0;
    }
}

/* Report one captured row; do not mix a partial new scan with a completed frame. */
static void sensor_row_report(ScbCore *c, const char *kind, unsigned row,
                              uint8_t captured, uint64_t bits, unsigned frame) {
    char inputs[9];
    for (unsigned col = 0; col < 8; ++col)
        inputs[col] = (captured & (1U << col)) ? '1' : '0';
    inputs[8] = '\0';
    emit(c, "%s frame=%u mux=%u%u%u A0=%u:%u A1=%u:%u A2=%u:%u inputs=%s occupy=%016llX polarity=%s",
         kind, frame, (row >> 2) & 1U, (row >> 1) & 1U, row & 1U,
         address[0], row & 1U, address[1], (row >> 1) & 1U,
         address[2], (row >> 2) & 1U, inputs, (unsigned long long)bits,
         c->active_low ? "LOW" : "HIGH");
}

/* Report captured MUX/input data from the accepted frame; limit automatic traces. */
static void sensor_trace(ScbCore *c, int64_t now, bool force) {
    if (!c->board_ready) return;
    /* Explicit SCAN includes empty rows: all eight MUX/input combinations. */
    if (force) c->sensor_trace_rows = 0xffU;
    if (!c->sensor_trace_rows) return;
    if (!force && c->sensor_trace_at &&
        now - c->sensor_trace_at < SCB_SENSOR_TRACE_INTERVAL_US) return;
    uint64_t bits = occupancy_bits(c->stable);
    for (unsigned row = 0; row < 8; ++row) {
        if (!(c->sensor_trace_rows & (1U << row))) continue;
        /* These inputs were captured for this MUX address in the same accepted
           frame as occupy, not re-read after the scanner changed address. */
        sensor_row_report(c, "SENSOR", row, c->stable_inputs[row], bits, c->stable_frame);
    }
    c->sensor_trace_pending = false;
    c->sensor_trace_rows = 0;
    c->sensor_trace_at = now;
}

/* Read one settled row; after eight rows, debounce and report the complete board. */
static void scan_tick(ScbCore *c, int64_t now) {
    if (now < c->row_ready_at) return;
    uint8_t inputs = 0;
    for (unsigned col = 0; col < 8; ++col) {
        bool high = c->io.read(c->io.ctx, columns[col]);
        if (high) inputs |= (uint8_t)(1U << col);
        unsigned rank = SCB_SENSOR_REVERSE_ROWS ? 7U - c->row : c->row;
        unsigned file = SCB_SENSOR_REVERSE_COLUMNS ? 7U - col : col;
        c->sampled[rank * 8U + file] = c->active_low ? !high : high;
    }
    c->sampled_inputs[c->row] = inputs;
    if (++c->row == 8) {
        c->row = 0;
        if (c->scan_frames) {
            int64_t gap = now - c->last_frame_at;
            c->frame_us = (unsigned)(gap > UINT_MAX ? UINT_MAX : gap);
            if (c->frame_us > c->max_frame_us) c->max_frame_us = c->frame_us;
            if (gap >= SCB_SCAN_LIMIT_US) ++c->scan_misses;
        }
        c->last_frame_at = now;
        ++c->scan_frames;
        memcpy(c->raw_frame, c->sampled, sizeof(c->raw_frame));
        memcpy(c->raw_inputs, c->sampled_inputs, sizeof(c->raw_inputs));
        if (!c->debounce.has_candidate ||
            memcmp(c->sampled, c->debounce.candidate, sizeof(c->sampled)))
            c->debounce_started_at = now;
        if (scb_debouncer_update(&c->debounce, c->sampled, c->stable) > 0) {
            c->debounce_us = (unsigned)(now - c->debounce_started_at);
            c->board_ready = true;
            memcpy(c->stable_inputs, c->sampled_inputs, sizeof(c->stable_inputs));
            c->stable_frame = c->scan_frames;
            board_report(c, false);
            /* During commanded robot travel, occupancy is telemetry, not a human move. */
            if (!c->moving && !c->ignore_frames) {
                ScbBoardEvent ev;
                if (scb_move_tracker_process(&c->tracker, c->stable, &ev) == 0)
                    emit(c, "EVENT %s", ev.message);
            }
        } else if (c->board_ready &&
                   c->debounce.candidate_count >= SCB_DEBOUNCE_SCANS &&
                   !memcmp(c->sampled, c->stable, sizeof(c->stable))) {
            /* An unchanged confirmed board is still a newly observed frame.
             * Refresh diagnostics without emitting duplicate moves or BOARD events.
             */
            memcpy(c->stable_inputs, c->sampled_inputs, sizeof(c->stable_inputs));
            c->stable_frame = c->scan_frames;
        }
        if (!c->moving && c->ignore_frames) {
            --c->ignore_frames;
            scb_move_tracker_initialize(&c->tracker);
            if (c->board_ready) {
                ScbBoardEvent ev;
                scb_move_tracker_process(&c->tracker, c->stable, &ev);
            }
        }
        /* A correlated snapshot must contain stable observations taken AFTER
           its request, including when occupancy did not change after motion. */
        if (c->snapshot_pending && !c->moving && !c->fault[0] &&
            !c->ignore_frames &&
            c->scan_frames - c->snapshot_after >= SCB_DEBOUNCE_SCANS + 1U &&
            c->board_ready && c->debounce.candidate_count >= SCB_DEBOUNCE_SCANS &&
            !memcmp(c->sampled, c->stable, sizeof(c->stable))) {
            emit(c, "SNAPSHOT %u occupy=%016llX frame=%u fault=NONE", c->snapshot_id,
                 (unsigned long long)occupancy_bits(c->stable), c->scan_frames);
            c->snapshot_pending = false;
        }
        sensor_trace(c, now, false);
    }
    if (!set_row(c, c->row)) { scb_core_fault(c, "GPIO"); return; }
    if (c->row == 0) {
        int64_t next = c->frame_started_at + SCB_SCAN_FRAME_US;
        /* A delayed task never fabricates catch-up frames. */
        c->frame_started_at = next > now ? next : now;
        c->row_ready_at = c->frame_started_at + SCB_SCAN_SETTLE_US;
    } else c->row_ready_at = now + SCB_SCAN_SETTLE_US;
}

static bool integer(const char *s, long lo, long hi, long *v) {
    if (!s || !*s || *s == '+' || *s == ' ') return false;
    char *end; errno = 0; long n = strtol(s, &end, 10);
    if (errno || *end || n < lo || n > hi) return false;
    *v = n; return true;
}

/* Reject actuator commands unless armed, heartbeat-current and idle. */
static bool require_armed(ScbCore *c, unsigned id, int64_t now) {
    if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return false; }
    if (!c->armed || now - c->last_ping >= SCB_LINK_TIMEOUT_US) {
        reply(c, "ERR", id, "NOT_ARMED"); return false;
    }
    if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return false; }
    return true;
}

/* Set a pulse-control target and select whether the magnet carries a piece. */
static void begin_motion(ScbCore *c, unsigned id, int x, int y, bool carry, int64_t now) {
    bool was_on = c->magnet;
    c->target_x = x; c->target_y = y; c->move_id = id;
    c->magnet_wanted = carry; c->moving = true; c->move_started = now;
    c->next_step_at = now + (carry ? SCB_MAGNET_SETTLE_US : 1000);
    if (!c->io.write(c->io.ctx, SCB_PIN_MAGNET, carry) ||
        !c->io.write(c->io.ctx, SCB_PIN_MOTOR_EN, false)) {
        scb_core_fault(c, "GPIO"); return;
    }
    c->magnet = carry;
    if (carry && !was_on) c->magnet_started = now;
    reply(c, "ACK", id, "MOTION");
}

/* Dispatch complete commands to status, sensing, LED, motion and stop handlers. */
static void command(ScbCore *c, char *line, int64_t now) {
    char *args[7]; unsigned n = 0, id = 0; char *save = NULL;
    for (char *t = strtok_r(line, " \t\r", &save); t; t = strtok_r(NULL, " \t\r", &save)) {
        if (n == 7) { reply(c, "ERR", 0, "ARGS"); return; }
        args[n++] = t;
    }
    if (!n) return;
    if (args[0][0] == '@') {
        long number;
        if (!integer(args[0] + 1, 0, INT_MAX, &number)) { reply(c, "ERR", 0, "ID"); return; }
        id = (unsigned)number;
        for (unsigned i = 1; i < n; ++i) args[i - 1] = args[i];
        if (!--n) { reply(c, "ERR", id, "ARGS"); return; }
    }
    const char *cmd = args[0];
    if (!strcmp(cmd, "PING") && n == 1) {
        c->last_ping = now; reply(c, "ACK", id, "PING"); return;
    }
    if (!strcmp(cmd, "CLEAR_FAULT") && n == 1) {
        /* This resets the latch only; it never arms or moves the mechanism. */
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = c->origin_valid = false;
        c->fault[0] = '\0';
        reply(c, "ACK", id, cmd); return;
    }
    if ((!strcmp(cmd, "STOP") || !strcmp(cmd, "DISARM")) && n == 1) {
        bool busy = c->moving; unsigned old = c->move_id;
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = c->moving = c->origin_valid = false;
        c->tracker.initialized = false; c->tracker.pending_count = 0;
        if (busy) reply(c, "ERR", old, "STOPPED");
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "IDLE") && n == 1) {
        /* End a successfully completed command without erasing calibration. */
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); reply(c, "ERR", id, "GPIO"); return; }
        c->armed = false;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "STATUS") && n == 1) {
        emit(c, "STATUS %u armed=%u moving=%u magnet=%u origin=%u steps=%u polarity=%s fault=%s", id,
             c->armed, c->moving, c->magnet, c->origin_valid, c->steps_per_tile,
             c->active_low ? "LOW" : "HIGH", c->fault[0] ? c->fault : "NONE");
        return;
    }
    if (!strcmp(cmd, "SNAPSHOT") && n == 1) {
        if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return; }
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (!c->board_ready) { reply(c, "ERR", id, "NOT_READY"); return; }
        c->snapshot_pending = true; c->snapshot_id = id;
        c->snapshot_after = c->scan_frames; return;
    }
    if (!strcmp(cmd, "INPUTS") && n == 1) {
        char levels[9];
        for (unsigned col = 0; col < 8; ++col)
            levels[col] = c->io.read(c->io.ctx, columns[col]) ? '1' : '0';
        levels[8] = '\0';
        /* Instantaneous pin levels in DIG_OUT1..8 order, not a board scan. */
        emit(c, "STATUS %u inputs=%s", id, levels);
        return;
    }
    if (!strcmp(cmd, "TIMING") && n == 1) {
        emit(c, "TIMING %u frames=%u frame_us=%u max_us=%u misses=%u debounce_us=%u", id,
             c->scan_frames, c->frame_us, c->max_frame_us, c->scan_misses, c->debounce_us);
        return;
    }
    if (!strcmp(cmd, "PLATFORM") && n == 1) {
        ScbPlatformStats s;
        if (!c->io.stats || !c->io.stats(c->io.ctx, &s)) {
            reply(c, "ERR", id, "UNAVAILABLE"); return;
        }
        emit(c, "PLATFORM %u led_us=%u max_us=%u late=%u failed=%u heap=%u min_heap=%u", id,
             s.led_last_us, s.led_max_us, s.led_late, s.led_failed, s.heap_free, s.heap_min);
        return;
    }
    if ((!strcmp(cmd, "SCAN") && n == 1) ||
        (!strcmp(cmd, "RAW") && (n == 1 || (n == 2 && !strcmp(args[1], "TRACE"))))) {
        bool raw = !strcmp(cmd, "RAW");
        if (raw ? !c->scan_frames : !c->board_ready) {
            reply(c, "ERR", id, "NOT_READY"); return;
        }
        board_report(c, raw);
        if (raw && n == 2) {
            uint64_t bits = occupancy_bits(c->raw_frame);
            for (unsigned row = 0; row < 8; ++row)
                sensor_row_report(c, "SENSOR_RAW", row, c->raw_inputs[row], bits, c->scan_frames);
        } else if (!raw) sensor_trace(c, now, true);
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "ARM") && n == 1) {
        if (c->fault[0]) { reply(c, "ERR", id, "FAULT_LATCHED"); return; }
        if (now - c->last_ping >= SCB_LINK_TIMEOUT_US || c->last_ping == 0) {
            reply(c, "ERR", id, "PING_REQUIRED"); return;
        }
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        c->armed = true; reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "HOME") && n == 1) {
        reply(c, "ERR", id, "NO_HOME_SWITCHES"); return;
    }
    if (!strcmp(cmd, "SET_STEPS") && n == 2) {
        long steps;
        if (!integer(args[1], 1, SCB_MAX_STEPS_PER_TILE, &steps)) goto bad_args;
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        c->steps_per_tile = (unsigned)steps; c->origin_valid = false;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "POLARITY") && n == 2) {
        if (c->moving || c->snapshot_pending) { reply(c, "ERR", id, "BUSY"); return; }
        if (strcmp(args[1], "LOW") && strcmp(args[1], "HIGH")) goto bad_args;
        c->active_low = !strcmp(args[1], "LOW");
        scb_debouncer_initialize(&c->debounce, SCB_DEBOUNCE_SCANS);
        scb_move_tracker_initialize(&c->tracker); c->board_ready = false; c->row = 0;
        c->sensor_trace_pending = false; c->sensor_trace_at = 0;
        c->sensor_trace_rows = 0; c->sensor_reported_bits = 0;
        if (!set_row(c, 0)) { scb_core_fault(c, "GPIO"); return; }
        c->row_ready_at = now + SCB_SCAN_SETTLE_US;
        c->frame_started_at = now;
        c->scan_frames = c->frame_us = c->max_frame_us = c->scan_misses = c->debounce_us = 0;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "ORIGIN") && n == 2) {
        int sq = scb_square_index(args[1]);
        if (sq < 0) goto bad_args;
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        if (!c->steps_per_tile) { reply(c, "ERR", id, "CALIBRATE_FIRST"); return; }
        c->x = (sq % 8) * (int)c->steps_per_tile;
        c->y = (sq / 8) * (int)c->steps_per_tile;
        c->origin_valid = true; reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "MAGNET") && n == 2) {
        if (strcmp(args[1], "ON") && strcmp(args[1], "OFF")) goto bad_args;
        bool on = !strcmp(args[1], "ON");
        if (c->moving) { reply(c, "ERR", id, "BUSY"); return; }
        if (on && !require_armed(c, id, now)) return;
        if (!c->io.write(c->io.ctx, SCB_PIN_MAGNET, on)) { scb_core_fault(c, "GPIO"); return; }
        if (on && !c->magnet) c->magnet_started = now;
        c->magnet = on;
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "LED_CLEAR") && n == 1) {
        scb_led_clear(&c->leds);
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "GUIDE") && n == 2) {
        if (strlen(args[1]) != 16) goto bad_args;
        for (unsigned i = 0; i < 16; ++i)
            if (!strchr("0123456789abcdefABCDEF", args[1][i])) goto bad_args;
        char *end; errno = 0;
        unsigned long long mask = strtoull(args[1], &end, 16);
        if (errno || *end) goto bad_args;
        scb_led_clear(&c->leds);
        for (unsigned i = 0; i < 64; ++i)
            if (mask & (1ULL << i)) scb_led_set_square(&c->leds, i, (ScbRgb){0, 20, 0});
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "LED") && n == 5) {
        int sq = scb_square_index(args[1]); long r, g, b;
        if (sq < 0 || !integer(args[2], 0, 255, &r) || !integer(args[3], 0, 255, &g) ||
            !integer(args[4], 0, 255, &b)) goto bad_args;
        if (r > SCB_LED_CHANNEL_LIMIT) r = SCB_LED_CHANNEL_LIMIT;
        if (g > SCB_LED_CHANNEL_LIMIT) g = SCB_LED_CHANNEL_LIMIT;
        if (b > SCB_LED_CHANNEL_LIMIT) b = SCB_LED_CHANNEL_LIMIT;
        scb_led_set_square(&c->leds, (unsigned)sq, (ScbRgb){(uint8_t)r, (uint8_t)g, (uint8_t)b});
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if (!strcmp(cmd, "MARK") && n == 4) {
        int from = scb_square_index(args[1]), to = scb_square_index(args[2]);
        if (from < 0 || to < 0 || (strcmp(args[3], "LEGAL") && strcmp(args[3], "ILLEGAL"))) goto bad_args;
        scb_led_mark_move(&c->leds, (unsigned)from, (unsigned)to, !strcmp(args[3], "LEGAL"));
        if (!c->io.show_leds(c->io.ctx, &c->leds)) { reply(c, "ERR", id, "LED"); return; }
        reply(c, "ACK", id, cmd); return;
    }
    if ((!strcmp(cmd, "GOTO") && n == 2) || (!strcmp(cmd, "MOVE") && n == 3)) {
        bool carry = !strcmp(cmd, "MOVE");
        int from = carry ? scb_square_index(args[1]) : 0;
        int to = scb_square_index(args[carry ? 2 : 1]);
        if (from < 0 || to < 0) goto bad_args;
        if (!require_armed(c, id, now)) return;
        if (!c->steps_per_tile || !c->origin_valid) { reply(c, "ERR", id, "REFERENCE_REQUIRED"); return; }
        if (carry && (c->x != (from % 8) * (int)c->steps_per_tile ||
                      c->y != (from / 8) * (int)c->steps_per_tile)) {
            reply(c, "ERR", id, "SOURCE_NOT_ALIGNED"); return;
        }
        begin_motion(c, id, (to % 8) * (int)c->steps_per_tile,
                     (to / 8) * (int)c->steps_per_tile, carry, now); return;
    }
    if (!strcmp(cmd, "JOG") && n == 3) {
        long steps;
        if ((strcmp(args[1], "X") && strcmp(args[1], "Y")) ||
            !integer(args[2], -SCB_MAX_JOG_STEPS, SCB_MAX_JOG_STEPS, &steps) || !steps) goto bad_args;
        if (!require_armed(c, id, now)) return;
        /* Relative bench calibration. No absolute reference survives a JOG. */
        c->origin_valid = false; c->x = c->y = 0;
        begin_motion(c, id, !strcmp(args[1], "X") ? (int)steps : 0,
                     !strcmp(args[1], "Y") ? (int)steps : 0, false, now); return;
    }
bad_args:
    reply(c, "ERR", id, "COMMAND_OR_ARGS");
}

/* Assemble UART bytes into command lines; discard malformed or overlong lines. */
void scb_core_feed(ScbCore *c, const void *bytes, size_t len, int64_t now) {
    /* A late PING must not conceal an already-expired motion watchdog. */
    motion_tick(c, now);
    const unsigned char *p = bytes;
    for (size_t i = 0; i < len; ++i) {
        unsigned char ch = p[i];
        if (ch == '\n') {
            if (c->discard_line) reply(c, "ERR", 0, "LINE_DROPPED");
            else { c->input[c->input_len] = 0; command(c, c->input, now); }
            c->input_len = 0; c->discard_line = false;
        } else if (!c->discard_line) {
            if ((ch < 32 && ch != '\t' && ch != '\r') || ch > 126 ||
                c->input_len >= sizeof(c->input) - 1U) {
                c->discard_line = true; c->input_len = 0;
            } else c->input[c->input_len++] = (char)ch;
        }
    }
}

/* Check watchdogs and advance X-then-Y pulses; DONE confirms pulses, not piece transport. */
static void motion_tick(ScbCore *c, int64_t now) {
    if ((c->armed || c->moving || c->magnet) && now - c->last_ping >= SCB_LINK_TIMEOUT_US) {
        scb_core_fault(c, "LINK_TIMEOUT"); return;
    }
    if (c->magnet && now - c->magnet_started >= SCB_MAGNET_MAX_US) {
        scb_core_fault(c, "MAGNET_TIMEOUT"); return;
    }
    if (!c->moving) return;
    if (now - c->move_started >= SCB_MOVE_TIMEOUT_US) {
        scb_core_fault(c, "MOTION_TIMEOUT"); return;
    }
    if (now < c->next_step_at) return;
    if (c->x == c->target_x && c->y == c->target_y) {
        if (!power_off(c)) { scb_core_fault(c, "GPIO"); return; }
        c->moving = false;
        c->ignore_frames = SCB_DEBOUNCE_SCANS + 1;
        scb_move_tracker_initialize(&c->tracker);
        /* Re-establish tracker baseline even if occupancy has not changed. */
        if (c->board_ready) {
            ScbBoardEvent ev;
            scb_move_tracker_process(&c->tracker, c->stable, &ev);
        }
        reply(c, "DONE", c->move_id, "MOTION");
        if (c->board_ready) board_report(c, false);
        return;
    }
    bool x_axis = c->x != c->target_x;
    int *pos = x_axis ? &c->x : &c->y;
    int target = x_axis ? c->target_x : c->target_y;
    bool positive = target > *pos;
    bool direction = positive != (x_axis ? SCB_INVERT_X_DIR : SCB_INVERT_Y_DIR);
    if (!c->io.write(c->io.ctx, x_axis ? SCB_PIN_X_DIR : SCB_PIN_Y_DIR, direction) ||
        !c->io.pulse(c->io.ctx, x_axis ? SCB_PIN_X_STEP : SCB_PIN_Y_STEP)) {
        scb_core_fault(c, "GPIO"); return;
    }
    *pos += positive ? 1 : -1;
    /* No catch-up pulse burst after scheduling delays. */
    c->next_step_at = now + SCB_STEP_INTERVAL_US;
}

/* Advance motion/watchdogs and scanning once per control-task tick. */
void scb_core_tick(ScbCore *c, int64_t now) {
    motion_tick(c, now);
    scan_tick(c, now);
}
````

## S08 — esp32/main/app_main.c

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–253**. SHA-256: `a7d094a79d01b03e61bbeaa9de722d0392ea4370ed26bd3545f445ff833017f2`.

Definitions (original line numbers): `write_pin` L54; `read_pin` L59; `pulse_pin` L64; `transmit_leds` L73; `show_leds` L96; `read_stats` L103; `led_writer` L113; `emit_frame` L134; `serial_writer` L144; `configure_gpio` L162; `control_task` L206; `app_main` L228.

````c
#include "board_pins.h"
#include "scb_core.h"
#include "driver/gpio.h"
#include "driver/rmt_tx.h"
#include "driver/rmt_encoder.h"
#include "scb_transport.h"
#include "esp_log.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "esp_heap_caps.h"
#include "soc/soc_caps.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include <string.h>

#if !CONFIG_IDF_TARGET_ESP32S3
#error "This firmware targets SCB Master PCB V3 bare ESP32-S3."
#endif
_Static_assert(SOC_CPU_CORES_NUM == 2, "ESP32-S3 has two CPU cores");
#if CONFIG_FREERTOS_UNICORE || CONFIG_SPIRAM
#error "PCB V3 requires the configured dual-core S3 without PSRAM (GPIO33..38 are actuators)."
#endif
_Static_assert(SCB_PIN_UART_TX == 17 && SCB_PIN_UART_RX == 18, "J6 UART pins from schematic");
#define SCB_CHECK_OUTPUT(pin) \
    _Static_assert(GPIO_IS_VALID_OUTPUT_GPIO(pin), "Invalid S3 output GPIO: " #pin); \
    _Static_assert((pin) != 19 && (pin) != 20 && !((pin) >= 26 && (pin) <= 32), \
                   "Output overlaps native USB or external Flash: " #pin)
SCB_CHECK_OUTPUT(SCB_PIN_LED);
SCB_CHECK_OUTPUT(SCB_PIN_ROW_A0);
SCB_CHECK_OUTPUT(SCB_PIN_ROW_A1);
SCB_CHECK_OUTPUT(SCB_PIN_ROW_A2);
SCB_CHECK_OUTPUT(SCB_PIN_MAGNET);
SCB_CHECK_OUTPUT(SCB_PIN_MOTOR_EN);
SCB_CHECK_OUTPUT(SCB_PIN_X_STEP);
SCB_CHECK_OUTPUT(SCB_PIN_X_DIR);
SCB_CHECK_OUTPUT(SCB_PIN_Y_STEP);
SCB_CHECK_OUTPUT(SCB_PIN_Y_DIR);
#undef SCB_CHECK_OUTPUT

static ScbCore core;
static QueueHandle_t tx_queue;
static QueueHandle_t led_queue;
static portMUX_TYPE stats_lock = portMUX_INITIALIZER_UNLOCKED;
static ScbPlatformStats platform_stats;
typedef struct {
    ScbLedGrid grid;
    int64_t queued_at;
} LedFrame;
static rmt_channel_handle_t led_channel;
static rmt_encoder_handle_t led_encoder;
static rmt_symbol_word_t symbols[SCB_LED_COUNT * 24U + 1U];

static bool write_pin(void *ctx, unsigned pin, bool high) {
    (void)ctx;
    return gpio_set_level((gpio_num_t)pin, high) == ESP_OK;
}
/* Read one sensor input; the core chooses which MUX row is active. */
static bool read_pin(void *ctx, unsigned pin) {
    (void)ctx;
    return gpio_get_level((gpio_num_t)pin) != 0;
}
/* Send one STEP pulse to the selected motor driver. */
static bool pulse_pin(void *ctx, unsigned pin) {
    (void)ctx;
    /* A4988 DIR setup margin, then independent X_STEP or Y_STEP. */
    esp_rom_delay_us(SCB_STEP_HIGH_US);
    if (gpio_set_level((gpio_num_t)pin, 1) != ESP_OK) return false;
    esp_rom_delay_us(SCB_STEP_HIGH_US);
    return gpio_set_level((gpio_num_t)pin, 0) == ESP_OK;
}
/* Encode the pixel buffer as GRB pulses and transmit it through RMT. */
static bool transmit_leds(const ScbLedGrid *grid) {
    size_t n = 0;
    for (unsigned i = 0; i < SCB_LED_COUNT; ++i) {
        const uint8_t bytes[] = {grid->pixels[i].green, grid->pixels[i].red, grid->pixels[i].blue};
        for (unsigned ch = 0; ch < 3; ++ch) {
            for (int bit = 7; bit >= 0; --bit) {
                bool one = (bytes[ch] & (1U << bit)) != 0;
                symbols[n++] = (rmt_symbol_word_t){
                    .level0 = 1, .duration0 = one ? 9 : 3,
                    .level1 = 0, .duration1 = one ? 3 : 9,
                };
            }
        }
    }
    /* 10 MHz ticks: at least 300 us LOW reset at the end of every frame. */
    symbols[n++] = (rmt_symbol_word_t){.level0 = 0, .duration0 = 1500,
                                           .level1 = 0, .duration1 = 1500};
    const rmt_transmit_config_t config = {.loop_count = 0};
    if (rmt_transmit(led_channel, led_encoder, symbols, n * sizeof(symbols[0]), &config) != ESP_OK)
        return false;
    return rmt_tx_wait_all_done(led_channel, 20) == ESP_OK;
}
/* Queue the latest LED state without blocking sensor scanning. */
static bool show_leds(void *ctx, const ScbLedGrid *grid) {
    (void)ctx;
    LedFrame frame = {.grid = *grid, .queued_at = esp_timer_get_time()};
    /* Copy the pixels: the control task may immediately update its own grid. */
    return xQueueOverwrite(led_queue, &frame) == pdTRUE;
}
/* Read LED completion statistics and available internal heap. */
static bool read_stats(void *ctx, ScbPlatformStats *out) {
    (void)ctx;
    portENTER_CRITICAL(&stats_lock);
    *out = platform_stats;
    portEXIT_CRITICAL(&stats_lock);
    out->heap_free = heap_caps_get_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    out->heap_min = heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    return true;
}
/* Run queued LED transfers and record completion time or failure. */
static void led_writer(void *unused) {
    (void)unused;
    LedFrame frame;
    for (;;) {
        if (xQueueReceive(led_queue, &frame, portMAX_DELAY) != pdTRUE) continue;
        bool ok = transmit_leds(&frame.grid);
        unsigned elapsed = (unsigned)(esp_timer_get_time() - frame.queued_at);
        portENTER_CRITICAL(&stats_lock);
        platform_stats.led_last_us = elapsed;
        if (elapsed > platform_stats.led_max_us) platform_stats.led_max_us = elapsed;
        if (elapsed >= SCB_FEEDBACK_LIMIT_US) ++platform_stats.led_late;
        if (!ok) ++platform_stats.led_failed;
        portEXIT_CRITICAL(&stats_lock);
        if (!ok) {
            /* Quiesce the channel before reusing the in-flight symbol buffer. */
            ESP_ERROR_CHECK(rmt_disable(led_channel));
            ESP_ERROR_CHECK(rmt_enable(led_channel));
        }
    }
}
/* Queue one complete protocol line for the UART worker. */
static void emit_frame(void *ctx, const char *line) {
    (void)ctx;
    char frame[SCB_LINE_CAPACITY] = {0};
    size_t n = strlen(line);
    if (n >= sizeof(frame)) return;
    memcpy(frame, line, n);
    /* Dropping a complete frame under backpressure never splices two lines. */
    (void)xQueueSend(tx_queue, frame, 0);
}
/* Send queued reply/event lines through the selected native USB or J6 UART transport. */
static void serial_writer(void *unused) {
    (void)unused;
    char frame[SCB_LINE_CAPACITY];
    for (;;) {
        if (xQueueReceive(tx_queue, frame, portMAX_DELAY) != pdTRUE) continue;
        size_t sent = 0, length = strlen(frame);
        while (sent < length) {
            int n = scb_transport_write(frame + sent, length - sent, pdMS_TO_TICKS(20));
            if (n > 0) sent += (size_t)n;
            else {
                /* Delimit an incomplete frame; host must time out and reconnect. */
                (void)scb_transport_write("\n", 1, 0);
                break;
            }
        }
    }
}
/* Set sensor pins as inputs and control pins as outputs; start actuators off. */
static void configure_gpio(void) {
    const unsigned outs[] = {SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2,
        SCB_PIN_X_STEP, SCB_PIN_X_DIR, SCB_PIN_Y_STEP, SCB_PIN_Y_DIR,
        SCB_PIN_MOTOR_EN, SCB_PIN_MAGNET};
    uint64_t output_mask = 0, input_mask = 0;
    for (unsigned i = 0; i < sizeof(outs) / sizeof(outs[0]); ++i) {
        output_mask |= UINT64_C(1) << outs[i];
        ESP_ERROR_CHECK(gpio_set_level((gpio_num_t)outs[i], outs[i] == SCB_PIN_MOTOR_EN));
    }
    const unsigned inputs[] = SCB_COLUMN_PINS;
    for (unsigned i = 0; i < 8; ++i) input_mask |= UINT64_C(1) << inputs[i];
    const gpio_config_t out_config = {.pin_bit_mask = output_mask, .mode = GPIO_MODE_OUTPUT};
    configASSERT((input_mask & output_mask) == 0);
    configASSERT((input_mask & ((1ULL << SCB_PIN_LED) |
        (1ULL << SCB_PIN_UART_TX) | (1ULL << SCB_PIN_UART_RX) | (1ULL << SCB_PIN_USB_DM) |
        (1ULL << SCB_PIN_USB_DP))) == 0);
    const gpio_config_t in_config = {
        .pin_bit_mask = input_mask,
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&out_config));
    /* Sensor columns only observe the sensor PCB's externally pulled-up outputs.
     * HIGH is a measured input, not a request for this MCU to drive HIGH.
     */
    ESP_ERROR_CHECK(gpio_config(&in_config));

    /* PCB probe test: GPIO46 (QFN pad 52, D6 anode in V3) stays HIGH after app startup.
     * Its reset/boot strapping level is not controlled by this code.
     */
    _Static_assert(GPIO_IS_VALID_OUTPUT_GPIO(SCB_PIN_PCB_TEST), "GPIO46 must support output on this chip");
    const gpio_config_t probe_config = {
        .pin_bit_mask = UINT64_C(1) << SCB_PIN_PCB_TEST,
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_set_level((gpio_num_t)SCB_PIN_PCB_TEST, 1));
    ESP_ERROR_CHECK(gpio_config(&probe_config));
}
/* Every 1 ms, advance the core and pass incoming UART bytes to its parser. */
static void control_task(void *unused) {
    (void)unused;
    TickType_t wake = xTaskGetTickCount();
    unsigned led_failures = 0;
    for (;;) {
        uint8_t buf[64];
        portENTER_CRITICAL(&stats_lock);
        unsigned failures = platform_stats.led_failed;
        portEXIT_CRITICAL(&stats_lock);
        if (failures != led_failures) {
            led_failures = failures;
            /* Only this task owns ScbCore and controls motor shutdown. */
            scb_core_fault(&core, "LED_OUTPUT");
        }
        scb_core_tick(&core, esp_timer_get_time());
        int n = scb_transport_read(buf, sizeof(buf));
        if (n > 0) scb_core_feed(&core, buf, (size_t)n, esp_timer_get_time());
        /* Absolute scheduling avoids adding work time to every 1 ms delay. */
        xTaskDelayUntil(&wake, pdMS_TO_TICKS(SCB_CONTROL_TICK_MS));
    }
}
/* Firmware entry: initialize GPIO, UART, RMT, core state and worker tasks. */
void app_main(void) {
    configure_gpio();
    esp_log_level_set("*", ESP_LOG_NONE); /* Do not mix logs into the application protocol. */
    ESP_ERROR_CHECK(scb_transport_init());
    tx_queue = xQueueCreate(32, SCB_LINE_CAPACITY);
    led_queue = xQueueCreate(1, sizeof(LedFrame));
    configASSERT(tx_queue && led_queue);
    configASSERT(xTaskCreate(serial_writer, "scb_serial_tx", 3072, NULL, 4, NULL) == pdPASS);
    const rmt_tx_channel_config_t rmt = {.gpio_num = SCB_PIN_LED,
        .clk_src = RMT_CLK_SRC_DEFAULT, .resolution_hz = 10000000,
        .mem_block_symbols = 2 * SOC_RMT_MEM_WORDS_PER_CHANNEL,
        .trans_queue_depth = 1, .flags.with_dma = false};
    ESP_ERROR_CHECK(rmt_new_tx_channel(&rmt, &led_channel));
    const rmt_copy_encoder_config_t encoder = {};
    ESP_ERROR_CHECK(rmt_new_copy_encoder(&encoder, &led_encoder));
    ESP_ERROR_CHECK(rmt_enable(led_channel));
    configASSERT(xTaskCreate(led_writer, "scb_led", 3072, NULL, 3, NULL) == pdPASS);
    ScbIo io = {.write = write_pin, .read = read_pin, .pulse = pulse_pin,
        .show_leds = show_leds, .emit = emit_frame, .stats = read_stats};
    if (!scb_core_init(&core, io, esp_timer_get_time())) {
        scb_core_fault(&core, "INIT");
        for (;;) vTaskDelay(pdMS_TO_TICKS(1000));
    }
    /* Single-owner control runs on S3 core 1; workers never mutate ScbCore. */
    configASSERT(xTaskCreatePinnedToCore(control_task, "scb_control", 8192, NULL, 10, NULL, 1) == pdPASS);
}
````

## S09 — esp32/main/CMakeLists.txt

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–6**. SHA-256: `eb8c00f959d1038230604cda09740c5e9d3fe93907ac81eb9e5e06aac21f8f45`.

````cmake
idf_component_register(
    SRCS "app_main.c" "scb_core.c"
    INCLUDE_DIRS "."
    REQUIRES board_logic motor_control scb_transport esp_driver_gpio esp_driver_rmt esp_timer
)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
````

## S10 — esp32/CMakeLists.txt

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–21**. SHA-256: `4743e414c45d807c903ffffa6cecea909cdea31f0112433a1e6c61408af7e946`.

````cmake
cmake_minimum_required(VERSION 3.16)
set(IDF_TARGET "esp32s3" CACHE STRING "SCB Master PCB V3, bare ESP32-S3")
set(EXTRA_COMPONENT_DIRS "${CMAKE_CURRENT_LIST_DIR}/main")
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
set(COMPONENTS main)
project(scb_master_pcb_v3)
if(NOT IDF_TARGET STREQUAL "esp32s3")
    message(FATAL_ERROR "Use a NEW build directory targeting esp32s3 for SCB Master PCB V3")
endif()
if("${IDF_VERSION_MAJOR}.${IDF_VERSION_MINOR}.${IDF_VERSION_PATCH}" VERSION_LESS "5.5.3")
    message(FATAL_ERROR "Use ESP-IDF 5.5.3 or newer; this project is validated with 5.5.3")
endif()
idf_build_get_property(scb_elf EXECUTABLE)
find_program(scb_size_tool NAMES xtensa-esp32s3-elf-size xtensa-esp-elf-size)
if(NOT scb_size_tool)
    message(FATAL_ERROR "Activate the ESP-IDF Xtensa toolchain before building")
endif()
add_custom_command(TARGET ${scb_elf} POST_BUILD
    COMMAND ${PYTHON} "${CMAKE_CURRENT_LIST_DIR}/scripts/ram_budget.py"
        --elf "$<TARGET_FILE:${scb_elf}>" --size-tool "${scb_size_tool}"
    VERBATIM)
````

## S11 — esp32/sdkconfig.defaults

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–15**. SHA-256: `08e07206b54e544fbf7de11d6cbe3771a13b7a211977e14655f67331e07c335a`.

````text
CONFIG_IDF_TARGET="esp32s3"
CONFIG_ESPTOOLPY_FLASHMODE_DIO=y
CONFIG_ESPTOOLPY_FLASHFREQ_40M=y
CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y
CONFIG_SPIRAM=n
CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y
CONFIG_FREERTOS_UNICORE=n
CONFIG_ESP_CONSOLE_NONE=y
CONFIG_FREERTOS_HZ=1000
CONFIG_ESP_MAIN_TASK_STACK_SIZE=8192
CONFIG_PARTITION_TABLE_CUSTOM=y
CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions.csv"
CONFIG_RMT_TX_ISR_CACHE_SAFE=y
CONFIG_RMT_ENCODER_FUNC_IN_IRAM=y
CONFIG_BOOTLOADER_LOG_LEVEL_NONE=y
````

## S12 — esp32/partitions.csv

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–4**. SHA-256: `166a0614fdfef6818b84f1dec987bbfacb4ac80f036a8a3aab5be934b9f726f4`.

````text
# Name, Type, SubType, Offset, Size
nvs, data, nvs, 0x9000, 0x6000
phy_init, data, phy, 0xf000, 0x1000
factory, app, factory, 0x10000, 2M
````

## S13 — esp32/components/scb_transport/include/scb_transport.h

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–10**. SHA-256: `da0a8bf3ef7d5680fcea7c02b317eca3f1b5bf5582ad992086a202a581d1b7d6`.

````c
#ifndef SCB_TRANSPORT_H
#define SCB_TRANSPORT_H
#include <stddef.h>
#include "esp_err.h"
#include "freertos/FreeRTOS.h"
/* One selected transport owns the protocol: no interleaved USB/UART commands. */
esp_err_t scb_transport_init(void);
int scb_transport_read(void *buffer, size_t length);
int scb_transport_write(const void *buffer, size_t length, TickType_t wait);
#endif
````

## S14 — esp32/components/scb_transport/scb_transport.c

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–43**. SHA-256: `3456bceba3b7434e33b27727eb7c501e265324ade3503573d18647d1673c0df9`.

Definitions (original line numbers): `scb_transport_init` L7; `scb_transport_read` L27; `scb_transport_write` L35.

````c
#include "scb_transport.h"
#include "board_pins.h"
#include "driver/uart.h"
#include "driver/usb_serial_jtag.h"
#include "sdkconfig.h"

esp_err_t scb_transport_init(void) {
#if CONFIG_SCB_LINK_UART
    /* GPIO17 TX / GPIO18 RX are broken out at J6. UART0 ROM pins 43/44 are unconnected. */
    const uart_config_t config = {.baud_rate = SCB_UART_BAUD,
        .data_bits = UART_DATA_8_BITS, .parity = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_1, .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT};
    esp_err_t result = uart_param_config(UART_NUM_1, &config);
    if (result != ESP_OK) return result;
    result = uart_set_pin(UART_NUM_1, SCB_PIN_UART_TX, SCB_PIN_UART_RX,
                          UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE);
    if (result != ESP_OK) return result;
    return uart_driver_install(UART_NUM_1, 2048, 2048, 0, NULL, 0);
#else
    /* J5 USB-B is connected directly to the S3 native USB pins. */
    usb_serial_jtag_driver_config_t config = {.tx_buffer_size = 2048, .rx_buffer_size = 2048};
    return usb_serial_jtag_driver_install(&config);
#endif
}

int scb_transport_read(void *buffer, size_t length) {
#if CONFIG_SCB_LINK_UART
    return uart_read_bytes(UART_NUM_1, buffer, length, 0);
#else
    return usb_serial_jtag_read_bytes(buffer, length, 0);
#endif
}

int scb_transport_write(const void *buffer, size_t length, TickType_t wait) {
#if CONFIG_SCB_LINK_UART
    (void)wait;
    return uart_write_bytes(UART_NUM_1, buffer, length);
#else
    /* Bounded wait: an unplugged host must not block the control task. */
    return usb_serial_jtag_write_bytes(buffer, length, wait);
#endif
}
````

## S15 — esp32/components/scb_transport/Kconfig.projbuild

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–10**. SHA-256: `824046aa8b05e9b10576b85807c94652853b636244d1e5a0cecfcac13d48f61e`.

````text
menu "SCB local communication"
choice SCB_LINK_TRANSPORT
    prompt "Application protocol transport"
    default SCB_LINK_USB
config SCB_LINK_USB
    bool "J5 native USB Serial/JTAG (GPIO19/20)"
config SCB_LINK_UART
    bool "J6 wired 3.3 V UART1 (TX GPIO17, RX GPIO18)"
endchoice
endmenu
````

## S16 — esp32/components/scb_transport/CMakeLists.txt

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–4**. SHA-256: `f9b97f7fbffe786d42d9a591b3d835d0039404c5e0a2e414e3bfe2854bda3b5c`.

````cmake
idf_component_register(SRCS "scb_transport.c"
    INCLUDE_DIRS "include" PRIV_INCLUDE_DIRS "../../main"
    REQUIRES esp_driver_uart esp_driver_usb_serial_jtag board_logic)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
````

## S17 — esp32/components/board_logic/include/scb/sensor_matrix.h

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–57**. SHA-256: `84fd6be1d81c14f515abfb3adda7aaec4dcaaee154f5870fac95bfd821712e92`.

````c
#ifndef SCB_SENSOR_MATRIX_H
#define SCB_SENSOR_MATRIX_H

#include <stdbool.h>
#include <stddef.h>

#define SCB_BOARD_ROWS 8U
#define SCB_BOARD_COLUMNS 8U
#define SCB_BOARD_SQUARES 64U
#define SCB_NO_SQUARE (-1)

typedef struct {
    unsigned int required_reads;
    unsigned int candidate_count;
    bool has_candidate;
    bool has_stable;
    bool candidate[SCB_BOARD_SQUARES];
    bool stable[SCB_BOARD_SQUARES];
} ScbDebouncer;

int scb_debouncer_initialize(ScbDebouncer *debouncer,
                             unsigned int required_reads);
int scb_debouncer_update(ScbDebouncer *debouncer,
                         const bool snapshot[SCB_BOARD_SQUARES],
                         bool stable_snapshot[SCB_BOARD_SQUARES]);

typedef enum {
    SCB_EVENT_READY,
    SCB_EVENT_LIFT,
    SCB_EVENT_PLACE,
    SCB_EVENT_MOVE,
    SCB_EVENT_AMBIGUOUS
} ScbEventKind;

typedef struct {
    ScbEventKind kind;
    int source;
    int destination;
    char message[96];
} ScbBoardEvent;

typedef struct {
    bool initialized;
    bool previous[SCB_BOARD_SQUARES];
    unsigned int pending_lifts[SCB_BOARD_SQUARES];
    size_t pending_count;
} ScbMoveTracker;

void scb_move_tracker_initialize(ScbMoveTracker *tracker);
int scb_move_tracker_process(ScbMoveTracker *tracker,
                             const bool snapshot[SCB_BOARD_SQUARES],
                             ScbBoardEvent *event);

int scb_square_index(const char *name);
void scb_square_name(unsigned int index, char name[3]);

#endif
````

## S18 — esp32/components/board_logic/src/sensor_matrix.c

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–244**. SHA-256: `058d1a51ebab07597427948e1d5867f93eb4ee0b2cb056b9fdce0654a19d6ec9`.

Definitions (original line numbers): `set_invalid_argument` L7; `scb_debouncer_initialize` L12; `scb_debouncer_update` L24; `scb_square_index` L54; `scb_square_name` L64; `scb_move_tracker_initialize` L77; `event_initialize` L81; `pending_contains` L88; `pending_remove` L96; `format_square_list` L108; `complete_move` L121; `scb_move_tracker_process` L137.

````c
#include "scb/sensor_matrix.h"

#include <errno.h>
#include <stdio.h>
#include <string.h>

static void set_invalid_argument(void) {
    errno = EINVAL;
}

/* Set how many matching complete-board observations confirm a stable state. */
int scb_debouncer_initialize(ScbDebouncer *debouncer,
                             unsigned int required_reads) {
    if (debouncer == NULL || required_reads == 0U) {
        set_invalid_argument();
        return -1;
    }
    memset(debouncer, 0, sizeof(*debouncer));
    debouncer->required_reads = required_reads;
    return 0;
}

/* Accept a new stable board only after the required consecutive matching frames. */
int scb_debouncer_update(ScbDebouncer *debouncer,
                         const bool snapshot[SCB_BOARD_SQUARES],
                         bool stable_snapshot[SCB_BOARD_SQUARES]) {
    size_t bytes = sizeof(bool) * SCB_BOARD_SQUARES;
    if (debouncer == NULL || snapshot == NULL || stable_snapshot == NULL ||
        debouncer->required_reads == 0U) {
        set_invalid_argument();
        return -1;
    }
    if (debouncer->has_candidate &&
        memcmp(snapshot, debouncer->candidate, bytes) == 0) {
        if (debouncer->candidate_count < debouncer->required_reads)
            ++debouncer->candidate_count;
    } else {
        memcpy(debouncer->candidate, snapshot, bytes);
        debouncer->candidate_count = 1U;
        debouncer->has_candidate = true;
    }
    if (debouncer->candidate_count < debouncer->required_reads) return 0;
    if (debouncer->has_stable &&
        memcmp(snapshot, debouncer->stable, bytes) == 0) {
        return 0;
    }
    memcpy(debouncer->stable, snapshot, bytes);
    memcpy(stable_snapshot, snapshot, bytes);
    debouncer->has_stable = true;
    return 1;
}

/* Convert a logical square name such as e2 into an index from 0 to 63. */
int scb_square_index(const char *name) {
    if (name == NULL || name[0] < 'a' || name[0] > 'h' ||
        name[1] < '1' || name[1] > '8' || name[2] != '\0') {
        set_invalid_argument();
        return -1;
    }
    return (name[1] - '1') * 8 + (name[0] - 'a');
}

/* Convert an index from 0 to 63 back into a logical chess square name. */
void scb_square_name(unsigned int index, char name[3]) {
    if (name == NULL) return;
    if (index >= SCB_BOARD_SQUARES) {
        name[0] = '?';
        name[1] = '?';
    } else {
        name[0] = (char)('a' + index % 8U);
        name[1] = (char)('1' + index / 8U);
    }
    name[2] = '\0';
}

/* Reset the previous-board baseline and pending piece lifts. */
void scb_move_tracker_initialize(ScbMoveTracker *tracker) {
    if (tracker != NULL) memset(tracker, 0, sizeof(*tracker));
}

static void event_initialize(ScbBoardEvent *event, ScbEventKind kind) {
    memset(event, 0, sizeof(*event));
    event->kind = kind;
    event->source = SCB_NO_SQUARE;
    event->destination = SCB_NO_SQUARE;
}

static bool pending_contains(const ScbMoveTracker *tracker,
                             unsigned int square) {
    for (size_t index = 0U; index < tracker->pending_count; ++index) {
        if (tracker->pending_lifts[index] == square) return true;
    }
    return false;
}

static void pending_remove(ScbMoveTracker *tracker, unsigned int square) {
    for (size_t index = 0U; index < tracker->pending_count; ++index) {
        if (tracker->pending_lifts[index] == square) {
            memmove(&tracker->pending_lifts[index],
                    &tracker->pending_lifts[index + 1U],
                    (tracker->pending_count - index - 1U) * sizeof(unsigned int));
            --tracker->pending_count;
            return;
        }
    }
}

static void format_square_list(char *output, size_t capacity, const char *prefix,
                               const unsigned int *squares, size_t count) {
    size_t used = (size_t)snprintf(output, capacity, "%s", prefix);
    for (size_t index = 0U; index < count && used < capacity; ++index) {
        char name[3];
        scb_square_name(squares[index], name);
        int written = snprintf(output + used, capacity - used, "%s%s",
                               index == 0U ? " " : ",", name);
        if (written < 0) break;
        used += (size_t)written;
    }
}

static int complete_move(ScbMoveTracker *tracker, unsigned int source,
                         unsigned int destination, ScbBoardEvent *event) {
    char source_name[3];
    char destination_name[3];
    scb_square_name(source, source_name);
    scb_square_name(destination, destination_name);
    tracker->pending_count = 0U;
    event_initialize(event, SCB_EVENT_MOVE);
    event->source = (int)source;
    event->destination = (int)destination;
    (void)snprintf(event->message, sizeof(event->message), "MOVE %s%s",
                   source_name, destination_name);
    return 0;
}

/* Compare stable boards to infer lift/place/move candidates; chess legality is checked on the Pi. */
int scb_move_tracker_process(ScbMoveTracker *tracker,
                             const bool snapshot[SCB_BOARD_SQUARES],
                             ScbBoardEvent *event) {
    unsigned int removed[SCB_BOARD_SQUARES];
    unsigned int added[SCB_BOARD_SQUARES];
    size_t removed_count = 0U;
    size_t added_count = 0U;
    if (tracker == NULL || snapshot == NULL || event == NULL) {
        set_invalid_argument();
        return -1;
    }
    if (!tracker->initialized) {
        memcpy(tracker->previous, snapshot, sizeof(tracker->previous));
        tracker->initialized = true;
        event_initialize(event, SCB_EVENT_READY);
        unsigned int pieces = 0U;
        for (size_t index = 0U; index < SCB_BOARD_SQUARES; ++index) {
            if (snapshot[index]) ++pieces;
        }
        (void)snprintf(event->message, sizeof(event->message),
                       "READY %u PIECES", pieces);
        return 0;
    }

    for (unsigned int index = 0U; index < SCB_BOARD_SQUARES; ++index) {
        if (tracker->previous[index] && !snapshot[index]) {
            removed[removed_count++] = index;
        } else if (!tracker->previous[index] && snapshot[index]) {
            added[added_count++] = index;
        }
    }
    memcpy(tracker->previous, snapshot, sizeof(tracker->previous));

    /* Multiple simultaneous changes cannot safely identify a unique human move.
       Send occupancy to the Pi and let its authoritative game state resolve it. */
    if (removed_count > 1U || added_count > 1U) {
        tracker->pending_count = 0U;
        event_initialize(event, SCB_EVENT_AMBIGUOUS);
        (void)snprintf(event->message, sizeof(event->message), "AMBIGUOUS MULTI_SQUARE");
        return 0;
    }

    for (size_t index = 0U; index < removed_count; ++index) {
        if (!pending_contains(tracker, removed[index])) {
            tracker->pending_lifts[tracker->pending_count++] = removed[index];
        }
    }

    if (tracker->pending_count > 2U) {
        tracker->pending_count = 0U;
        event_initialize(event, SCB_EVENT_AMBIGUOUS);
        (void)snprintf(event->message, sizeof(event->message), "AMBIGUOUS MULTI_LIFT");
        return 0;
    }

    for (size_t index = 0U; index < added_count; ++index) {
        unsigned int destination = added[index];
        if (pending_contains(tracker, destination)) {
            if (tracker->pending_count == 2U) {
                unsigned int source = tracker->pending_lifts[0] == destination
                                          ? tracker->pending_lifts[1]
                                          : tracker->pending_lifts[0];
                return complete_move(tracker, source, destination, event);
            }
            if (tracker->pending_count == 1U) {
                char name[3];
                pending_remove(tracker, destination);
                scb_square_name(destination, name);
                event_initialize(event, SCB_EVENT_PLACE);
                (void)snprintf(event->message, sizeof(event->message),
                               "RETURN %s", name);
                return 0;
            }
        } else if (tracker->pending_count == 1U) {
            return complete_move(tracker, tracker->pending_lifts[0],
                                 destination, event);
        }
    }

    if (added_count > 0U && tracker->pending_count == 0U) {
        event_initialize(event, SCB_EVENT_PLACE);
        format_square_list(event->message, sizeof(event->message),
                           "PLACE", added, added_count);
    } else if (removed_count > 0U) {
        event_initialize(event, SCB_EVENT_LIFT);
        if (removed_count == 1U) event->source = (int)removed[0];
        format_square_list(event->message, sizeof(event->message),
                           "LIFT", removed, removed_count);
    } else if (tracker->pending_count > 1U) {
        event_initialize(event, SCB_EVENT_AMBIGUOUS);
        format_square_list(event->message, sizeof(event->message),
                           "WAIT PLACE", tracker->pending_lifts,
                           tracker->pending_count);
    } else if (tracker->pending_count == 1U) {
        event_initialize(event, SCB_EVENT_LIFT);
        format_square_list(event->message, sizeof(event->message),
                           "LIFT", tracker->pending_lifts, 1U);
    } else {
        unsigned int pieces = 0U;
        event_initialize(event, SCB_EVENT_READY);
        for (size_t index = 0U; index < SCB_BOARD_SQUARES; ++index) {
            if (snapshot[index]) ++pieces;
        }
        (void)snprintf(event->message, sizeof(event->message),
                       "READY %u PIECES", pieces);
    }
    return 0;
}
````

## S19 — esp32/components/board_logic/include/scb/led_grid.h

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–30**. SHA-256: `5b8c9cbf69c94036027f33370b82395cc66e1fb72ecc0e138caa47498ecbbbb6`.

````c
#ifndef SCB_LED_GRID_H
#define SCB_LED_GRID_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define SCB_LED_COUNT 64U

typedef struct {
    uint8_t red;
    uint8_t green;
    uint8_t blue;
} ScbRgb;

typedef struct {
    ScbRgb pixels[SCB_LED_COUNT];
    bool serpentine;
    bool first_row_is_rank_eight;
    bool first_column_is_file_h;
} ScbLedGrid;

void scb_led_grid_init(ScbLedGrid *grid);
int scb_led_index(const ScbLedGrid *grid, unsigned int square);
int scb_led_set_square(ScbLedGrid *grid, unsigned int square, ScbRgb color);
void scb_led_clear(ScbLedGrid *grid);
int scb_led_mark_move(ScbLedGrid *grid, unsigned int from,
                      unsigned int to, bool legal);

#endif
````

## S20 — esp32/components/board_logic/src/led_grid.c

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–53**. SHA-256: `e4730cf440a27d2a0df91f2b279eb70679190ba7906539a888a780225001a01e`.

Definitions (original line numbers): `scb_led_grid_init` L6; `scb_led_index` L13; `scb_led_set_square` L27; `scb_led_clear` L35; `scb_led_mark_move` L40.

````c
#include "scb/led_grid.h"

#include <errno.h>
#include <string.h>

void scb_led_grid_init(ScbLedGrid *grid) {
    if (grid == NULL) return;
    memset(grid, 0, sizeof(*grid));
    grid->serpentine = true;
}

/* Map a logical square to the physical serpentine LED index, including orientation flips. */
int scb_led_index(const ScbLedGrid *grid, unsigned int square) {
    if (grid == NULL || square >= SCB_LED_COUNT) {
        errno = EINVAL;
        return -1;
    }
    unsigned int row = square / 8U;
    unsigned int column = square % 8U;
    if (grid->first_row_is_rank_eight) row = 7U - row;
    if (grid->first_column_is_file_h) column = 7U - column;
    if (grid->serpentine && (row & 1U)) column = 7U - column;
    return (int)(row * 8U + column);
}

/* Update one square in the pixel buffer; the platform driver sends it later. */
int scb_led_set_square(ScbLedGrid *grid, unsigned int square, ScbRgb color) {
    int led = scb_led_index(grid, square);
    if (led < 0) return -1;
    grid->pixels[led] = color;
    return 0;
}

/* Clear the pixel buffer; transmission is a separate operation. */
void scb_led_clear(ScbLedGrid *grid) {
    if (grid != NULL) memset(grid->pixels, 0, sizeof(grid->pixels));
}

/* Color a legal move blue/green or an illegal move red. */
int scb_led_mark_move(ScbLedGrid *grid, unsigned int from,
                      unsigned int to, bool legal) {
    const ScbRgb green = {0U, 20U, 0U};
    const ScbRgb blue = {0U, 0U, 20U};
    const ScbRgb red = {20U, 0U, 0U};
    if (grid == NULL || from >= 64U || to >= 64U) {
        errno = EINVAL;
        return -1;
    }
    scb_led_clear(grid);
    if (scb_led_set_square(grid, from, legal ? blue : red) < 0) return -1;
    return scb_led_set_square(grid, to, legal ? green : red);
}

````

## S21 — esp32/components/board_logic/Kconfig.projbuild

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–9**. SHA-256: `efe5c83f9e8bd5468b9f7d16cf9194a2210fcb876e83ef7f61c5b458c495465c`.

````text
menu "SCB PCB V3 wiring"
config SCB_SENSOR_NAMED_WIRING
    bool "Sensor cable is crossed by signal NAME rather than pin number"
    default n
    help
        Default IDC16 pin n to pin n: sensor A0/A1/A2 use GPIO10/9/8.
        Master MUX_IN1/3 names occupy opposite contacts from sensor MUX_IN1/3.
        Enable ONLY for a verified name-crossed cable (sensor A0/A1/A2=8/9/10).
endmenu
````

## S22 — esp32/components/board_logic/CMakeLists.txt

Snapshot/subsystem: Main ESP32-S3 production firmware and build configuration. Original lines **1–2**. SHA-256: `f200bbd6bc409437f07c9bd8a642b5d69ba898643c34cf2f906739cc2068c276`.

````cmake
idf_component_register(SRCS "src/sensor_matrix.c" "src/led_grid.c" INCLUDE_DIRS "include")
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
````

## S23 — esp32/components/motor_control/include/scb/motor_control.h

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–71**. SHA-256: `e23923eb211a11404c0d4a2ddb32c2324863737abc148a4ec0702123da6539f2`.

````c
#ifndef SCB_MOTOR_CONTROL_H
#define SCB_MOTOR_CONTROL_H
#include <stdbool.h>
#include <stdint.h>

/* Board-independent, single-owner API. Pins are supplied by the caller.
 * No GPIO configuration, magnet control, heap allocation or background tasks.
 * Call tick from a periodic task; it never waits or emits catch-up bursts.
 */
#define SCB_MOTOR_EDGE_US 5U
#define SCB_MOTOR_POSITION_LIMIT INT64_C(1000000000)

typedef enum {
    SCB_MOTOR_OK, SCB_MOTOR_CONFIG, SCB_MOTOR_BUSY, SCB_MOTOR_DISABLED,
    SCB_MOTOR_REFERENCE, SCB_MOTOR_LIMIT, SCB_MOTOR_GPIO, SCB_MOTOR_TIME
} ScbMotorResult;

typedef struct {
    unsigned step[2], dir[2], enable; /* A=X driver, B=Y driver; EN active LOW. */
} ScbMotorPins;
typedef struct {
    void *ctx;
    bool (*write)(void *, unsigned pin, bool high);
} ScbMotorIo;
typedef struct {
    /* Signed CoreXY mapping, including motor order and electrical DIR polarity:
     * A = steps_per_mm[0] * (map[0][0]*X + map[0][1]*Y), likewise B.
     * Every coefficient must explicitly be +1 or -1; rows must be orthogonal.
     * There is deliberately no default mapping or mechanical calibration.
     */
    int map[2][2];
    double steps_per_mm[2]; /* Full steps with MS1/MS2/MS3 grounded. */
    double min_mm[2], max_mm[2];
    double speed_mm_s, acceleration_mm_s2;
    uint32_t poll_period_us; /* Caller schedule; caps event rate at 1/(2*period). */
} ScbMotorConfig;

typedef struct {
    ScbMotorIo io;
    ScbMotorPins pins;
    ScbMotorConfig config;
    bool initialized, enabled, referenced, moving, high[2], faulted;
    int64_t position[2], target[2]; /* Emitted motor steps relative to reference. */
    int sign[2];
    uint32_t magnitude[2], error[2], total, emitted;
    double reference_mm[2];
    double event_acceleration, peak_rate, accel_time, accel_distance, duration;
    int64_t last_tick_us, rise_at_us, fall_at_us, low_until_us;
} ScbMotor;

/* init first disables EN and clears STEP, including for invalid calibration.
 * Do not reinitialize a live instance: stop first. Hardware pins must already
 * be configured as outputs with EN preloaded HIGH by the board's startup code.
 */
ScbMotorResult scb_motor_init(ScbMotor *, ScbMotorIo, ScbMotorPins,
                            const ScbMotorConfig *, int64_t now_us);
ScbMotorResult scb_motor_enable(ScbMotor *);
/* Immediate stop/disable, always invalidates reference (coils lose holding torque). */
ScbMotorResult scb_motor_stop(ScbMotor *);
/* Explicit manual alignment, or a position supplied by separately verified homing. */
ScbMotorResult scb_motor_reference(ScbMotor *, double x_mm, double y_mm);
ScbMotorResult scb_motor_position(const ScbMotor *, double *x_mm, double *y_mm);
ScbMotorResult scb_motor_profile(ScbMotor *, double speed_mm_s, double acceleration_mm_s2);
ScbMotorResult scb_motor_move_to(ScbMotor *, double x_mm, double y_mm, int64_t now_us);
/* Relative A/B motor steps for independent-driver tests; still requires reference
 * and checks Cartesian limits. A-only movement moves BOTH CoreXY coordinates.
 */
ScbMotorResult scb_motor_move_motors(ScbMotor *, int32_t a_steps, int32_t b_steps, int64_t now_us);
ScbMotorResult scb_motor_tick(ScbMotor *, int64_t now_us);
const char *scb_motor_result_name(ScbMotorResult);
#endif
````

## S24 — esp32/components/motor_control/src/motor_control.c

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–226**. SHA-256: `5ce32b23bb505c2539f8addd28e73d01ead9e1011f892116d14225e2a47e409f`.

Definitions (original line numbers): `valid_time` L7; `positive` L10; `pins_valid` L11; `config_valid` L18; `inside` L30; `coordinates` L35; `scb_motor_stop` L42; `fault` L53; `scb_motor_init` L58; `scb_motor_enable` L72; `scb_motor_reference` L79; `scb_motor_position` L88; `scb_motor_profile` L94; `event_time` L102; `interval` L108; `plan` L115; `scb_motor_move_to` L159; `scb_motor_move_motors` L176; `scb_motor_tick` L181; `scb_motor_result_name` L222.

````c
#include "scb/motor_control.h"
#include <limits.h>
#include <math.h>
#include <stddef.h>
#include <string.h>

static bool valid_time(int64_t now) {
    return now >= 0 && now <= INT64_MAX - (int64_t)UINT32_MAX - SCB_MOTOR_EDGE_US;
}
static bool positive(double x) { return isfinite(x) && x > 0; }
static bool pins_valid(ScbMotorPins p) {
    const unsigned pins[] = {p.step[0], p.step[1], p.dir[0], p.dir[1], p.enable};
    for (unsigned i = 0; i < 5; ++i)
        for (unsigned j = i + 1; j < 5; ++j)
            if (pins[i] == pins[j]) return false;
    return true;
}
static bool config_valid(const ScbMotorConfig *c) {
    if (!c || !positive(c->speed_mm_s) || !positive(c->acceleration_mm_s2) ||
        c->poll_period_us < SCB_MOTOR_EDGE_US || c->poll_period_us > UINT32_MAX / 2U)
        return false;
    for (unsigned i = 0; i < 2; ++i) {
        if (!positive(c->steps_per_mm[i]) || !isfinite(c->min_mm[i]) ||
            !isfinite(c->max_mm[i]) || c->min_mm[i] >= c->max_mm[i]) return false;
        for (unsigned j = 0; j < 2; ++j)
            if (c->map[i][j] != 1 && c->map[i][j] != -1) return false;
    }
    return c->map[0][0] * c->map[1][0] + c->map[0][1] * c->map[1][1] == 0;
}
static bool inside(const ScbMotor *m, double x, double y) {
    return isfinite(x) && isfinite(y) &&
        x >= m->config.min_mm[0] && x <= m->config.max_mm[0] &&
        y >= m->config.min_mm[1] && y <= m->config.max_mm[1];
}
static void coordinates(const ScbMotor *m, const int64_t steps[2], double *x, double *y) {
    const ScbMotorConfig *c = &m->config;
    double a = steps[0] / c->steps_per_mm[0], b = steps[1] / c->steps_per_mm[1];
    double det = c->map[0][0] * c->map[1][1] - c->map[0][1] * c->map[1][0];
    *x = m->reference_mm[0] + (c->map[1][1] * a - c->map[0][1] * b) / det;
    *y = m->reference_mm[1] + (c->map[0][0] * b - c->map[1][0] * a) / det;
}
ScbMotorResult scb_motor_stop(ScbMotor *m) {
    if (!m || !m->io.write) return SCB_MOTOR_CONFIG;
    // EN 拉高停用，STEP 拉低。
    bool ok = m->io.write(m->io.ctx, m->pins.enable, true);
    if (!m->io.write(m->io.ctx, m->pins.step[0], false)) ok = false;
    if (!m->io.write(m->io.ctx, m->pins.step[1], false)) ok = false;
    // 停用后清除坐标参考。
    m->enabled = m->moving = m->referenced = m->high[0] = m->high[1] = false;
    if (!ok) m->faulted = true;
    return ok ? SCB_MOTOR_OK : SCB_MOTOR_GPIO;
}
static ScbMotorResult fault(ScbMotor *m, ScbMotorResult reason) {
    ScbMotorResult stopped = scb_motor_stop(m);
    m->faulted = true;
    return stopped == SCB_MOTOR_OK ? reason : stopped;
}
ScbMotorResult scb_motor_init(ScbMotor *m, ScbMotorIo io, ScbMotorPins pins,
                            const ScbMotorConfig *c, int64_t now) {
    if (!m || !io.write || !pins_valid(pins)) return SCB_MOTOR_CONFIG;
    memset(m, 0, sizeof(*m)); m->io = io; m->pins = pins;
    // 初始化先关闭输出。
    if (scb_motor_stop(m) != SCB_MOTOR_OK) return SCB_MOTOR_GPIO;
    if (!config_valid(c) || !valid_time(now)) return SCB_MOTOR_CONFIG;
    m->config = *c;
    if (!io.write(io.ctx, pins.dir[0], false) || !io.write(io.ctx, pins.dir[1], false))
        return fault(m, SCB_MOTOR_GPIO);
    m->initialized = true; m->last_tick_us = now;
    m->low_until_us = now + SCB_MOTOR_EDGE_US;
    return SCB_MOTOR_OK;
}
ScbMotorResult scb_motor_enable(ScbMotor *m) {
    if (!m || !m->initialized || m->faulted) return SCB_MOTOR_CONFIG;
    if (m->moving) return SCB_MOTOR_BUSY;
    if (!m->io.write(m->io.ctx, m->pins.enable, false)) return fault(m, SCB_MOTOR_GPIO);
    m->enabled = true;
    return SCB_MOTOR_OK;
}
ScbMotorResult scb_motor_reference(ScbMotor *m, double x, double y) {
    // 记录人工对准的位置。
    if (!m || !m->initialized || m->faulted) return SCB_MOTOR_CONFIG;
    if (m->moving) return SCB_MOTOR_BUSY;
    if (!inside(m, x, y)) return SCB_MOTOR_LIMIT;
    m->reference_mm[0] = x; m->reference_mm[1] = y;
    m->position[0] = m->position[1] = 0; m->referenced = true;
    return SCB_MOTOR_OK;
}
ScbMotorResult scb_motor_position(const ScbMotor *m, double *x, double *y) {
    if (!m || !x || !y || !m->initialized) return SCB_MOTOR_CONFIG;
    if (!m->referenced) return SCB_MOTOR_REFERENCE;
    coordinates(m, m->position, x, y);
    return SCB_MOTOR_OK;
}
ScbMotorResult scb_motor_profile(ScbMotor *m, double speed, double acceleration) {
    if (!m || !m->initialized || m->faulted || !positive(speed) || !positive(acceleration))
        return SCB_MOTOR_CONFIG;
    if (m->moving) return SCB_MOTOR_BUSY;
    m->config.speed_mm_s = speed; m->config.acceleration_mm_s2 = acceleration;
    return SCB_MOTOR_OK;
}
// 计算加速、匀速、减速时序。
static double event_time(const ScbMotor *m, uint32_t event) {
    if (event <= m->accel_distance) return sqrt(2.0 * event / m->event_acceleration);
    if (event < m->total - m->accel_distance)
        return m->accel_time + (event - m->accel_distance) / m->peak_rate;
    return m->duration - sqrt(2.0 * (m->total - event) / m->event_acceleration);
}
static bool interval(const ScbMotor *m, uint32_t event, uint32_t *us) {
    double duration = ceil((event_time(m, event) - event_time(m, event - 1U)) * 1e6);
    double minimum = 2.0 * m->config.poll_period_us;
    if (!isfinite(duration) || duration > UINT32_MAX) return false;
    *us = (uint32_t)fmax(duration, minimum);
    return true;
}
static ScbMotorResult plan(ScbMotor *m, const int64_t target[2], int64_t now) {
    if (!m || !m->initialized || m->faulted) return SCB_MOTOR_CONFIG;
    if (m->moving) return SCB_MOTOR_BUSY;
    if (!m->enabled) return SCB_MOTOR_DISABLED;
    if (!m->referenced) return SCB_MOTOR_REFERENCE;
    if (!valid_time(now) || now < m->last_tick_us) return fault(m, SCB_MOTOR_TIME);
    double x, y, old_x, old_y;
    for (unsigned i = 0; i < 2; ++i)
        if (target[i] < -SCB_MOTOR_POSITION_LIMIT || target[i] > SCB_MOTOR_POSITION_LIMIT)
            return SCB_MOTOR_LIMIT;
    coordinates(m, target, &x, &y);
    if (!inside(m, x, y)) return SCB_MOTOR_LIMIT;
    coordinates(m, m->position, &old_x, &old_y);
    m->total = m->emitted = 0;
    for (unsigned i = 0; i < 2; ++i) {
        int64_t delta = target[i] - m->position[i];
        m->target[i] = target[i]; m->sign[i] = delta < 0 ? -1 : 1;
        m->magnitude[i] = (uint32_t)(delta < 0 ? -delta : delta);
        m->error[i] = 0;
        if (m->magnitude[i] > m->total) m->total = m->magnitude[i];
    }
    if (!m->total) return SCB_MOTOR_OK;
    double distance = hypot(x - old_x, y - old_y);
    double events_per_mm = m->total / distance;
    m->event_acceleration = m->config.acceleration_mm_s2 * events_per_mm;
    double max_rate = fmin(m->config.speed_mm_s * events_per_mm,
                          1e6 / (2.0 * m->config.poll_period_us));
    if (!positive(distance) || !positive(m->event_acceleration) || !positive(max_rate))
        return SCB_MOTOR_CONFIG;
    m->accel_time = fmin(max_rate / m->event_acceleration,
                         sqrt(m->total / m->event_acceleration));
    m->peak_rate = m->event_acceleration * m->accel_time;
    m->accel_distance = 0.5 * m->peak_rate * m->accel_time;
    m->duration = 2.0 * m->accel_time + (m->total - 2.0 * m->accel_distance) / m->peak_rate;
    uint32_t first, last;
    if (!interval(m, 1, &first) || !interval(m, m->total, &last)) return SCB_MOTOR_CONFIG;
    for (unsigned i = 0; i < 2; ++i)
        if (!m->io.write(m->io.ctx, m->pins.dir[i], m->sign[i] > 0))
            return fault(m, SCB_MOTOR_GPIO);
    m->last_tick_us = now;
    m->rise_at_us = now + first + SCB_MOTOR_EDGE_US;
    m->moving = true;
    return SCB_MOTOR_OK;
}
ScbMotorResult scb_motor_move_to(ScbMotor *m, double x, double y, int64_t now) {
    if (!m || !m->initialized || m->faulted) return SCB_MOTOR_CONFIG;
    if (m->moving) return SCB_MOTOR_BUSY;
    if (!m->enabled) return SCB_MOTOR_DISABLED;
    if (!m->referenced) return SCB_MOTOR_REFERENCE;
    if (!inside(m, x, y)) return SCB_MOTOR_LIMIT;
    // CoreXY：将 X/Y 换算成 A/B 电机步数。
    double delta[] = {x - m->reference_mm[0], y - m->reference_mm[1]};
    int64_t target[2];
    for (unsigned i = 0; i < 2; ++i) {
        double steps = m->config.steps_per_mm[i] *
            (m->config.map[i][0] * delta[0] + m->config.map[i][1] * delta[1]);
        if (!isfinite(steps) || fabs(steps) > SCB_MOTOR_POSITION_LIMIT) return SCB_MOTOR_LIMIT;
        target[i] = (int64_t)llround(steps);
    }
    return plan(m, target, now);
}
ScbMotorResult scb_motor_move_motors(ScbMotor *m, int32_t a, int32_t b, int64_t now) {
    if (!m || !m->initialized) return SCB_MOTOR_CONFIG;
    const int64_t target[] = {m->position[0] + a, m->position[1] + b};
    return plan(m, target, now);
}
ScbMotorResult scb_motor_tick(ScbMotor *m, int64_t now) {
    // 定期推进脉冲，不阻塞等待。
    if (!m || !m->initialized || m->faulted) return SCB_MOTOR_CONFIG;
    if (!valid_time(now) || now < m->last_tick_us) return fault(m, SCB_MOTOR_TIME);
    m->last_tick_us = now;
    if (!m->moving) return SCB_MOTOR_OK;
    if (m->high[0] || m->high[1]) {
        if (now < m->fall_at_us) return SCB_MOTOR_OK;
        for (unsigned i = 0; i < 2; ++i)
            if (m->high[i] && !m->io.write(m->io.ctx, m->pins.step[i], false))
                return fault(m, SCB_MOTOR_GPIO);
        m->high[0] = m->high[1] = false;
        m->low_until_us = now + SCB_MOTOR_EDGE_US;
        // 正常结束保留使能，保持位置。
        if (m->emitted == m->total) m->moving = false;
        return SCB_MOTOR_OK;
    }
    if (now < m->rise_at_us || now < m->low_until_us) return SCB_MOTOR_OK;
    int64_t next[] = {m->position[0], m->position[1]};
    // DDA：按步数比例协调两台电机。
    for (unsigned i = 0; i < 2; ++i) {
        m->error[i] += m->magnitude[i];
        m->high[i] = m->error[i] >= m->total;
        if (m->high[i]) { m->error[i] -= m->total; next[i] += m->sign[i]; }
    }
    double x, y;
    coordinates(m, next, &x, &y);
    // 发脉冲前检查行程。
    if (!inside(m, x, y)) return fault(m, SCB_MOTOR_LIMIT);
    for (unsigned i = 0; i < 2; ++i)
        if (m->high[i] && !m->io.write(m->io.ctx, m->pins.step[i], true))
            return fault(m, SCB_MOTOR_GPIO);
    m->position[0] = next[0]; m->position[1] = next[1]; ++m->emitted;
    m->fall_at_us = now + SCB_MOTOR_EDGE_US;
    if (m->emitted < m->total) {
        uint32_t us;
        if (!interval(m, m->emitted + 1U, &us)) return fault(m, SCB_MOTOR_CONFIG);
        m->rise_at_us = now + us;
    }
    return SCB_MOTOR_OK;
}
const char *scb_motor_result_name(ScbMotorResult r) {
    static const char *const names[] = {"OK", "CONFIG", "BUSY", "NOT_ARMED",
        "REFERENCE_REQUIRED", "LIMIT", "GPIO", "CLOCK"};
    return (unsigned)r < sizeof(names) / sizeof(names[0]) ? names[r] : "UNKNOWN";
}
````

## S25 — esp32/components/motor_control/CMakeLists.txt

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–2**. SHA-256: `a16f0a3a84853bd15fb7658f2d1bf1c3880c3e98b4d47237ac087a2d8f784ace`.

````cmake
idf_component_register(SRCS "src/motor_control.c" INCLUDE_DIRS "include")
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
````

## S26 — esp32/bench/corexy_s3/main/motor_bench.h

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–27**. SHA-256: `11e2cbd6b5e0d402071803c7a0fa12aee145af3026e5ab955c7817a58379ec33`.

````c
#ifndef SCB_MOTOR_BENCH_H
#define SCB_MOTOR_BENCH_H
#include "scb/motor_control.h"
#include <stddef.h>

#define SCB_BENCH_LINE_CAPACITY 128U
#define SCB_BENCH_POLL_US 1000U
#define SCB_BENCH_LINK_TIMEOUT_US INT64_C(2000000)
#define SCB_BENCH_MOVE_TIMEOUT_US INT64_C(30000000)
typedef struct {
    ScbMotor motor;
    ScbMotorIo io;
    ScbMotorPins pins;
    ScbMotorConfig config;
    void *emit_ctx;
    void (*emit)(void *, const char *);
    unsigned configured, move_id;
    bool ping_seen, discard;
    int64_t last_ping_us, move_started_us;
    char line[SCB_BENCH_LINE_CAPACITY];
    size_t length;
} ScbMotorBench;
void scb_motor_bench_init(ScbMotorBench *, ScbMotorIo, ScbMotorPins,
                         void (*emit)(void *, const char *), void *emit_ctx);
void scb_motor_bench_feed(ScbMotorBench *, const void *, size_t, int64_t now_us);
void scb_motor_bench_tick(ScbMotorBench *, int64_t now_us);
#endif
````

## S27 — esp32/bench/corexy_s3/main/motor_bench.c

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–174**. SHA-256: `6104c1ea02a7ef7524afd25bf5d4af117dc2106cbc8d8f88b5d3f33002088f25`.

Definitions (original line numbers): `emit` L10; `reply` L16; `number` L20; `integer` L24; `stop` L28; `scb_motor_bench_init` L36; `watchdog` L45; `scb_motor_bench_tick` L55; `command` L65; `scb_motor_bench_feed` L158.

````c
#include "motor_bench.h"
#include <errno.h>
#include <limits.h>
#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void emit(ScbMotorBench *b, const char *fmt, ...) {
    char line[SCB_BENCH_LINE_CAPACITY]; va_list ap;
    va_start(ap, fmt); int n = vsnprintf(line, sizeof(line) - 1U, fmt, ap); va_end(ap);
    if (n < 0 || (size_t)n >= sizeof(line) - 1U) return;
    line[n] = '\n'; line[n + 1] = '\0'; b->emit(b->emit_ctx, line);
}
static void reply(ScbMotorBench *b, unsigned id, ScbMotorResult r, const char *what) {
    emit(b, "%s %u %s", r == SCB_MOTOR_OK ? "ACK" : "ERR", id,
         r == SCB_MOTOR_OK ? what : scb_motor_result_name(r));
}
static bool number(const char *s, double *n) {
    char *end; errno = 0; *n = strtod(s, &end);
    return *s && !errno && !*end && isfinite(*n);
}
static bool integer(const char *s, long min, long max, long *n) {
    char *end; errno = 0; *n = strtol(s, &end, 10);
    return *s && !errno && !*end && *n >= min && *n <= max;
}
static ScbMotorResult stop(ScbMotorBench *b, const char *reason, bool report_fault) {
    bool busy = b->motor.moving;
    ScbMotorResult r = scb_motor_stop(&b->motor);
    if (busy) emit(b, "ERR %u %s", b->move_id, reason);
    if (report_fault || r != SCB_MOTOR_OK)
        emit(b, "FAULT %s", r == SCB_MOTOR_OK ? reason : "GPIO");
    return r;
}
void scb_motor_bench_init(ScbMotorBench *b, ScbMotorIo io, ScbMotorPins pins,
                         void (*output)(void *, const char *), void *ctx) {
    memset(b, 0, sizeof(*b)); b->io = io; b->pins = pins;
    b->emit = output; b->emit_ctx = ctx; b->config.poll_period_us = SCB_BENCH_POLL_US;
    /* Set safe outputs even while calibration is deliberately absent. */
    b->motor.io = io; b->motor.pins = pins;
    stop(b, "STARTUP", false);
    emit(b, "HELLO SCB_COREXY_S3_BENCH 1");
}
static bool watchdog(ScbMotorBench *b, int64_t now) {
    if (b->motor.enabled && (!b->ping_seen || now < b->last_ping_us ||
        now - b->last_ping_us >= SCB_BENCH_LINK_TIMEOUT_US)) {
        stop(b, "LINK_TIMEOUT", true); return false;
    }
    if (b->motor.moving && now - b->move_started_us >= SCB_BENCH_MOVE_TIMEOUT_US) {
        stop(b, "MOTION_TIMEOUT", true); return false;
    }
    return true;
}
void scb_motor_bench_tick(ScbMotorBench *b, int64_t now) {
    if (!watchdog(b, now)) return;
    if (!b->motor.initialized || b->motor.faulted) return;
    bool busy = b->motor.moving;
    ScbMotorResult r = scb_motor_tick(&b->motor, now);
    if (r != SCB_MOTOR_OK) {
        if (busy) emit(b, "ERR %u %s", b->move_id, scb_motor_result_name(r));
        emit(b, "FAULT %s", scb_motor_result_name(r));
    } else if (busy && !b->motor.moving) emit(b, "DONE %u MOTION", b->move_id);
}
static void command(ScbMotorBench *b, char *line, int64_t now) {
    char *args[7], *save = NULL; unsigned n = 0, id = 0;
    for (char *s = strtok_r(line, " \t\r", &save); s; s = strtok_r(NULL, " \t\r", &save)) {
        if (n == 7) { emit(b, "ERR 0 ARGS"); return; }
        args[n++] = s;
    }
    if (!n) return;
    if (*args[0] == '@') {
        long parsed;
        if (!integer(args[0] + 1, 0, INT_MAX, &parsed)) { emit(b, "ERR 0 ID"); return; }
        id = (unsigned)parsed;
        for (unsigned i = 1; i < n; ++i) args[i - 1] = args[i];
        if (!--n) { emit(b, "ERR %u ARGS", id); return; }
    }
    const char *cmd = args[0];
    if (!strcmp(cmd, "PING") && n == 1) {
        b->ping_seen = true; b->last_ping_us = now; emit(b, "ACK %u PING", id); return;
    }
    if ((!strcmp(cmd, "STOP") || !strcmp(cmd, "DISARM")) && n == 1) {
        reply(b, id, stop(b, "STOPPED", false), cmd); return;
    }
    if (!strcmp(cmd, "STATUS") && n == 1) {
        emit(b, "STATUS %u armed=%u moving=%u origin=%u config=%u fault=%u", id,
             b->motor.enabled, b->motor.moving, b->motor.referenced, b->configured, b->motor.faulted);
        return;
    }
    if (!strcmp(cmd, "POSITION") && n == 1) {
        double x, y; ScbMotorResult r = scb_motor_position(&b->motor, &x, &y);
        if (r == SCB_MOTOR_OK) emit(b, "STATUS %u x_mm=%.6f y_mm=%.6f", id, x, y);
        else reply(b, id, r, cmd);
        return;
    }
    if (!strcmp(cmd, "ARM") && n == 1) {
        if (!b->ping_seen || now - b->last_ping_us >= SCB_BENCH_LINK_TIMEOUT_US) {
            emit(b, "ERR %u PING_REQUIRED", id); return;
        }
        if (b->motor.enabled) { reply(b, id, SCB_MOTOR_BUSY, cmd); return; }
        if (b->configured != 15U) { emit(b, "ERR %u CALIBRATE_FIRST", id); return; }
        ScbMotorResult r = scb_motor_init(&b->motor, b->io, b->pins, &b->config, now);
        if (r == SCB_MOTOR_OK) r = scb_motor_enable(&b->motor);
        reply(b, id, r, cmd); return;
    }
    if (b->motor.moving) { reply(b, id, SCB_MOTOR_BUSY, cmd); return; }
    if (!strcmp(cmd, "ORIGIN") && n == 3) {
        double x, y;
        if (!number(args[1], &x) || !number(args[2], &y)) goto bad;
        reply(b, id, scb_motor_reference(&b->motor, x, y), cmd); return;
    }
    if (!strcmp(cmd, "GOTO") && n == 3) {
        double x, y;
        if (!number(args[1], &x) || !number(args[2], &y)) goto bad;
        ScbMotorResult r = scb_motor_move_to(&b->motor, x, y, now);
        if (r != SCB_MOTOR_OK) { reply(b, id, r, cmd); return; }
    } else if (!strcmp(cmd, "JOG") && n == 3) {
        long steps;
        if ((strcmp(args[1], "A") && strcmp(args[1], "B")) ||
            !integer(args[2], -1000, 1000, &steps) || !steps) goto bad;
        ScbMotorResult r = scb_motor_move_motors(&b->motor,
            !strcmp(args[1], "A") ? (int32_t)steps : 0,
            !strcmp(args[1], "B") ? (int32_t)steps : 0, now);
        if (r != SCB_MOTOR_OK) { reply(b, id, r, cmd); return; }
    } else {
        /* Calibration cannot change while coils are enabled. */
        if (b->motor.enabled) { reply(b, id, SCB_MOTOR_BUSY, cmd); return; }
        double v[4];
        if (n != 3 && n != 5) goto bad;
        for (unsigned i = 1; i < n; ++i) if (!number(args[i], &v[i - 1])) goto bad;
        if (!strcmp(cmd, "MAP") && n == 5) {
            for (unsigned i = 0; i < 4; ++i) if (v[i] != 1 && v[i] != -1) goto bad;
            if (v[0] * v[2] + v[1] * v[3] != 0) goto bad;
            for (unsigned i = 0; i < 4; ++i) b->config.map[i / 2][i % 2] = (int)v[i];
            b->configured |= 1U;
        } else if (!strcmp(cmd, "SCALE") && n == 3 && v[0] > 0 && v[1] > 0) {
            b->config.steps_per_mm[0] = v[0]; b->config.steps_per_mm[1] = v[1];
            b->configured |= 2U;
        } else if (!strcmp(cmd, "LIMITS") && n == 5 && v[0] < v[1] && v[2] < v[3]) {
            b->config.min_mm[0] = v[0]; b->config.max_mm[0] = v[1];
            b->config.min_mm[1] = v[2]; b->config.max_mm[1] = v[3];
            b->configured |= 4U;
        } else if (!strcmp(cmd, "PROFILE") && n == 3 && v[0] > 0 && v[1] > 0) {
            b->config.speed_mm_s = v[0]; b->config.acceleration_mm_s2 = v[1];
            b->configured |= 8U;
        } else goto bad;
        b->motor.referenced = false;
        reply(b, id, SCB_MOTOR_OK, cmd); return;
    }
    b->move_id = id; b->move_started_us = now;
    emit(b, "ACK %u MOTION", id);
    if (!b->motor.moving) emit(b, "DONE %u MOTION", id);
    return;
bad:
    emit(b, "ERR %u COMMAND_OR_ARGS", id);
}
void scb_motor_bench_feed(ScbMotorBench *b, const void *bytes, size_t length, int64_t now) {
    /* An already-expired watchdog is checked before accepting another PING. */
    (void)watchdog(b, now);
    const unsigned char *input = bytes;
    for (size_t i = 0; i < length; ++i) {
        unsigned char ch = input[i];
        if (ch == '\n') {
            if (b->discard) emit(b, "ERR 0 LINE_DROPPED");
            else { b->line[b->length] = '\0'; command(b, b->line, now); }
            b->length = 0; b->discard = false;
        } else if (!b->discard) {
            if ((ch < 32 && ch != '\t' && ch != '\r') || ch > 126 ||
                b->length >= sizeof(b->line) - 1U) { b->discard = true; b->length = 0; }
            else b->line[b->length++] = (char)ch;
        }
    }
}
````

## S28 — esp32/bench/corexy_s3/main/bench_pins.h

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–13**. SHA-256: `1d36d25e6da3674773ec6a89842ba59cb947e11273d9ace0ac6229988070fb43`.

````c
#ifndef SCB_COREXY_BENCH_PINS_H
#define SCB_COREXY_BENCH_PINS_H
#include "board_pins.h"
/* Same physical outputs as the main SCBMasterPCBV3 firmware. */
#define SCB_BENCH_A_STEP SCB_PIN_X_STEP
#define SCB_BENCH_A_DIR SCB_PIN_X_DIR
#define SCB_BENCH_B_STEP SCB_PIN_Y_STEP
#define SCB_BENCH_B_DIR SCB_PIN_Y_DIR
#define SCB_BENCH_ENABLE SCB_PIN_MOTOR_EN
#define SCB_BENCH_EM_CTRL SCB_PIN_MAGNET
#define SCB_BENCH_UART_TX SCB_PIN_UART_TX
#define SCB_BENCH_UART_RX SCB_PIN_UART_RX
#endif
````

## S29 — esp32/bench/corexy_s3/main/app_main.c

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–76**. SHA-256: `8fccb859c557a16900d4a7260a2638bb4900259b4c72a66d42959d53ac7c91e6`.

Definitions (original line numbers): `write_pin` L25; `output` L28; `serial_writer` L36; `app_main` L48.

````c
#include "bench_pins.h"
#include "motor_bench.h"
#include "driver/gpio.h"
#include "scb_transport.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include <string.h>

#if !CONFIG_IDF_TARGET_ESP32S3
#error "This test harness is for SCB Master PCB V3 ESP32-S3, not the final S3 PCB."
#endif
#define CHECK_OUTPUT(pin) _Static_assert(GPIO_IS_VALID_OUTPUT_GPIO(pin), "Invalid S3 GPIO: " #pin)
CHECK_OUTPUT(SCB_BENCH_A_STEP);
CHECK_OUTPUT(SCB_BENCH_A_DIR);
CHECK_OUTPUT(SCB_BENCH_B_STEP);
CHECK_OUTPUT(SCB_BENCH_B_DIR);
CHECK_OUTPUT(SCB_BENCH_ENABLE);
CHECK_OUTPUT(SCB_BENCH_EM_CTRL);
#undef CHECK_OUTPUT
static ScbMotorBench bench;
static QueueHandle_t tx_queue;
static bool write_pin(void *ctx, unsigned pin, bool high) {
    (void)ctx; return gpio_set_level((gpio_num_t)pin, high) == ESP_OK;
}
static void output(void *ctx, const char *line) {
    (void)ctx;
    char frame[SCB_BENCH_LINE_CAPACITY] = {0};
    size_t length = strlen(line);
    if (length >= sizeof(frame)) return;
    memcpy(frame, line, length);
    (void)xQueueSend(tx_queue, frame, 0);
}
static void serial_writer(void *ctx) {
    (void)ctx; char frame[SCB_BENCH_LINE_CAPACITY];
    for (;;) {
        if (xQueueReceive(tx_queue, frame, portMAX_DELAY) != pdTRUE) continue;
        size_t sent = 0, length = strlen(frame);
        while (sent < length) {
            int n = scb_transport_write(frame + sent, length - sent, pdMS_TO_TICKS(20));
            if (n > 0) sent += (size_t)n;
            else { (void)scb_transport_write("\n", 1, 0); break; }
        }
    }
}
void app_main(void) {
    const unsigned pins[] = {SCB_BENCH_ENABLE, SCB_BENCH_A_STEP, SCB_BENCH_B_STEP,
        SCB_BENCH_A_DIR, SCB_BENCH_B_DIR, SCB_BENCH_EM_CTRL};
    uint64_t mask = 0;
    /* Preload safe levels before changing output modes. Magnet stays OFF.
     * This test never initializes sensors/LEDs and never energizes EM_CTRL.
     */
    for (unsigned i = 0; i < sizeof(pins) / sizeof(pins[0]); ++i) {
        ESP_ERROR_CHECK(gpio_set_level((gpio_num_t)pins[i], pins[i] == SCB_BENCH_ENABLE));
        mask |= UINT64_C(1) << pins[i];
    }
    const gpio_config_t gpio = {.pin_bit_mask = mask, .mode = GPIO_MODE_OUTPUT};
    ESP_ERROR_CHECK(gpio_config(&gpio));
    esp_log_level_set("*", ESP_LOG_NONE);
    ESP_ERROR_CHECK(scb_transport_init());
    tx_queue = xQueueCreate(32, SCB_BENCH_LINE_CAPACITY); configASSERT(tx_queue);
    configASSERT(xTaskCreate(serial_writer, "motor_bench_tx", 3072, NULL, 4, NULL) == pdPASS);
    const ScbMotorPins motor_pins = {.step = {SCB_BENCH_A_STEP, SCB_BENCH_B_STEP},
        .dir = {SCB_BENCH_A_DIR, SCB_BENCH_B_DIR}, .enable = SCB_BENCH_ENABLE};
    scb_motor_bench_init(&bench, (ScbMotorIo){.write = write_pin}, motor_pins, output, NULL);
    vTaskPrioritySet(NULL, 10);
    TickType_t wake = xTaskGetTickCount();
    for (;;) {
        scb_motor_bench_tick(&bench, esp_timer_get_time());
        uint8_t bytes[64]; int n = scb_transport_read(bytes, sizeof(bytes));
        if (n > 0) scb_motor_bench_feed(&bench, bytes, (size_t)n, esp_timer_get_time());
        xTaskDelayUntil(&wake, pdMS_TO_TICKS(1));
    }
}
````

## S30 — esp32/bench/corexy_s3/main/CMakeLists.txt

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–3**. SHA-256: `9728441db6c9f58b85a6b222609c70039d26febeb05b6f8dc236e4609b363e98`.

````cmake
idf_component_register(SRCS "app_main.c" "motor_bench.c" INCLUDE_DIRS "." "../../../main"
                       REQUIRES motor_control esp_driver_gpio scb_transport esp_timer)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror)
````

## S31 — esp32/bench/corexy_s3/CMakeLists.txt

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–9**. SHA-256: `6d695ab462b0166c634a70113e6df84c3d6abdf617454cbfb88f69bcec9a3f61`.

````cmake
cmake_minimum_required(VERSION 3.16)
set(IDF_TARGET "esp32s3" CACHE STRING "SCB Master PCB V3 ESP32-S3 motor bench")
set(EXTRA_COMPONENT_DIRS "${CMAKE_CURRENT_LIST_DIR}/../../components")
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
set(COMPONENTS main)
project(scb_corexy_s3_bench)
if(NOT IDF_TARGET STREQUAL "esp32s3")
    message(FATAL_ERROR "This bench harness is wired for SCB Master PCB V3 ESP32-S3 only")
endif()
````

## S32 — esp32/bench/corexy_s3/sdkconfig.defaults

Snapshot/subsystem: Separate CoreXY component and bench (not production chess integration). Original lines **1–9**. SHA-256: `278b5e872f460805f0ed57e72ae8e1919369fab74dce4966033be9527e649308`.

````text
CONFIG_IDF_TARGET="esp32s3"
CONFIG_ESPTOOLPY_FLASHMODE_DIO=y
CONFIG_ESPTOOLPY_FLASHFREQ_40M=y
CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y
CONFIG_FREERTOS_HZ=1000
CONFIG_ESP_CONSOLE_NONE=y
CONFIG_LOG_DEFAULT_LEVEL_NONE=y
CONFIG_BOOTLOADER_LOG_LEVEL_NONE=y
CONFIG_ESP_MAIN_TASK_STACK_SIZE=8192
````

## S33 — pi5/app/ui_game.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–734**. SHA-256: `562a5758421fb878a60a3673465f73eb6cd8c58d63d7821483cab403686d6fb2`.

Definitions (original line numbers): `GameSession` L13–L734; `GameSession.__init__` L15–L69; `GameSession.guidance_enabled` L71–L79; `GameSession.guidance` L82–L84; `GameSession._clear_guidance` L86–L89; `GameSession._reset_guidance` L91–L96; `GameSession._cancel_guidance` L98–L102; `GameSession._publish_guidance` L104–L111; `GameSession._observe_guidance` L113–L149; `GameSession.fresh` L151–L153; `GameSession.synchronized` L155–L157; `GameSession.tick` L159–L172; `GameSession.clock_values` L174–L175; `GameSession.connection` L177–L184; `GameSession.prepare` L186–L248; `GameSession.check` L250–L258; `GameSession.start` L260–L278; `GameSession.on_board` L280–L310; `GameSession.event` L312–L335; `GameSession.set_guidance` L337–L362; `GameSession.set_automated_movement` L364–L370; `GameSession.set_coaching` L372–L381; `GameSession.computer_action` L383–L414; `GameSession.begin_motion` L416–L427; `GameSession.finish_motion` L429–L438; `GameSession.cancel_motion` L440–L441; `GameSession.commit` L443–L520; `GameSession.tick_clock_only` L522–L530; `GameSession.pause` L532–L542; `GameSession.resume` L544–L557; `GameSession.end` L559–L574; `GameSession._search_move` L576–L581; `GameSession.maybe_search` L583–L609; `GameSession.poll_search` L611–L657; `GameSession.board_correction` L659–L697; `GameSession.state` L699–L721; `GameSession.close` L723–L734.

````python
"""Authoritative physical-game state for the native UI, independent of widgets."""
from concurrent.futures import ThreadPoolExecutor
import time

from board_game import Game, expected_occupancy, occupancy, fen_board
from stockfish_engine import Stockfish
from ui_coach import request_ui_coaching
from position_presets import STANDARD_FEN

START_OCCUPANCY = 0xFFFF00000000FFFF


class GameSession:
    # 保存真实游戏状态；界面切页不会销毁这份状态。
    def __init__(self, store, *, now=time.monotonic, game_factory=Game, engine_factory=Stockfish,
                 coach_request=request_ui_coaching):
        self.store, self.now = store, now
        self.game_factory, self.engine_factory = game_factory, engine_factory
        self.initial_fen = STANDARD_FEN
        self.starting_position = "traditional"
        self.game = None
        self.engine = None
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-engine")
        self.coach_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-ai-coach")
        self.coach_request = coach_request
        self.coaching = {"w": False, "b": False}
        self.search_started = None
        self.search = None
        self.search_key = None
        self.search_role = None
        self.generation = 0
        self.connected = False
        self.mask = None
        self.board_at = None
        self.board_generation = 0
        self.committed_generation = -1
        self.ready = False
        self.verified = False
        self.active = self.paused = False
        self.game_id = None
        self.mode = "pvp"
        self.human = "w"
        self.minutes = 10
        self.white = self.black = None
        self.clocks = [None, None]
        self.last_tick = now()
        self.pending = None
        self.promotions = []
        self.restore = False
        self.computer_move = ""
        self.last_move = ""
        self.hint = ""
        self.message = "Connect the board to begin."
        self.result = "*"
        self.reason = ""
        self.hint_error = ""
        self.guidance_sides = {"w": False, "b": False}
        self.legal_source = ""
        self.legal_destinations = []
        self.ambiguous = False
        self.automated_movement = False
        self.motion_active = False
        self.motion_move = ""
        self.feedback_command = "LED_CLEAR"
        # Private occupancy evidence; never used to accept a move or infer identity.
        self._guide_position = None
        self._guide_mask = self._guide_at = None
        self._guide_candidate = ""
        self._guide_uncertain = False

    def guidance_enabled(self, *, preference=True):
        """Effective local guidance follows the authoritative side to move.

        preference=False permits tracking safe lift evidence while that player
        has guidance OFF; computer and coaching turns remain ineligible.
        """
        side = self.game.fen().split()[1] if self.game else "w"
        eligible = self.mode == "pvp" or (self.mode == "pvc" and side == self.human)
        return eligible and (self.guidance_sides[side] if preference else True)

    @property
    def guidance(self):
        # Compatibility state field: derived, never a second stored setting.
        return self.guidance_enabled()

    def _clear_guidance(self):
        self.legal_source, self.legal_destinations = "", []
        if self.feedback_command.startswith("GUIDE "):
            self.feedback_command = "LED_CLEAR"

    def _reset_guidance(self):
        self._guide_position = None
        self._guide_mask = self._guide_at = None
        self._guide_candidate = ""
        self._guide_uncertain = False
        self._clear_guidance()

    def _cancel_guidance(self):
        # Multiple lifts may be a capture: cancel visuals without setting restore/ambiguity.
        self._guide_candidate = ""
        self._guide_uncertain = True
        self._clear_guidance()

    def _publish_guidance(self):
        source = self._guide_candidate
        if not self.guidance or not source or self.legal_source == source:
            return
        self.legal_source = source
        self.legal_destinations = sorted({m[2:4] for m in self.game.legal_moves() if m[:2] == source})
        mask = sum(1 << ((int(sq[1])-1)*8 + ord(sq[0])-97) for sq in self.legal_destinations)
        self.feedback_command = f"GUIDE {mask:016X}"

    def _observe_guidance(self):
        # Keep evidence even with Guidance OFF so an explicit ON mid-lift can be safe.
        # These fields have no effect on validation, pending moves, records or clocks.
        if (not self.active or self.paused or self.motion_active or not self.guidance_enabled(preference=False) or
                not self.fresh() or self.restore or self.ambiguous or self.pending or self.promotions):
            self._reset_guidance()
            return
        fen = self.game.fen()
        position = (self.generation, fen)
        if position != self._guide_position:
            self._reset_guidance()
            self._guide_position = position
        board = fen_board(fen)
        expected = occupancy(board)
        continuous = self._guide_at is not None and self.now() - self._guide_at < 2.0
        if self.mask == expected:
            if self.guidance:
                self._clear_guidance()  # Never clears a MARK on a normal matching SCAN.
            self._guide_candidate = ""
            self._guide_uncertain = False
        else:
            missing = expected & ~self.mask
            single = missing and not (missing & (missing - 1)) and not (self.mask & ~expected)
            source = ""
            if single:
                index = missing.bit_length() - 1
                piece = board[index]
                if piece.isupper() == (fen.split()[1] == "w"):
                    source = chr(97 + index % 8) + str(index // 8 + 1)
            if (source and not self._guide_uncertain and continuous and
                    (self._guide_mask == expected or
                     (self._guide_mask == self.mask and self._guide_candidate == source))):
                self._guide_candidate = source
                self._publish_guidance()
            else:
                self._cancel_guidance()
        self._guide_mask, self._guide_at = self.mask, self.board_at

    def fresh(self):
        # 只有连接正常且两秒内收到棋盘数据，才把占用当作可用实况。
        return self.connected and self.board_at is not None and self.now() - self.board_at < 2.0

    def synchronized(self):
        # 比较传感器占用与逻辑局面；Hall 传感器不能区分棋子种类。
        return self.fresh() and self.game is not None and self.mask == occupancy(fen_board(self.game.fen()))

    def tick(self):
        # 按实际经过时间扣当前一方的时钟，并检查失联与搜索结果。
        now = self.now()
        elapsed = max(0.0, now - self.last_tick) * 1000
        self.last_tick = now
        if self.active and not self.paused and self.minutes:
            side = 0 if self.game.fen().split()[1] == "w" else 1
            self.clocks[side] = max(0.0, self.clocks[side] - elapsed)
            if not self.clocks[side]:
                # Clock expiry is measured; do not invent a FIDE result without material adjudication.
                self.pause("Time expired. End the game and record its result.")
        if self.active and not self.paused and not self.fresh():
            self.pause("Board data is stale. Reconnect and restore the current position.")
        self.poll_search()

    def clock_values(self):
        return tuple(None if value is None else max(0, round(value)) for value in self.clocks)

    def connection(self, connected):
        self.connected = connected
        if not connected:
            self._reset_guidance()
            self.ready = self.verified = False
            self.board_at = None
            if self.active and not self.paused:
                self.pause("Board disconnected. Reconnect and restore the current position.")

    def prepare(self, mode, white_id, black_id, human, minutes, guidance=None,
                coach_white=None, coach_black=None, *, starting_position="traditional", fen=None,
                guidance_white=None, guidance_black=None, guidance_human=None, automated_movement=False):
        # 检查设置和玩家，准备开局；这里只准备，不创建对局记录。
        if self.active or self.paused:
            raise ValueError("End the current game before preparing another")
        if mode not in {"pvp", "pvc", "coach"} or human not in {"w", "b"} or minutes not in {0, 5, 10}:
            raise ValueError("Invalid game settings")
        if any(value is not None and not isinstance(value, bool)
               for value in (guidance, guidance_white, guidance_black, guidance_human)):
            raise ValueError("Guidance must be on or off")
        if not isinstance(automated_movement, bool) or (automated_movement and mode != "pvc"):
            raise ValueError("Automated Movement is an ON/OFF preference for Vs computer only")
        if mode == "coach" and (not isinstance(coach_white, bool) or not isinstance(coach_black, bool)):
            raise ValueError("White and Black must each choose AI coaching ON or OFF")
        if mode == "pvc":
            player = self.store.player(white_id if human == "w" else black_id)
            computer = {"id": None, "name": "Stockfish"}
            white, black = (player, computer) if human == "w" else (computer, player)
        else:
            white, black = self.store.player(white_id), self.store.player(black_id)
            if white["id"] == black["id"]:
                raise ValueError("Choose two different saved players")
        if starting_position not in {"traditional", "custom"}:
            raise ValueError("Choose Traditional or Custom starting position")
        if starting_position == "custom" and not isinstance(fen, str):
            raise ValueError("Custom Mode requires a complete FEN")
        game = self.game_factory(fen=fen) if starting_position == "custom" else self.game_factory()
        if self.game:
            self.game.close()
        self.game = game
        self.initial_fen, self.starting_position = game.fen(), starting_position
        self.board_at = None  # A changed target requires a sensor report after preparation.
        if self.search:
            self.search.cancel()
            self.search = None
        self.generation += 1
        self.active = self.paused = False
        self.search_key = None
        self.mode, self.human, self.minutes = mode, human, minutes
        # Legacy prepare(guidance=...) still configures both PvP sides. New
        # callers send explicit per-player choices; only this dictionary stores them.
        self.guidance_sides = {"w": False, "b": False}
        if mode == "pvp":
            self.guidance_sides = {"w": bool(guidance) if guidance_white is None else guidance_white,
                                   "b": bool(guidance) if guidance_black is None else guidance_black}
        elif mode == "pvc":
            self.guidance_sides[human] = bool(guidance_human)
        self.automated_movement = automated_movement if mode == "pvc" else False
        self.motion_active, self.motion_move = False, ""
        self.feedback_command = "LED_CLEAR"
        self._reset_guidance()
        self.coaching = {"w": coach_white is True, "b": coach_black is True} if mode == "coach" else {"w": False, "b": False}
        self.legal_source, self.legal_destinations, self.ambiguous = "", [], False
        self.white, self.black = white, black
        self.ready = self.verified = False
        self.game_id = None
        self.last_move = self.computer_move = self.hint = self.hint_error = ""
        self.pending = None
        self.promotions = []
        self.restore = False
        self.result, self.reason = "*", ""
        self.message = "Arrange the selected starting position, then check the board."

    def check(self):
        # 开局检查要求新鲜整盘数据与所选初始局面的占用一致。
        if self.game is None or self.active:
            raise ValueError("Prepare a new game first")
        self.verified = False
        self.ready = self.fresh() and self.mask == occupancy(fen_board(self.initial_fen))
        self.message = ("Occupancy matches. Confirm the piece types and colors before starting."
                        if self.ready else "Starting occupancy does not match, or board data is unavailable.")
        return self.ready

    def start(self, verified):
        # 后台重新核对条件，保存对局记录后才启动时钟。
        if self.game is None or self.game.move_history or self.game_id is not None or self.active or not self.ready or not self.fresh() or self.mask != occupancy(fen_board(self.initial_fen)):
            raise ValueError("Check a fresh, matching starting board first")
        if verified is not True:
            raise ValueError("Confirm the physical piece types and colors")
        self.clocks = [self.minutes * 60000 if self.minutes else None] * 2
        status = self.game.status()
        result = ("0-1" if self.game.fen().split()[1] == "w" else "1-0") if status.startswith("Checkmate") else "1/2-1/2" if status and status != "Check." else "*"
        terminal = {"result": result, "reason": status} if result != "*" else {}
        self.game_id = self.store.start(self.white, self.black, self.mode, self.minutes, self.game.fen(), self.clock_values(), **terminal)
        self.result, self.reason = result, status
        self.verified = True
        self.active, self.paused = result == "*", False
        self.last_tick = self.now()
        self.message = status or ("White" if self.game.fen().split()[1] == "w" else "Black") + " to move. Play on the physical board."
        self.committed_generation = self.board_generation
        self._observe_guidance()
        self.maybe_search()

    def on_board(self, mask):
        # 收到整盘占用后更新时间，并尝试确认等待中的完整走法。
        if not isinstance(mask, int) or isinstance(mask, bool) or not 0 <= mask < (1 << 64):
            self.board_at = None
            self.ready = self.verified = False
            if self.active:
                self.pause("Invalid board data. Reconnect and check the current position.")
            raise ValueError("Invalid 64-square occupancy")
        self.mask = mask
        self.board_at = self.now()
        self.board_generation += 1
        if self.motion_active:
            self._reset_guidance()
            return  # 运动中的传感器变化只作实况，不作为玩家走法提交。
        if not self.active:
            if self.ready and mask != occupancy(fen_board(self.initial_fen)):
                self.ready = self.verified = False
            return
        if self.synchronized():
            if self.restore or self.legal_source:
                self.feedback_command = "LED_CLEAR"
            self.restore = False
            self.ambiguous = False
            self.legal_source, self.legal_destinations = "", []
            self.pending = None
            self.promotions = []
            if not self.paused:
                self.message = "Board synchronized."
        elif self.pending and not self.paused:
            self.commit(self.pending)
        self._observe_guidance()

    def event(self, payload):
        if not self.active or self.paused or self.motion_active or self.committed_generation == self.board_generation:
            return
        if self.restore or self.ambiguous:
            return  # 阻止后续抬起事件覆盖尚未解决的错误提示。
        if payload.startswith("MOVE "):
            self.commit(payload.split()[1])
        elif payload.startswith("AMBIGUOUS"):
            self._cancel_guidance()
            self.ambiguous = True
            self.pending = None
            self.legal_source, self.legal_destinations = "", []
            self.message = "Ambiguous board change. Finish the move, or use Confirm move."
        elif payload.startswith("LIFT"):
            parts = payload.split()
            source = parts[1] if len(parts) == 2 else ""
            if self.guidance:
                if self.fresh() and source and source == self._guide_candidate:
                    self._publish_guidance()  # BOARD already handled the same debounced lift.
                elif self._guide_candidate or not self.synchronized():
                    self._cancel_guidance()
            self.message = "Piece lifted. Complete the move on the board."
        elif payload.startswith("WAIT PLACE"):
            self._cancel_guidance()

    def set_guidance(self, enabled, side=None):
        # Legacy side-less PvP requests affect only the player currently to move.
        # PvC callers must explicitly address the human side, never the computer.
        if not isinstance(enabled, bool):
            raise ValueError("Guidance must be on or off")
        current = self.game.fen().split()[1] if self.game else "w"
        if side is None:
            if self.mode != "pvp":
                raise ValueError("Choose the human side explicitly for Vs computer guidance")
            side = current
        if not isinstance(side, str) or side not in {"w", "b"}:
            raise ValueError("Choose White or Black guidance")
        if self.mode != "pvp" and not (self.mode == "pvc" and side == self.human):
            raise ValueError("Local guidance is available only for human players outside AI Coaching")
        self.guidance_sides[side] = enabled
        if side != current:
            return  # Do not disturb the active guide, hint, or computer search.
        self.hint = self.hint_error = ""
        self.legal_source, self.legal_destinations = "", []
        if not enabled and self.search_role == "hint":
            self.search_key = None
        if not enabled:
            self._reset_guidance()
        else:
            self._observe_guidance()
        self.maybe_search()

    def set_automated_movement(self, enabled):
        """Preference only: never schedules a motor operation or changes gameplay."""
        if self.mode != "pvc" or not isinstance(enabled, bool):
            raise ValueError("Automated Movement is an ON/OFF preference for Vs computer only")
        if self.motion_active:
            raise ValueError("Wait for the physical movement to finish before changing this setting")
        self.automated_movement = enabled

    def set_coaching(self, side, enabled):
        # 两个玩家独立决定；关闭一方不会改变另一方的选择。
        if self.mode != "coach" or side not in {"w", "b"} or not isinstance(enabled, bool):
            raise ValueError("Choose White or Black AI coaching ON or OFF")
        self.coaching[side] = enabled
        if self.game and self.game.fen().split()[1] == side:
            self.hint = self.hint_error = ""
            if self.search_role == "coach":
                self.search_key = None
            self.maybe_search()

    def computer_action(self):
        """Describe manual steps and whether the optional motion interface may run."""
        if not self.computer_move or not self.game:
            return None
        move, board = self.computer_move, fen_board(self.game.fen())
        source = (int(move[1])-1)*8 + ord(move[0])-97
        target = (int(move[3])-1)*8 + ord(move[2])-97
        piece = board[source]
        steps = []
        removal = target if target in board else None
        if piece.lower() == "p" and source % 8 != target % 8 and removal is None:
            removal = target-8 if piece == "P" else target+8
        def name(square):
            return f"{chr(97 + square % 8)}{square // 8 + 1}"
        if removal is not None:
            steps.append(f"Remove the opponent's piece from {name(removal)}.")
        steps.append(f"Move your piece from {move[:2]} to {move[2:4]}.")
        coordinated = piece.lower() == "k" and abs(source-target) == 2
        if coordinated:
            rook_source = source // 8 * 8 + (7 if target > source else 0)
            rook_target = source + (1 if target > source else -1)
            steps.append(f"Move the rook from {name(rook_source)} to {name(rook_target)}.")
        replacement = {"q": "queen", "r": "rook", "b": "bishop", "n": "knight"}.get(move[4:])
        if replacement:
            steps.append(f"Replace the pawn on {move[2:4]} with a {replacement} of the same color.")
            steps.append("Confirm the replacement below after placing it.")
        else:
            steps.append("The game continues only after the sensed board matches.")
        return {"move": move, "source": move[:2], "destination": move[2:4], "steps": steps,
                "replacement": replacement, "execution": "manual",
                "placement_matches": self.fresh() and self.mask == expected_occupancy(self.game.fen(), move),
                "automatic_eligible": removal is None and not coordinated and not replacement}

    def begin_motion(self, move):
        # 只有已经校验的电脑普通走法，才可进入运动等待状态。
        action = self.computer_action()
        if (not self.active or self.paused or self.motion_active or not self.synchronized() or
                self.mode != "pvc" or self.game.fen().split()[1] == self.human or
                not action or move != action["move"] or not action["automatic_eligible"] or
                move not in self.game.legal_moves()):
            raise ValueError("Automatic motion requires a validated simple computer move and a synchronized board")
        self._reset_guidance()
        self.motion_active, self.motion_move = True, move
        self.feedback_command = "LED_CLEAR"
        self.message = "Automatic motion in progress. Human moves are blocked."

    def finish_motion(self, move, mask):
        # 调用方必须先收到 DONE，再取得请求之后新扫描的 SNAPSHOT。
        if not self.motion_active or self.motion_move != move or self.paused or move != self.computer_move:
            raise ValueError("The motion result is no longer valid")
        self.on_board(mask)
        self.motion_active, self.motion_move = False, ""
        if self.mask != expected_occupancy(self.game.fen(), move):
            self.pause("Motion completed but occupancy does not match. Restore the accepted position before resuming.")
            raise ValueError("Post-motion board mismatch")
        return self.commit(move)

    def cancel_motion(self):
        self.motion_active, self.motion_move = False, ""

    def commit(self, move, *, explicit=False):
        # 先查棋规与占用；数据库保存成功后才替换正式局面。
        self.tick_clock_only()
        accepted_at = self.last_tick
        if not self.active or self.paused or self.motion_active or not self.fresh() or self.restore:
            raise ValueError("Resume and synchronize the board before confirming a move")
        if self.ambiguous and not explicit:
            self.message = "Confirm the intended move before continuing."
            return False
        self._reset_guidance()
        legal = self.game.legal_moves()
        choices = [m for m in legal if m == move or (len(move) == 4 and m[:4] == move)]
        if not choices:
            self.pending = None
            self.restore = True
            if len(move) >= 4:
                self.feedback_command = f"MARK {move[:2]} {move[2:4]} ILLEGAL"
            self.message = "Illegal move. Restore the last accepted position; use View current position to check it."
            return False
        if len(choices) > 1:
            self.pending = move
            self.promotions = choices
            self.message = "Place the promoted piece, then choose Queen, Rook, Bishop or Knight."
            return False
        move = choices[0]
        if self.mode == "pvc" and self.game.fen().split()[1] != self.human:
            if not self.computer_move or move != self.computer_move:
                self.restore = True
                self.message = "Restore the board, then execute the displayed computer move."
                return False
        if len(move) == 5 and not explicit:
            self.pending = None
            self.promotions = choices
            self.message = "Place the indicated replacement piece and confirm it on screen."
            return False
        if expected_occupancy(self.game.fen(), move) != self.mask:
            # 模糊走法与替换棋子必须在摆好后重新人工确认，不能后台自动通过。
            self.pending = None if explicit or self.ambiguous else move
            self.message = "Waiting for the complete physical move."
            return False
        # Build a candidate first: a failed SQLite commit must not advance the live game.
        candidate = self.game_factory(fen=self.initial_fen) if self.starting_position == "custom" else self.game_factory()
        try:
            for prior in self.game.move_history:
                if not candidate.play(prior):
                    raise RuntimeError("Could not reconstruct the current position")
            if not candidate.play(move):
                raise ValueError("Rules rejected this move")
            status = candidate.status()
            result = "*"
            if status.startswith("Checkmate"):
                result = "0-1" if candidate.fen().split()[1] == "w" else "1-0"
            elif status and status != "Check.":
                result = "1/2-1/2"
            self.store.move(self.game_id, len(candidate.move_history), move, candidate.fen(), self.clock_values(), result, status)
        except BaseException:
            candidate.close()
            self.pause("Move was not saved. Restore the board before resuming.")
            self.restore = True
            raise
        self.game.close()
        self.game = candidate
        self.last_move, self.pending = move, None
        self.ambiguous = False
        self.legal_source, self.legal_destinations = "", []
        self.promotions = []
        self.computer_move = self.hint = self.hint_error = ""
        self.committed_generation = self.board_generation
        self.result, self.reason = result, status
        self.message = status or "Move accepted."
        self.feedback_command = f"MARK {move[:2]} {move[2:4]} LEGAL"
        if result != "*":
            self.active = self.ready = self.verified = False
            self.feedback_command = "LED_CLEAR"
        self.last_tick = accepted_at
        self._observe_guidance()
        self.maybe_search()
        return True

    def tick_clock_only(self):
        # A command received between timer ticks must charge elapsed time to the old turn.
        now = self.now()
        if self.active and not self.paused and self.minutes:
            i = 0 if self.game.fen().split()[1] == "w" else 1
            self.clocks[i] = max(0.0, self.clocks[i] - max(0.0, now - self.last_tick) * 1000)
            if not self.clocks[i]:
                self.pause("Time expired. End the game and record its result.")
        self.last_tick = now

    def pause(self, reason="Game paused."):
        # 停止游戏计时并保存状态；传感器通信仍继续。
        if not self.active:
            raise ValueError("There is no active game")
        self._reset_guidance()
        if not self.paused:
            self.paused = True
            self.store.checkpoint(self.game_id, self.clock_values(), "paused", reason)
        if self.feedback_command.startswith("GUIDE "):
            self.feedback_command = "LED_CLEAR"
        self.message = reason

    def resume(self):
        # 实体棋盘恢复到当前逻辑局面后才能继续。
        if not self.active or not self.paused or self.motion_active or not self.synchronized():
            raise ValueError("Restore the current position and reconnect before resuming")
        if self.minutes and any(value <= 0 for value in self.clocks):
            raise ValueError("A clock has expired. End the game and record its result")
        self.store.checkpoint(self.game_id, self.clock_values(), "active")
        self.paused = False
        self.pending = None
        self.restore = self.ambiguous = False
        self.last_tick = self.now()
        self.message = "Game resumed."
        self._observe_guidance()
        self.maybe_search()

    def end(self, result="*"):
        # 保存结束状态；* 表示未指定结果，不是和棋。
        if not self.active:
            raise ValueError("There is no active game")
        if result not in {"*", "1-0", "0-1", "1/2-1/2"}:
            raise ValueError("Invalid game result")
        self.tick_clock_only()
        reason = "Ended by players" if result == "*" else "Result confirmed by players"
        self.store.checkpoint(self.game_id, self.clock_values(), "completed", reason, result)
        self.active = self.paused = self.ready = self.verified = False
        self.result, self.reason, self.message = result, reason, reason
        self.generation += 1
        self.pending = None
        self.promotions = []
        self.feedback_command = "LED_CLEAR"
        self._reset_guidance()

    def _search_move(self, fen, legal, history, initial_fen=None):
        if self.engine is None:
            self.engine = self.engine_factory()
        if initial_fen is not None:
            return self.engine.best_move(fen, legal, 2000, history, initial_fen=initial_fen)
        return self.engine.best_move(fen, legal, 2000, history)

    def maybe_search(self, force_hint=False):
        # 将电脑走法或提示计算交给工作线程，避免阻塞通信。
        if not self.active or self.paused or self.motion_active or not self.synchronized() or self.search:
            return
        if self.hint_error and not force_hint:
            return
        computer = self.mode == "pvc" and self.game.fen().split()[1] != self.human
        coach = self.mode == "coach" and self.coaching[self.game.fen().split()[1]]
        if self.mode == "pvc" and not computer:
            return
        if not computer and not coach and not (self.mode == "pvp" and force_hint):
            return
        if computer and self.computer_move:
            return
        if not computer and self.hint and not force_hint:
            return
        fen = self.game.fen()
        self.search_key = (self.generation, fen)
        self.search_role = "computer" if computer else "coach" if coach else "hint"
        self.search_started = self.now()
        if coach:
            self.search = self.coach_worker.submit(self.coach_request, fen, tuple(self.game.legal_moves()))
        else:
            self.search = self.worker.submit(self._search_move, fen, tuple(self.game.legal_moves()), tuple(self.game.move_history),
                                             self.initial_fen if self.starting_position == "custom" else None)
        self.hint_error = ""
        self.message = "AI coach is thinking. You can keep playing." if coach else "Stockfish is thinking. Board input remains active."

    def poll_search(self):
        # 只采用仍对应当前对局和局面的结果，丢弃过期搜索。
        if self.search and self.search_role == "coach" and not self.search.done() and self.now() - self.search_started >= 10:
            self.search.cancel()
            self.search = None
            if self.search_key == (self.generation, self.game.fen()) and self.coaching[self.game.fen().split()[1]]:
                self.hint_error = "AI coaching timed out. Check the connection and retry."
                self.message = "AI coaching unavailable. Both players can continue."
        if not self.search or not self.search.done() or self.paused:
            return
        future, key, role = self.search, self.search_key, self.search_role
        self.search = None
        try:
            answer = future.result()
            move = answer.move if role == "coach" else answer
        except Exception as exc:
            if role != "coach" and self.engine:
                self.engine.close()
                self.engine = None
            if self.active and key == (self.generation, self.game.fen()):
                self.hint_error = str(exc)
                self.message = "AI coaching unavailable. Both players can continue; open AI coaching to retry." if role == "coach" else "Stockfish unavailable. Check engine installation, then retry Hint."
            return
        if not self.active or key != (self.generation, self.game.fen()):
            return
        if role == "coach" and not self.coaching[self.game.fen().split()[1]]:
            return
        if move not in self.game.legal_moves():
            self.hint_error = "AI coach returned an invalid move" if role == "coach" else "Engine returned an invalid move"
            self.message = "Advice rejected. Open AI coaching or Hint to retry."
            return
        if role == "computer":
            self.computer_move = move
            self.message = f"Computer move: {move}. Execute it on the physical board."
        elif role == "coach":
            side = "White" if self.game.fen().split()[1] == "w" else "Black"
            self.hint = f"AI coaching [{side}] / {move[:2]} - {move[2:]}\n{answer.hint}"
            self.message = "AI coaching ready. The suggestion is optional; play your own move."
        else:
            if not self.guidance:
                return
            names = {"p": "pawn", "n": "knight", "b": "bishop", "r": "rook", "q": "queen", "k": "king"}
            board = fen_board(self.game.fen())
            source = (int(move[1]) - 1) * 8 + ord(move[0]) - 97
            piece = names[board[source].lower()]
            self.hint = f"Stockfish recommends {piece} {move[:2]} - {move[2:4]}" + (f", promote to {names[move[4]]}." if len(move) == 5 else ".")
            self.message = "Hint ready. Choose your own move on the board."

    def board_correction(self):
        # 根据最后接受的局面（或等待完成的合法走法）逐格说明占用差异。
        # 只报告缺少或多出棋子的坐标，不判断棋种或颜色。
        if not self.active or self.motion_active or not (self.restore or self.paused or self.pending or self.ambiguous):
            return None
        if not self.fresh() or self.game is None:
            return {"available": False, "missing": [], "unexpected": [],
                    "text": "Board data unavailable. Reconnect and scan before correcting the position."}
        target = fen_board(self.game.fen())
        expected = occupancy(target)
        completing = bool(self.pending and not self.restore and not self.paused)
        if completing:
            expected = expected_occupancy(self.game.fen(), self.pending)
        missing, unexpected, steps = [], [], []
        for q in range(64):
            name = chr(97+q%8)+str(q//8+1)
            if (expected >> q) & 1 and not (self.mask >> q) & 1:
                missing.append(name)
                # 只显示坐标，不推断或要求具体棋种。
                if completing:
                    steps.append(f"{name}: missing piece - complete the displayed move to this square.")
                else:
                    steps.append(f"{name}: missing piece - place a piece on {name}.")
            elif (self.mask >> q) & 1 and not (expected >> q) & 1:
                unexpected.append(name)
                steps.append(f"{name}: unexpected piece - remove the piece from {name}.")
        if not steps:
            return None
        ambiguous = self.ambiguous and not self.restore and not self.paused
        title = ("Finish the requested move:" if completing else
                 "Differences from the last accepted position:" if ambiguous else
                 "Restore the last accepted position:")
        text = title+"\n"+"\n".join(steps)+"\nSensors check occupancy only; confirm piece types and colors yourself."
        if ambiguous:
            text += "\nRestore these squares, or finish the move and use Confirm move for validation."
        elif not completing:
            text += "\nPlay remains blocked until the board matches. If paused, press Resume after correction."
        return {"available": True, "target": "pending_move" if completing else "accepted_position",
                "missing": missing, "unexpected": unexpected, "text": text}

    def state(self):
        # 整理 UI 需要的状态；这里返回数据，不直接修改界面控件。
        return {"active": self.active, "paused": self.paused, "ready": self.ready and self.fresh(),
                "verified": self.verified, "synced": self.synchronized(), "restore": self.restore,
                "board_correction": self.board_correction(),
                "game_id": self.game_id, "mode": self.mode, "minutes": self.minutes,
                "initial_fen": self.initial_fen, "starting_position": self.starting_position,
                "fen": self.game.fen() if self.game else "", "white": self.white["name"] if self.white else "",
                "black": self.black["name"] if self.black else "", "white_ms": self.clock_values()[0],
                "black_ms": self.clock_values()[1], "last_move": self.last_move, "computer_move": self.computer_move,
                "hint": self.hint, "thinking": bool(self.search and not self.search.done()), "message": self.message,
                "result": self.result, "reason": self.reason, "promotions": self.promotions,
                "guidance": self.guidance,
                "guidance_white": self.guidance_sides["w"], "guidance_black": self.guidance_sides["b"],
                "guidance_human": self.mode == "pvc" and self.guidance_sides[self.human], "human": self.human,
                "legal_source": self.legal_source,
                "automated_movement": self.automated_movement,
                "motion_active": self.motion_active, "motion_move": self.motion_move,
                "coach_white": self.coaching["w"], "coach_black": self.coaching["b"],
                "coaching_enabled": self.mode == "coach" and self.game is not None and self.coaching[self.game.fen().split()[1]],
                "legal_destinations": self.legal_destinations, "ambiguous": self.ambiguous,
                "computer_action": self.computer_action(), "game_status": self.game.status() if self.game else "",
                "moves": self.game.move_history[-8:] if self.game else []}

    def close(self):
        self._reset_guidance()
        if self.active:
            self.tick_clock_only()
            self.store.checkpoint(self.game_id, self.clock_values(), "interrupted", "UI service stopped")
            self.active = False
        self.worker.shutdown(wait=True, cancel_futures=True)
        self.coach_worker.shutdown(wait=True, cancel_futures=True)
        if self.engine:
            self.engine.close()
        if self.game:
            self.game.close()
````

## S34 — pi5/app/ui_service.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–702**. SHA-256: `1a7be28bb3b05468b8b8cdbad872fc2a423595367d0c2ba8edf6d057d0a1b555`.

Definitions (original line numbers): `socket_path` L31–L36; `ports` L39–L45; `fields` L48–L49; `UiCore` L53–L568; `UiCore.__init__` L54–L87; `UiCore.automatic_movement_readiness` L89–L99; `UiCore.stop_motion` L101–L108; `UiCore.latch_fault` L110–L117; `UiCore.feedback_update` L119–L136; `UiCore.submit` L138–L143; `UiCore.handle` L145–L320; `UiCore.handle_led_diagnostic` L322–L350; `UiCore.poll_board` L352–L373; `UiCore.update` L375–L503; `UiCore.state` L505–L536; `UiCore.controller_lost` L538–L544; `UiCore.close` L546–L568; `Server` L571–L682; `Server.__init__` L573–L595; `Server.send` L597–L602; `Server.drop` L604–L611; `Server.run` L613–L669; `Server.now` L672–L673; `Server.close` L675–L682; `main` L685–L698.

````python
"""Local Unix-socket service connecting native UI, SQLite, chess rules and MCU.

Manual execution is the default. Automatic execution requires explicit runtime
opt-in and a user request. All rules/database mutations stay on the state loop.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
from pathlib import Path
import queue
import re
import selectors
import signal
import socket
import time
import threading

from game_store import GameStore
from scb_link import ScbLink, DeviceError
from board_coordinates import BoardCoordinateLink
from ui_game import GameSession
from ui_hardware import execute_motion, reset_fault, stopped_status, fresh_snapshot
from led_diagnostics import LedDiagnostics
from position_presets import PRESETS, validate_position
from user_position_presets import UserPositionPresets


def socket_path():
    # 本机进程间通道的文件路径，不是网络地址或 USB 设备路径。
    if os.environ.get("SCB_UI_SOCKET"):
        return Path(os.environ["SCB_UI_SOCKET"])
    base = Path(os.environ.get("XDG_RUNTIME_DIR") or Path.home() / ".local" / "share" / "scb")
    return base / "scb-ui.sock"


def ports():
    try:
        from serial.tools import list_ports
        return [{"port": p.device, "description": p.description or p.device}
                for p in list_ports.comports() if p.vid is not None][:8]
    except ImportError:
        return []


def fields(frame):
    return dict(token.split("=", 1) for token in frame.payload.split() if "=" in token)



class UiCore:
    def __init__(self, store, *, link_factory=None, session=None, now=time.monotonic, automatic_motion=None, preset_store=None):
        self.store, self.now = store, now
        self.presets = preset_store if preset_store is not None else UserPositionPresets(store.path.parent / "position_presets.json")
        self.session = session or GameSession(store, now=now)
        self.link_factory = link_factory or (lambda port: BoardCoordinateLink(ScbLink.open(port, exclusive=True)))
        self.link = None
        self.io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-usb")
        self.job = None
        self.job_kind = None
        self.motion_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-motion")
        self.led_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-led")
        self.led_diagnostics = LedDiagnostics(self.led_io, now)
        self.stop_io = ThreadPoolExecutor(max_workers=1, thread_name_prefix="scb-stop")
        self.stop_job = None
        self.motion_job = self.led_job = None
        self.motion_cancel = threading.Event()
        self.motion_context = None
        self.led_sent = None
        self.led_context = None
        self.automatic_motion = (os.environ.get("SCB_AUTOMATIC_MOTION") == "1"
                                 if automatic_motion is None else automatic_motion)
        settings = store.board_settings()
        self.port = settings["port"]
        self.available_ports = []
        self.last_ports = -10.0
        self.last_poll = -10.0
        self.fault, self.notice = "", ""
        self.check_after = None
        self.board_status = {}
        self.scan_timing = {}
        self.scan_round_trip_ms = None
        self.sensor_rows = {}
        self.diagnostic_error = ""
        self.board_barrier = 0.0

    def automatic_movement_readiness(self):
        """Read-only capability gate, deliberately closed pending hardware review.

        STATUS origin/steps and SCB_AUTOMATIC_MOTION are necessary legacy gates,
        not evidence of integrated CoreXY, calibration or collision-free paths.
        No runtime request or environment variable can assert these verifications.
        """
        return {"ready": False, "runtime_opt_in": bool(self.automatic_motion),
                "calibration_verified": False, "path_clearance_verified": False,
                "motion_integration_verified": False,
                "reason": "Not ready: hardware setup and movement paths need verification. Follow the manual move instructions."}

    def stop_motion(self):
        # STOP uses the short-request worker, so a long MOVE wait cannot delay it.
        if self.motion_job or self.session.motion_active:
            self.motion_cancel.set()
            self.session.cancel_motion()
            if self.link and (not self.stop_job or self.stop_job.done()):
                link = self.link
                self.stop_job = self.stop_io.submit(lambda: link.request("STOP", timeout=0.6))

    def latch_fault(self, reason):
        self.fault = str(reason)
        self.led_diagnostics.stop(exit_mode=True)
        self.check_after = None
        self.session.ready = False
        self.stop_motion()
        if self.session.active:
            self.session.pause(f"Board fault: {reason}. Resolve it, reset fault, then Resume.")

    def feedback_update(self):
        if self.led_job and self.led_job.done():
            job, context = self.led_job, self.led_context
            self.led_job = self.led_context = None
            try:
                job.result()
                if context[0] is self.link:
                    self.led_sent = context[1]
            except Exception as exc:
                if context[0] is self.link:
                    self.latch_fault(f"LED feedback failed: {exc}")
        if self.led_diagnostics.owned:
            return  # Drain previous normal feedback, but never compete with diagnostic ownership.
        desired = self.session.feedback_command
        if self.link and not self.led_job and desired != self.led_sent and not self.fault:
            link = self.link
            self.led_context = (link, desired)
            self.led_job = self.led_io.submit(lambda: link.request(desired, timeout=0.4))

    def submit(self, kind, operation):
        # USB 请求可能等待回复，交给单独线程，主循环继续处理状态。
        if self.job:
            raise ValueError("USB operation in progress. Please wait.")
        self.job_kind = kind
        self.job = self.io.submit(operation)

    def handle(self, request):
        # 接收 UI 的 JSON 命令，分发给棋盘连接或游戏状态模块。
        cmd = request.get("cmd")
        if isinstance(cmd, str) and cmd.startswith("led_diag_"):
            return self.handle_led_diagnostic(request)
        if self.led_diagnostics.owned and cmd in {"prepare", "start", "resume", "execute_computer", "commit", "confirm_computer"}:
            raise ValueError("Exit LED diagnostics and wait for an acknowledged clear before gameplay")
        if cmd in {"preset_list", "preset_save", "preset_rename", "preset_delete"}:
            operation = cmd.removeprefix("preset_")
            try:
                if cmd == "preset_list":
                    payload = self.presets.page(request.get("section", "builtin"), request.get("offset", 0))
                elif cmd == "preset_save":
                    payload = self.presets.save(request.get("name"), request.get("fen"))
                elif cmd == "preset_rename":
                    payload = self.presets.rename(request.get("id"), request.get("name"))
                else:
                    payload = self.presets.delete(request.get("id"), request.get("confirmed"))
                return dict(type="presets", operation=operation, request_id=request.get("request_id"), success=True, **payload)
            except (OSError, ValueError, RuntimeError) as exc:
                return dict(type="presets", operation=operation, request_id=request.get("request_id"), success=False, error=str(exc))
        if cmd == "position_validate":
            try:
                result = validate_position(request.get("fen"))
                return dict(type="position", valid=True, revision=request.get("revision"), requested_fen=request.get("fen"), **result)
            except (ValueError, RuntimeError) as exc:
                return dict(type="position", valid=False, revision=request.get("revision"), requested_fen=request.get("fen"), error=str(exc))
        if cmd == "position_edit":
            if self.session.active or self.session.paused:
                raise ValueError("End the current game before changing the starting position")
            self.session.ready = self.session.verified = False
            # 编辑目标不等于实体传感器数据失效：保留仍新鲜的占用供红框比较。
            # 正式 prepare/check 仍要求新的扫描和身份确认，不能绕过开局门槛。
            self.last_poll = -10.0
            return None
        self.session.tick_clock_only()
        self.notice = ""
        if cmd == "connect":
            if self.link or (self.job and self.job_kind == "connect"):
                return None
            port = request.get("port", "") or os.environ.get("SCB_SERIAL_PORT", "")
            if not port and len(self.available_ports) == 1:
                port = self.available_ports[0]["port"]
            if not isinstance(port, str) or not port.startswith("/dev/") or len(port) > 128 or any(ord(c) < 32 for c in port):
                raise ValueError("Choose a USB serial port in board setup")
            self.port = port
            self.store.save_board_port(port)
            self.session.message = "Connecting to board..."
            self.submit("connect", lambda: self.link_factory(port))
        elif cmd == "disconnect":
            if not self.link or (self.job and self.job_kind == "disconnect"):
                return None
            if self.job:
                raise ValueError("USB operation in progress. Please wait.")
            self.latch_fault("USB disconnected")
            old, self.link = self.link, None
            self.session.connection(False)
            self.check_after = None
            self.board_status, self.scan_timing, self.sensor_rows = {}, {}, {}
            self.scan_round_trip_ms = None
            if old:
                self.submit("disconnect", old.close)
        elif cmd == "prepare":
            if self.motion_job:
                raise ValueError("Wait for motion to stop before preparing another game")
            self.session.prepare(request.get("mode"), request.get("white_id"), request.get("black_id"),
                                 request.get("human", "w"), request.get("minutes"), request.get("guidance"),
                                 request.get("coach_white"), request.get("coach_black"),
                                 starting_position=request.get("starting_position", "traditional"), fen=request.get("fen"),
                                 guidance_white=request.get("guidance_white"), guidance_black=request.get("guidance_black"),
                                 guidance_human=request.get("guidance_human"),
                                 automated_movement=request.get("automated_movement", False))
        elif cmd == "scan":
            if not self.link:
                raise ValueError("Connect the board before scanning")
            self.diagnostic_error = ""
            self.submit("poll", lambda: self.poll_board(diagnostics=True))
        elif cmd == "guidance":
            self.session.set_guidance(request.get("enabled"), side=request.get("side"))
        elif cmd == "automated_movement":
            if self.motion_job or (self.stop_job and not self.stop_job.done()):
                raise ValueError("Wait for physical movement and stopping to finish before changing this setting")
            self.session.set_automated_movement(request.get("enabled"))
        elif cmd == "coaching":
            self.session.set_coaching(request.get("side"), request.get("enabled"))
        elif cmd == "check":
            if not self.link:
                raise ValueError("Connect the board in game setup first")
            if self.job:
                raise ValueError("USB operation in progress. Please try again shortly.")
            if self.session.game is None or self.session.active:
                raise ValueError("Prepare a new game first")
            self.session.ready = self.session.verified = False
            self.check_after = self.session.board_generation
            self.session.message = "Checking a fresh full-board occupancy frame..."
            self.submit("poll", self.poll_board)
        elif cmd == "start":
            if self.session.active:
                return None
            if self.fault:
                raise ValueError("Resolve the board fault and use Reset fault before starting")
            self.session.start(request.get("verified"))
        elif cmd == "pause":
            if self.session.motion_active:
                self.latch_fault("Motion interrupted by Pause")
            self.session.pause()
        elif cmd == "resume":
            if self.session.active and not self.session.paused:
                return None
            if self.fault:
                raise ValueError("Resolve the board fault and use Reset fault before resuming")
            if not self.link or self.motion_job:
                raise ValueError("Reconnect and wait for motion to stop before resuming")
            if self.job and self.job_kind == "resume":
                return None
            link = self.link
            def verify_resume():
                stopped_status(link)
                mask = fresh_snapshot(link)
                stopped_status(link)
                return mask
            self.submit("resume", verify_resume)
        elif cmd == "reset_fault":
            if not self.link or self.motion_job:
                raise ValueError("Reconnect and wait for motion to stop before resetting faults")
            link = self.link
            self.submit("reset_fault", lambda: reset_fault(link))
        elif cmd == "execute_computer":
            if not self.session.automated_movement:
                raise ValueError("Automated Movement is OFF; follow the manual move instructions")
            readiness = self.automatic_movement_readiness()
            if not readiness["ready"]:
                raise ValueError(readiness["reason"])
            if not self.automatic_motion:
                raise ValueError("Automatic motion is not enabled; execute the move manually")
            if self.fault or not self.link or self.motion_job or self.job:
                raise ValueError("Resolve faults and wait for board operations to finish")
            move = request.get("move")
            self.session.begin_motion(move)
            self.motion_cancel = threading.Event()
            self.motion_context = (self.link, self.session.generation, move)
            self.motion_job = self.motion_io.submit(execute_motion, self.link, move, self.motion_cancel)
        elif cmd == "end":
            if not self.session.active and self.session.game_id:
                return None
            if self.session.motion_active:
                self.latch_fault("Motion interrupted by End game")
            self.session.end(request.get("result", "*"))
        elif cmd == "hint":
            if not self.session.active or self.session.paused or not self.session.synchronized():
                raise ValueError("Resume and synchronize the current board before requesting a hint")
            if self.session.mode == "pvc":
                raise ValueError("Stockfish Hint is not available in Vs computer mode")
            if self.session.mode == "coach":
                if not self.session.coaching[self.session.game.fen().split()[1]]:
                    raise ValueError("The current player has AI coaching OFF")
            else:
                self.session.set_guidance(True)
            self.session.maybe_search(force_hint=True)
        elif cmd == "confirm_computer":
            move = request.get("move")
            if not self.session.computer_move or move != self.session.computer_move:
                raise ValueError("The requested computer move has changed")
            self.session.commit(move, explicit=True)
        elif cmd == "commit":
            move = request.get("move", "")
            if not isinstance(move, str) or not re.fullmatch(r"[a-h][1-8][a-h][1-8][qrbn]?", move):
                raise ValueError("Enter a UCI move such as e2e4 or e7e8q")
            self.session.commit(move, explicit=True)
        elif cmd == "history":
            return self.store.history(request.get("offset", 0))
        elif cmd == "review":
            return self.store.review(request.get("game_id"), request.get("ply", 0))
        elif cmd not in {"state", "ports"}:
            raise ValueError("Unknown UI command")
        return None

    def handle_led_diagnostic(self, request):
        """Diagnostic namespace: no GameSession mutator, clock tick or store write."""
        cmd = request.get("cmd")
        diagnostic = self.led_diagnostics
        if cmd in {"led_diag_exit", "led_diag_stop", "led_diag_clear"}:
            diagnostic.stop(exit_mode=cmd == "led_diag_exit")
            return None
        if (self.session.active or self.session.paused or self.motion_job or self.session.motion_active
                or self.stop_job or self.fault):
            raise ValueError("LED diagnostics unavailable: end the game and resolve board faults first")
        if not self.link:
            raise ValueError("Connect the board in Sensor Test first")
        if cmd == "led_diag_enter":
            diagnostic.enter(request.get("mode"), self.link)
        elif cmd in {"led_diag_start", "led_diag_restart"}:
            if not diagnostic.owned:
                diagnostic.enter("auto", self.link)
            diagnostic.start()
        elif cmd == "led_diag_pause":
            diagnostic.pause()
        elif cmd == "led_diag_resume":
            diagnostic.resume()
        elif cmd == "led_diag_manual":
            diagnostic.manual(request.get("square"), request.get("color"))
        elif cmd == "led_diag_pattern":
            diagnostic.load(request.get("pattern"))
        else:
            raise ValueError("Unknown LED diagnostic command")
        return None

    def poll_board(self, diagnostics=False):
        # 只请求对局需要的整盘数据和状态；MCU 持续独立扫描。
        result = {"owned_motion": self.session.motion_active}
        started = time.monotonic()
        try:
            self.link.request("SCAN", timeout=0.6)
        except DeviceError as exc:
            if str(exc) != "NOT_READY":
                raise
        result["round_trip_ms"] = round((time.monotonic() - started) * 1000, 3)
        result["status"] = fields(self.link.request("STATUS", timeout=0.6))
        if diagnostics:
            # MCU 扫描周期和 USB 往返时间是两个独立测量，不把它们混为一谈。
            try:
                raw = fields(self.link.request("TIMING", timeout=0.6))
                result["timing"] = {k: int(raw[k]) for k in
                                    ("frames", "frame_us", "max_us", "misses", "debounce_us")}
                if any(v < 0 for v in result["timing"].values()):
                    raise ValueError("Invalid timing counters")
            except (DeviceError, ValueError, KeyError) as exc:
                result["diagnostic_error"] = f"Scan timing unavailable: {exc}"
        return result

    def update(self):
        # 收取 USB 任务结果和 MCU 事件，再推进游戏时钟与提示。
        now = self.now()
        if now - self.last_ports > 2:
            self.available_ports = ports()
            configured = os.environ.get("SCB_SERIAL_PORT", "")
            if configured.startswith("/dev/") and Path(configured).exists() and not any(p["port"] == configured for p in self.available_ports):
                self.available_ports.insert(0, {"port": configured, "description": "Configured board port"})
            self.last_ports = now
        if self.job and self.job.done():
            future, kind = self.job, self.job_kind
            self.job = self.job_kind = None
            try:
                result = future.result()
                if kind == "connect":
                    self.link = result
                    self.session.connection(True)
                    self.session.message = "Board connected. Waiting for a full scan."
                    self.last_poll = -10.0
                    self.sensor_rows, self.scan_timing, self.board_status = {}, {}, {}
                    self.scan_round_trip_ms = None
                    self.diagnostic_error = ""
                    self.led_sent = None
                    if self.fault:
                        self.session.message = "Reconnected. Fault remains latched; resolve it and use Reset fault."
                elif kind == "poll":
                    self.board_status = result["status"]
                    self.scan_round_trip_ms = result["round_trip_ms"]
                    if "timing" in result or "diagnostic_error" in result:
                        self.scan_timing = result.get("timing", {})
                        self.diagnostic_error = result.get("diagnostic_error", "")
                    fault = result["status"].get("fault", "NONE")
                    if fault != "NONE":
                        self.latch_fault(fault)
                    if not result.get("owned_motion") and not self.session.motion_active and any(result["status"].get(key) == "1" for key in ("armed", "moving", "magnet")):
                        self.latch_fault("Unexpected active actuators")
                        self.submit("stop", lambda: self.link.request("STOP", timeout=0.6))
                elif kind in {"reset_fault", "resume"}:
                    mask, self.board_barrier = result
                    self.session.on_board(mask)
                    if self.session.game and not self.session.synchronized():
                        raise ValueError("Restore the accepted board position before reset or resume")
                    if kind == "reset_fault":
                        self.fault = ""
                        self.led_sent = None
                        self.session.message = "Fault reset verified; outputs are off. Press Resume to continue."
                    else:
                        self.session.resume()
            except Exception as exc:
                self.notice = f"Board communication failed: {exc}"
                self.latch_fault(str(exc))
                self.check_after = None
                if self.link and kind not in {"reset_fault", "resume"}:
                    old, self.link = self.link, None
                    try:
                        old.close()
                    except Exception:
                        pass
                if not self.link:
                    self.session.connection(False)
        if self.stop_job and self.stop_job.done():
            job, self.stop_job = self.stop_job, None
            try:
                job.result()
            except Exception as exc:
                self.notice = f"STOP not acknowledged: {exc}. Check actuator power and reconnect."
        if self.link:
            if self.link._failure:
                self.latch_fault("USB disconnected")
                self.notice = "Board disconnected. Reconnect in game setup."
                old, self.link = self.link, None
                old.close()
                self.session.connection(False)
            else:
                for _ in range(256):
                    try:
                        frame = self.link.events.get_nowait()
                    except queue.Empty:
                        break
                    try:
                        if frame.kind in {"BOARD", "EVENT", "SENSOR"} and frame.received_at <= self.board_barrier:
                            continue  # 已由更新的、请求关联的扫描覆盖，不能倒退到旧棋盘。
                        if frame.kind == "BOARD":
                            if not re.fullmatch(r"[0-9a-fA-F]{16}", frame.payload):
                                self.session.board_at = None
                                self.latch_fault("Invalid board data")
                                raise ValueError("Invalid board data")
                            raw = int(frame.payload, 16)
                            self.session.on_board(raw)
                            if self.check_after is not None and self.session.board_generation > self.check_after:
                                self.session.check()
                                self.check_after = None
                        elif frame.kind == "EVENT":
                            self.session.event(frame.payload)
                        elif frame.kind == "SENSOR":
                            row = fields(frame)
                            if re.fullmatch(r"[01]{3}", row.get("mux", "")) and re.fullmatch(r"[01]{8}", row.get("inputs", "")):
                                self.sensor_rows[row["mux"]] = row
                        elif frame.kind == "HELLO":
                            self.session.ready = False
                            if self.session.active:
                                self.latch_fault("Board restarted")
                        elif frame.kind == "FAULT":
                            self.latch_fault(frame.payload)
                    except Exception as exc:
                        self.notice = str(exc)
                if not self.job and now - self.last_poll >= 1.0:
                    self.last_poll = now
                    self.submit("poll", self.poll_board)
        if self.motion_job and self.motion_job.done():
            job, context = self.motion_job, self.motion_context
            self.motion_job = self.motion_context = None
            try:
                mask, barrier = job.result()
                if (context[0] is not self.link or context[1] != self.session.generation or
                        self.motion_cancel.is_set() or self.fault):
                    raise ValueError("Interrupted motion cannot advance the game")
                self.board_barrier = barrier
                self.session.finish_motion(context[2], mask)
            except Exception as exc:
                self.session.cancel_motion()
                self.latch_fault(str(exc))
        self.session.tick()
        if self.session.motion_active and (self.session.paused or not self.session.active):
            self.latch_fault("Motion interrupted by game pause or expiry")
        if self.session.active and not self.session.paused:
            self.session.maybe_search()
        self.feedback_update()
        self.led_diagnostics.update(self.link, normal_busy=self.led_job is not None)

    def state(self):
        # 诊断页面复用同一串口，不另开连接，也不会驱动电机或修改局面。
        state = self.session.state()
        age = None if self.session.board_at is None else max(0, round((self.now() - self.session.board_at) * 1000))
        state.update({"type": "state", "board_connected": self.link is not None,
                      "board_known": self.session.fresh(),
                      "board": f"{self.session.mask:016X}" if self.session.mask is not None and self.session.fresh() else None,
                      "board_age_ms": age, "port": self.port, "ports": self.available_ports,
                      "usb_busy": self.job is not None, "check_pending": self.check_after is not None,
                      "fault": self.fault, "error": self.notice,
                      "automatic_motion_enabled": self.automatic_motion,
                      "motion_busy": self.motion_job is not None,
                      "led_feedback_pending": self.led_job is not None,
                      "engine_error": self.session.hint_error})
        readiness = self.automatic_movement_readiness()
        state.update({"automated_movement_ready": readiness["ready"],
                      "automated_movement_readiness": readiness,
                      "automated_movement_status": readiness["reason"] if self.session.automated_movement else "Manual execution.",
                      "motion_setting_locked": self.session.motion_active or self.motion_job is not None or
                                               bool(self.stop_job and not self.stop_job.done())})
        state["led_diagnostics"] = self.led_diagnostics.state()
        state["position_presets"] = PRESETS
        expected = None
        if self.session.game:
            from board_game import occupancy, fen_board
            expected = occupancy(fen_board(self.session.game.fen()))
        state.update({"expected_board": f"{expected:016X}" if expected is not None else None,
                      "board_status": self.board_status, "scan_timing": self.scan_timing,
                      "scan_round_trip_ms": self.scan_round_trip_ms,
                      "sensor_rows": self.sensor_rows if self.session.fresh() else {},
                      "diagnostic_error": self.diagnostic_error})
        return state

    def controller_lost(self):
        self.led_diagnostics.stop(exit_mode=True)
        if self.session.motion_active:
            self.latch_fault("UI disconnected during motion")
        if self.session.active and not self.session.paused:
            self.session.tick_clock_only()
            self.session.pause("UI disconnected. Reconnect and resume when ready.")

    def close(self):
        self.stop_motion()
        diagnostic_owned = self.led_diagnostics.owned
        if diagnostic_owned and self.led_job is not None:
            try:
                self.led_job.result()  # Drain older normal feedback before the final diagnostic clear.
            except Exception:
                pass
        self.led_diagnostics.close(self.link)
        if diagnostic_owned:
            print("LED diagnostics: " + self.led_diagnostics.message, flush=True)
        self.motion_io.shutdown(wait=True, cancel_futures=True)
        self.stop_io.shutdown(wait=True, cancel_futures=True)
        self.led_io.shutdown(wait=True, cancel_futures=True)
        self.io.shutdown(wait=True, cancel_futures=True)
        if self.job and self.job_kind == "connect":
            try:
                self.job.result().close()
            except Exception:
                pass
        if self.link:
            self.link.close()
        self.session.close()


class Server:
    # 一个本机控制端连接一个服务，统一管理串口和对局。
    def __init__(self, path, database=None):
        self.path = Path(path)
        if len(os.fsencode(path)) >= 100:
            raise ValueError("Unix socket path is too long")
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.lock = open(str(path) + ".lock", "a")
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.path.unlink(missing_ok=True)
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.listener.bind(str(path))
        os.chmod(path, 0o600)
        self.listener.listen(1)
        self.listener.setblocking(False)
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.listener, selectors.EVENT_READ)
        self.client = None
        self.incoming = bytearray()
        self.outgoing = bytearray()
        self.store = GameStore(database)
        self.store.interrupt_previous()
        self.core = UiCore(self.store)
        self.running = True
        self.last_state = -10.0

    def send(self, message):
        if not self.client:
            return
        self.outgoing.extend((json.dumps(message, ensure_ascii=True, separators=(",", ":")) + "\n").encode())
        if len(self.outgoing) > 131072:
            self.drop()

    def drop(self):
        if self.client:
            self.selector.unregister(self.client)
            self.client.close()
            self.client = None
            self.core.controller_lost()
        self.incoming.clear()
        self.outgoing.clear()

    def run(self):
        # 按换行拆分 JSON 请求，更新后台，并持续发送状态。
        while self.running:
            for key, _ in self.selector.select(0.005):
                if key.fileobj is self.listener:
                    client, _ = self.listener.accept()
                    client.setblocking(False)
                    if self.client:
                        client.close()
                    else:
                        self.client = client
                        self.selector.register(client, selectors.EVENT_READ)
                        self.send(self.core.state())
                else:
                    try:
                        chunk = self.client.recv(4096)
                        if not chunk:
                            self.drop()
                            continue
                        self.incoming.extend(chunk)
                        if len(self.incoming) > 16384:
                            self.drop()
                            continue
                        while b"\n" in self.incoming:
                            line, _, tail = self.incoming.partition(b"\n")
                            self.incoming[:] = tail
                            try:
                                request = json.loads(line)
                                if not isinstance(request, dict):
                                    raise ValueError("Expected a command object")
                                reply = self.core.handle(request)
                                if reply:
                                    self.send(reply)
                            except (ValueError, TypeError, OSError, RuntimeError) as exc:
                                self.core.notice = str(exc)
                            except Exception as exc:
                                self.core.notice = f"Operation failed: {type(exc).__name__}: {exc}"
                            self.send(self.core.state())
                    except (ConnectionError, OSError):
                        self.drop()
            board_generation = self.core.session.board_generation
            try:
                self.core.update()
            except Exception as exc:
                self.core.notice = f"Service error: {type(exc).__name__}: {exc}"
            # Push sensor changes immediately; clocks/status target a 20 Hz refresh.
            if self.core.session.board_generation != board_generation or self.now() - self.last_state >= 0.05:
                self.send(self.core.state())
                self.last_state = self.now()
            if self.client and self.outgoing:
                try:
                    sent = self.client.send(self.outgoing)
                    del self.outgoing[:sent]
                except BlockingIOError:
                    pass
                except (ConnectionError, OSError):
                    self.drop()

    @staticmethod
    def now():
        return time.monotonic()

    def close(self):
        self.drop()
        self.core.close()
        self.store.close()
        self.selector.close()
        self.listener.close()
        self.path.unlink(missing_ok=True)
        self.lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", type=Path, default=socket_path())
    parser.add_argument("--database")
    args = parser.parse_args()
    server = Server(args.socket, args.database)
    def stop(*_):
        server.running = False
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        server.run()
    finally:
        server.close()


if __name__ == "__main__":
    main()
````

## S35 — pi5/app/ui_hardware.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–71**. SHA-256: `8d8bcbd2e7d705c21cff04ff0d997be6c870de6108388795a6720679e4c3e7d8`.

Definitions (original line numbers): `values` L5–L6; `stopped_status` L9–L17; `fresh_snapshot` L20–L29; `reset_fault` L32–L37; `execute_motion` L40–L71.

````python
"""Bounded hardware operations; game state is mutated only on the UI service thread."""
import re


def values(frame):
    return dict(token.split("=", 1) for token in frame.payload.split() if "=" in token)


def stopped_status(link, *, calibrated=False):
    state = values(link.request("STATUS", timeout=0.6))
    if state.get("fault") != "NONE":
        raise ValueError("MCU fault is active or firmware lacks fault-status support")
    if any(state.get(key) != "0" for key in ("armed", "moving", "magnet")):
        raise ValueError("Actuators are not safely idle")
    if calibrated and (state.get("origin") != "1" or not state.get("steps", "").isdigit() or int(state["steps"]) <= 0):
        raise ValueError("Calibrate the carriage reference and steps before automatic motion")
    return state


def fresh_snapshot(link):
    # The MCU waits for new stable frames AFTER this request, rather than
    # returning an old BOARD event buffered before motion finished.
    frame = link.request("SNAPSHOT", timeout=0.8)
    state = values(frame)
    if (frame.kind != "SNAPSHOT" or state.get("fault") != "NONE" or
            not re.fullmatch(r"[0-9a-fA-F]{16}", state.get("occupy", "")) or
            not state.get("frame", "").isdigit()):
        raise ValueError("Invalid fresh MCU snapshot; update the MCU firmware")
    return int(state["occupy"], 16), frame.received_at


def reset_fault(link):
    link.request("CLEAR_FAULT", timeout=0.6)
    stopped_status(link)
    mask = fresh_snapshot(link)
    stopped_status(link)
    return mask


def execute_motion(link, move, cancelled):
    """A request is issued only by explicit UI action with runtime opt-in."""
    def check():
        if cancelled.is_set():
            raise ValueError("Motion cancelled; restore the accepted board position")
    success = False
    try:
        check()
        stopped_status(link, calibrated=True)
        link.request("LED_CLEAR", timeout=0.4)
        check()
        link.request("ARM", timeout=0.6)
        check()
        if link.request(f"GOTO {move[:2]}", timeout=30, wait_done=True).kind != "DONE":
            raise ValueError("Approach motion did not report completion")
        check()
        if link.request(f"MOVE {move[:2]} {move[2:4]}", timeout=30, wait_done=True).kind != "DONE":
            raise ValueError("Piece motion did not report completion")
        check()
        link.request("IDLE", timeout=0.6)
        stopped_status(link)
        mask = fresh_snapshot(link)
        stopped_status(link)
        check()
        success = True
        return mask
    finally:
        if not success:
            try:
                link.request("STOP", timeout=0.6)
            except Exception:
                pass
````

## S36 — pi5/app/scb_link.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–386**. SHA-256: `30e0cdafde2d626ee57edc64718ebcd50122c499ce3661a0154811c0afea7d7c`.

Definitions (original line numbers): `Frame` L14–L18; `parse_frame` L22–L38; `format_occupancy` L42–L51; `normalize_terminal_command` L54–L60; `format_frame` L64–L96; `format_scan_timing` L99–L115; `print_scan_report` L118–L133; `DeviceError` L136–L137; `ScbLink` L140–L333; `ScbLink.__init__` L148–L174; `ScbLink.open` L178–L195; `ScbLink._write` L198–L209; `ScbLink._next_id` L211–L214; `ScbLink._fire` L216–L217; `ScbLink._read_loop` L220–L268; `ScbLink._heartbeat_loop` L271–L277; `ScbLink.request` L280–L306; `ScbLink.goto` L308–L309; `ScbLink.move` L311–L313; `ScbLink.close` L316–L327; `ScbLink.__enter__` L329–L330; `ScbLink.__exit__` L332–L333.

````python
"""Pi-side USB client. This module never opens Raspberry Pi GPIO lines."""
from __future__ import annotations

import queue
import secrets
import select
import sys
import threading
import time
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Frame:
    kind: str
    request_id: int | None
    payload: str
    received_at: float = field(default_factory=time.monotonic, compare=False, repr=False)


# Decode one MCU protocol line into a reply or an unsolicited event.
def parse_frame(line: str) -> Frame:
    parts = line.strip().split(maxsplit=2)
    if not parts:
        raise ValueError("Empty frame")
    kind = parts[0]
    if kind in {"ACK", "ERR", "DONE", "STATUS", "TIMING", "PLATFORM", "SNAPSHOT"}:
        if len(parts) < 3 or not parts[1].isdigit():
            raise ValueError("Malformed reply")
        return Frame(kind, int(parts[1]), parts[2])
    if kind in {"BOARD", "RAW"}:
        if len(parts) != 2 or len(parts[1]) != 16:
            raise ValueError("Malformed occupancy frame")
        int(parts[1], 16)
        return Frame(kind, None, parts[1])
    if kind in {"EVENT", "FAULT", "HELLO", "SENSOR", "SENSOR_RAW"}:
        return Frame(kind, None, line.strip()[len(kind):].strip())
    raise ValueError("Unknown frame")


# Convert the wire mask to readable logical squares; this does not calibrate physical orientation.
def format_occupancy(payload: str) -> str:
    if len(payload) != 16 or any(ch not in "0123456789abcdefABCDEF" for ch in payload):
        raise ValueError("Invalid occupancy mask")
    mask = int(payload, 16)
    if mask == 0:
        return "Empty"
    if mask == (1 << 64) - 1:
        return "All 64 squares"
    return ", ".join(f"{chr(ord('a') + square % 8)}{square // 8 + 1}"
                     for square in range(64) if mask & (1 << square))


def normalize_terminal_command(line: str) -> str:
    """Accept lowercase command names, but never send terminal escape bytes."""
    if any((ord(ch) < 32 and ch != '\t') or ord(ch) > 126 for ch in line):
        raise ValueError("Input contains Esc/control characters or non-ASCII text. "
                         "Press Ctrl+U and retype SCAN using plain text.")
    parts = line.split()
    return " ".join([parts[0].upper(), *parts[1:]]) if parts else ""


# Format replies and sensor events for the terminal without changing the wire protocol.
def format_frame(frame: Frame) -> str:
    if frame.kind in {"BOARD", "RAW"}:
        try:
            label = "BOARD" if frame.kind == "BOARD" else "RAW (before debounce)"
            return f"{label} | OCCUPY={format_occupancy(frame.payload)}"
        except ValueError:
            pass
    if frame.kind in {"SENSOR", "SENSOR_RAW"}:
        try:
            fields = dict(token.split("=", 1) for token in frame.payload.split())
            pins = [fields[name].split(":", 1) for name in ("A0", "A1", "A2")]
            gpio = ",".join(pin for pin, _ in pins)
            levels = "".join(level for _, level in pins)
            prefix = "RAW (before debounce) | " if frame.kind == "SENSOR_RAW" else ""
            return (f"{prefix}MUX(A2,A1,A0)={fields['mux']} [GPIO{gpio}={levels}] | "
                    f"INPUTS(DIG_OUT1..8)={fields['inputs']} | "
                    f"OCCUPY={format_occupancy(fields['occupy'])} | frame={fields['frame']}")
        except (ValueError, KeyError):
            pass
    if frame.kind == "ACK":
        return f"ACK | Request ID={frame.request_id} | Command={frame.payload}"
    if frame.kind == "DONE":
        return f"Motion pulses completed | Request ID={frame.request_id} | Details={frame.payload}"
    if frame.kind in {"STATUS", "TIMING", "PLATFORM"}:
        return f"{frame.kind} | Request ID={frame.request_id} | {frame.payload}"
    if frame.kind == "EVENT":
        return f"Board event | {frame.payload}"
    if frame.kind == "HELLO":
        return f"Board startup | Board ID and protocol version={frame.payload}"
    if frame.kind in {"ERR", "FAULT"}:
        label = "Command error" if frame.kind == "ERR" else "Device fault"
        return f"{label} | Reason code={frame.payload}"
    return f"Message type={frame.kind} | Payload={frame.payload}"


def format_scan_timing(frame: Frame, reply_ms: float) -> str:
    """Format MCU frame statistics separately from the host SCAN round trip."""
    if frame.kind != "TIMING":
        raise ValueError("Expected a TIMING reply")
    fields = dict(token.split("=", 1) for token in frame.payload.split())
    values = {name: int(fields[name])
              for name in ("frame_us", "max_us", "debounce_us", "misses")}
    if any(value < 0 for value in values.values()):
        raise ValueError("Negative timing counter")

    def milliseconds(name):
        return f"{values[name] / 1000:.3f} ms" if values[name] else "not recorded yet"

    return (f"SCAN timing | Last full-board period={milliseconds('frame_us')} | "
            f"Maximum period={milliseconds('max_us')}\n"
            f"Latency | Debounce confirmation={milliseconds('debounce_us')} | "
            f"SCAN round trip={reply_ms:.3f} ms | Scan overruns={values['misses']}")


def print_scan_report(link):
    """Query the cached board, then query existing MCU timing diagnostics.

    The host duration ends at SCAN ACK and excludes the separate TIMING request.
    It includes OS/USB/UART/MCU queueing; it is not physical detection latency.
    """
    started = time.monotonic()
    reply = link.request("SCAN")
    reply_ms = (time.monotonic() - started) * 1000
    print(format_frame(reply), flush=True)
    try:
        timing = link.request("TIMING")
        print(format_scan_timing(timing, reply_ms), flush=True)
    except (DeviceError, TimeoutError, ValueError, KeyError) as exc:
        # A failed timing query must not replace an already successful SCAN.
        print(f"SCAN round trip={reply_ms:.3f} ms | Scan statistics unavailable: {exc}", flush=True)


class DeviceError(RuntimeError):
    pass


class ScbLink:
    """One reader owns the serial port; replies are correlated by request ID.

    Motion is never retried automatically. Timeout sends STOP and raises.
    A heartbeat maintains the MCU watchdog, but never arms the motors itself.
    """

    # Start serial reception, check PING, then start the background heartbeat.
    def __init__(self, serial_port):
        self.serial = serial_port
        self.events = queue.Queue(maxsize=128)
        self.board: int | None = None
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._write_lock = threading.Lock()
        self._pending = {}
        self._counter = secrets.randbelow(1_000_000_000) + 1
        self._failure: Exception | None = None
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._heartbeat = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._reader.start()
        try:
            # USB 打开时板子可能仍在启动；只重试无副作用的 PING，不重发运动命令。
            for attempt in range(3):
                try:
                    self.request("PING", timeout=3)
                    break
                except TimeoutError:
                    if attempt == 2:
                        raise
                    time.sleep(0.25)
        except Exception:
            self.close()
            raise
        self._heartbeat.start()

    @classmethod
    # Open the USB-UART port at 115200 baud and allow reset transients to settle.
    def open(cls, port="/dev/ttyACM0", *, exclusive=False):
        import serial  # pyserial is required only for a real connection.
        # Native S3 USB Serial/JTAG uses GPIO19/20. Keep control lines
        # inactive before opening and allow enumeration/reset transients to settle.
        device = serial.Serial(baudrate=115200, timeout=0.1, write_timeout=1)
        if exclusive:
            device.exclusive = True
        device.dtr = False
        device.rts = False
        device.port = port
        try:
            device.open()
            time.sleep(1.0)
            device.reset_input_buffer()
            return cls(device)
        except BaseException:
            device.close()
            raise

    # Send one ASCII command line with a request ID; serialize concurrent writes.
    def _write(self, command, request_id):
        if not command or any((ord(ch) < 32 and ch != '\t') or ord(ch) > 126
                              for ch in command):
            raise ValueError("Command must be one printable ASCII line; no Esc/control characters")
        payload = f"@{request_id} {command}\n".encode("ascii")
        if len(payload) > 127:
            raise ValueError("Command too long")
        with self._write_lock:
            if self._failure:
                raise DeviceError(str(self._failure))
            if self.serial.write(payload) != len(payload):
                raise DeviceError("Incomplete serial write")

    def _next_id(self):
        with self._lock:
            self._counter = self._counter % 2_000_000_000 + 1
            return self._counter

    def _fire(self, command):
        self._write(command, self._next_id())

    # Reassemble serial lines, match replies by ID and queue asynchronous board events.
    def _read_loop(self):
        # Serial timeouts may split lines. Preserve fragments until newline.
        fragment = bytearray()
        discard = False
        try:
            while not self._stop.is_set():
                # Block for one byte, then drain only bytes already buffered. Small
                # BOARD/reply lines must not wait for a 256-byte read to time out.
                waiting = getattr(self.serial, "in_waiting", 0)
                chunk = self.serial.read(min(256, max(1, waiting)))
                for byte in chunk:
                    if byte != 10:
                        if not discard:
                            fragment.append(byte)
                            if len(fragment) > 512:
                                fragment.clear()
                                discard = True
                        continue
                    if discard:
                        discard = False
                        continue
                    try:
                        frame = parse_frame(fragment.decode("ascii"))
                    except (ValueError, UnicodeError):
                        fragment.clear()
                        continue
                    fragment.clear()
                    if frame.request_id is not None:
                        with self._lock:
                            pending = self._pending.get(frame.request_id)
                        if pending:
                            pending.put(frame)
                    else:
                        if frame.kind == "BOARD":
                            self.board = int(frame.payload, 16)
                        try:
                            self.events.put_nowait(frame)
                        except queue.Full:
                            try:
                                self.events.get_nowait()
                            except queue.Empty:
                                pass
                            self.events.put_nowait(frame)
        except Exception as exc:
            if not self._stop.is_set():
                self._failure = exc
                with self._lock:
                    for pending in self._pending.values():
                        pending.put(Frame("ERR", None, "DISCONNECTED"))

    # Send PING every 0.5 seconds so the MCU can detect a lost control link.
    def _heartbeat_loop(self):
        while not self._stop.wait(0.5):
            try:
                self._fire("PING")
            except Exception as exc:
                self._failure = exc
                return  # MCU independently disarms after its heartbeat timeout.

    # Wait for this command reply; on timeout send STOP without replaying motion.
    def request(self, command, timeout=2.0, wait_done=False):
        request_id = self._next_id()
        pending = queue.Queue()
        with self._lock:
            self._pending[request_id] = pending
        try:
            self._write(command, request_id)
            deadline = time.monotonic() + timeout
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise queue.Empty
                frame = pending.get(timeout=remaining)
                if frame.kind == "ERR":
                    raise DeviceError(frame.payload)
                if frame.kind == "DONE" or (not wait_done and frame.kind in {"ACK", "STATUS", "TIMING", "PLATFORM", "SNAPSHOT"}):
                    return frame
        except queue.Empty as exc:
            # Never replay an uncertain movement request.
            try:
                self._fire("STOP")
            except Exception:
                pass
            raise TimeoutError(f"MCU reply timed out: {command}") from exc
        finally:
            with self._lock:
                self._pending.pop(request_id, None)

    def goto(self, square, timeout=30):
        return self.request(f"GOTO {square}", timeout=timeout, wait_done=True)

    def move(self, source, destination, timeout=30):
        """Bench-level X-then-Y transport. DONE confirms pulses, not physical success."""
        return self.request(f"MOVE {source} {destination}", timeout=timeout, wait_done=True)

    # Send STOP, finish the background workers and release the serial port.
    def close(self):
        if self._stop.is_set():
            return
        try:
            self._fire("STOP")
        except Exception:
            pass
        self._stop.set()
        self._reader.join(timeout=0.5)
        if self._heartbeat.is_alive():
            self._heartbeat.join(timeout=0.5)
        self.serial.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Smart Chess Board USB terminal")
    parser.add_argument("--port", default="/dev/ttyACM0", help="Actual USB serial port of the PCB")
    args = parser.parse_args()
    with ScbLink.open(args.port) as link:
        print("Connected. Enter STATUS, SCAN, RAW, INPUTS, or quit.")
        print("Magnet placement/removal updates MUX, INPUTS and OCCUPY automatically.")
        print("INPUTS order: DIG_OUT1..8 = GPIO13,14,4,5,11,12,6,7 on PCB V3.")
        print("SCAN shows all 8 MUX rows. OCCUPY uses logical chess coordinates.")
        try:
            print_scan_report(link)
        except (DeviceError, TimeoutError) as exc:
            print(exc)
        print("SCB > ", end="", flush=True)
        while True:
            try:
                # Keep draining sensor events while waiting for a command,
                # instead of hiding placement/lift updates until Enter is pressed.
                if not link.events.empty():
                    print()
                    while not link.events.empty():
                        print(format_frame(link.events.get_nowait()), flush=True)
                    print("SCB > ", end="", flush=True)
                if not select.select([sys.stdin], [], [], 0.05)[0]:
                    continue
                command = normalize_terminal_command(input())
            except (EOFError, KeyboardInterrupt):
                break
            except ValueError as exc:
                print(exc)
                print("SCB > ", end="", flush=True)
                continue
            if command == "QUIT":
                break
            if not command:
                print("SCB > ", end="", flush=True)
                continue
            try:
                if command == "SCAN":
                    print_scan_report(link)
                elif command == "RAW":
                    # Verbose rows are opt-in; automated RAW sampling stays compact.
                    print(format_frame(link.request("RAW TRACE")), flush=True)
                else:
                    is_motion = command.split()[0] in {"MOVE", "GOTO", "JOG"}
                    print(format_frame(link.request(command, timeout=30 if is_motion else 2,
                                                   wait_done=is_motion)))
            except (DeviceError, TimeoutError, ValueError) as exc:
                print(exc)
            print("SCB > ", end="", flush=True)
````

## S37 — pi5/app/board_coordinates.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–59**. SHA-256: `c06a3d98093748767e7a9832d443b703d76d2687f21a062afb9ef9e88bcf39c4`.

Definitions (original line numbers): `rank_mask` L10–L12; `square_names` L15–L17; `wire_command` L20–L26; `logical_frame` L29–L38; `_LogicalEvents` L41–L46; `_LogicalEvents.__init__` L42–L43; `_LogicalEvents.get_nowait` L45–L46; `BoardCoordinateLink` L49–L59; `BoardCoordinateLink.__init__` L51–L53; `BoardCoordinateLink.request` L55–L56; `BoardCoordinateLink.__getattr__` L58–L59.

````python
"""UI board coordinates: a1 bottom-left; legacy MCU row 1 is at the top.

Only the protocol boundary is relabelled. Chess rules, FEN and records always
use standard chess coordinates. Applying the conversion twice restores input.
"""
from dataclasses import replace
import re


def rank_mask(mask):
    # 每行八个位保持原顺序，只交换上下八行。
    return int.from_bytes(mask.to_bytes(8, 'little'), 'big')


def square_names(text):
    return re.sub(r'(?<![a-z0-9])[a-h][1-8](?:[a-h][1-8][qrbn]?)?(?![a-z0-9])',
                  lambda m: ''.join(str(9-int(c)) if c in '12345678' else c for c in m[0]), text)


def wire_command(command):
    parts = command.split()
    if parts and parts[0] == 'GUIDE' and len(parts) == 2:
        return f'GUIDE {rank_mask(int(parts[1], 16)):016X}'
    if parts and parts[0] in {'MARK', 'LED', 'MOVE', 'GOTO'}:
        return square_names(command)
    return command


def logical_frame(frame):
    payload = frame.payload
    if frame.kind in {'BOARD', 'RAW'} and re.fullmatch(r'[0-9a-fA-F]{16}', payload):
        payload = f'{rank_mask(int(payload,16)):016X}'
    elif frame.kind in {'SNAPSHOT', 'SENSOR', 'SENSOR_RAW'}:
        payload = re.sub(r'\boccupy=([0-9a-fA-F]{16})\b',
                         lambda m: f'occupy={rank_mask(int(m[1],16)):016X}', payload)
    elif frame.kind in {'EVENT', 'ACK', 'DONE'}:
        payload = square_names(payload)
    return replace(frame, payload=payload)


class _LogicalEvents:
    def __init__(self, events):
        self.events = events

    def get_nowait(self):
        return logical_frame(self.events.get_nowait())


class BoardCoordinateLink:
    """Single adapter for sensing, fresh snapshots, feedback and motion squares."""
    def __init__(self, link):
        self.link = link
        self.events = _LogicalEvents(link.events)

    def request(self, command, **kwargs):
        return logical_frame(self.link.request(wire_command(command), **kwargs))

    def __getattr__(self, name):
        return getattr(self.link, name)
````

## S38 — pi5/app/board_game.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–319**. SHA-256: `93e5a38cca1a28c6b21799a51b277b1c33f20cf637fc2da85e26ad9f6593f542`.

Definitions (original line numbers): `fen_board` L24–L34; `occupancy` L37–L38; `square` L41–L44; `expected_occupancy` L48–L62; `PhysicalGame` L65–L232; `PhysicalGame.__init__` L66–L84; `PhysicalGame.close` L86–L95; `PhysicalGame._mark` L98–L99; `PhysicalGame._on_coaching_hint` L101–L106; `PhysicalGame.update_guidance` L108–L109; `PhysicalGame.opponent_name` L112–L113; `PhysicalGame.maybe_computer_turn` L116–L165; `PhysicalGame.on_board` L168–L183; `PhysicalGame.try_move` L186–L232; `run` L236–L301; `main` L304–L311.

````python
"""Physical-board console: ESP32 senses/controls; Pi alone validates chess rules."""
from __future__ import annotations
import argparse
import queue
import re
import select
import sys
import time
from contextlib import ExitStack
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rules" / "python"))
from scb_rules import Game
from scb_link import ScbLink, DeviceError
from stockfish_engine import EngineError
from software_limits import (DEFAULT_MOVE_TIME_MS, FEEDBACK_ACK_TIMEOUT_S, BOARD_EVENT_POLL_S)
from openrouter_engine import OpenRouterError
from opponents import add_opponent_arguments, create_opponent, create_openrouter
from coaching import CoachingSession, add_coaching_arguments, configure_coaching
from move_guidance import MoveGuidance, add_led_hint_arguments


def fen_board(fen):
    board = {}
    for rank, row in zip(range(7, -1, -1), fen.split()[0].split("/")):
        file = 0
        for token in row:
            if token.isdigit():
                file += int(token)
            else:
                board[rank * 8 + file] = token
                file += 1
    return board


def occupancy(board):
    return sum(1 << square for square in board)


def square(name):
    if len(name) != 2 or name[0] not in "abcdefgh" or name[1] not in "12345678":
        raise ValueError("Invalid square")
    return (int(name[1]) - 1) * 8 + ord(name[0]) - ord("a")


# Predict the occupied squares after a move, including special-move board changes.
def expected_occupancy(fen, legal_move):
    """Only call with a move already generated by the authoritative rules engine."""
    board = fen_board(fen)
    source, target = square(legal_move[:2]), square(legal_move[2:4])
    piece = board.pop(source)
    if piece.lower() == "p" and source % 8 != target % 8 and target not in board:
        # En passant removes the pawn behind the destination.
        board.pop(target - 8 if piece == "P" else target + 8)
    if piece.lower() == "k" and abs(source % 8 - target % 8) == 2:
        rank = source // 8
        rook_source = rank * 8 + (7 if target > source else 0)
        rook_target = source + (1 if target > source else -1)
        board[rook_target] = board.pop(rook_source)
    board[target] = piece
    return occupancy(board)


class PhysicalGame:
    def __init__(self, game, link, report=print, engine=None, computer="b", movetime_ms=DEFAULT_MOVE_TIME_MS, coaching=None, led_hints="staged"):
        self.game, self.link, self.report = game, link, report
        self.mask = None
        self.initialized = False
        self.restore_required = False
        self.pending = None
        self.engine = engine
        self.computer = computer
        self.movetime_ms = movetime_ms
        self.computer_move = None
        self.opponent_failed = False
        self.coaching = coaching
        self.guidance = MoveGuidance(link, led_hints)
        self._coaching_move = None
        if coaching:
            coaching.on_hint = self._on_coaching_hint
        self._executor = ThreadPoolExecutor(max_workers=1) if engine and hasattr(engine, "best_move") else None
        self._search = None
        self._search_fen = None

    def close(self):
        if self.coaching:
            self.coaching.on_hint = None
        try:
            self.guidance.clear()
        except (DeviceError, TimeoutError, OSError):
            pass  # A disconnected port must not prevent worker cleanup.
        if self._executor:
            self._executor.shutdown(wait=True, cancel_futures=True)
            self._executor = None

    # Ask the MCU to display legal/illegal move feedback on the external LEDs.
    def _mark(self, source, target, status):
        self.link.request(f"MARK {source} {target} {status}", timeout=FEEDBACK_ACK_TIMEOUT_S)

    def _on_coaching_hint(self, advice):
        self._coaching_move = advice.move if advice else None
        if advice:
            self.guidance.start(advice.move, self.mask)
        else:
            self.guidance.clear()

    def update_guidance(self):
        self.guidance.update(self.mask)

    @property
    def opponent_name(self):
        return getattr(self.engine, "name", "Computer")

    # Request and validate a computer move, then indicate it for manual execution.
    def maybe_computer_turn(self):
        if self._search:
            if not self._search.done():
                return
            if self.game.fen() != self._search_fen or self.restore_required:
                self._search.result()
                self._search = None
                return
            if self.mask != occupancy(fen_board(self.game.fen())):
                return
            move = self._search.result()
            self._search = None
            if move is None:
                return
            if move not in self.game.legal_moves():
                raise EngineError("Computer move failed authoritative rules validation")
            self.computer_move = move
            self.guidance.start(move, self.mask)
            self.report(f"{self.opponent_name} > {move}. Execute this move on the physical board.")
            return
        if (self.engine is None or not self.initialized or self.restore_required or
                self.computer_move or self.opponent_failed or self.game.fen().split()[1] != self.computer or
                self.mask != occupancy(fen_board(self.game.fen()))):
            return
        status = self.game.status()
        if status and status != "Check.":
            return
        if self._executor:
            # Snapshot on this thread: never share the C rules object with the worker.
            self._search_fen = self.game.fen()
            legal = tuple(self.game.legal_moves())
            history = tuple(self.game.move_history)
            self._search = self._executor.submit(self.engine.best_move, self._search_fen,
                                                 legal, self.movetime_ms, history)
            self.report("Computer is thinking; board input remains active.")
            return
        try:
            move = self.engine.choose(self.game, self.movetime_ms)
        except OpenRouterError as exc:
            self.opponent_failed = True
            self.report(str(exc))
            self.report("Position preserved. Enter retry to request the AI move again.")
            return
        if move is None:
            return
        if move not in self.game.legal_moves():
            raise EngineError("Computer move failed authoritative rules validation")
        self.computer_move = move
        self.guidance.start(move, self.mask)
        self.report(f"{self.opponent_name} > {move}. Execute this move on the physical board.")

    # Receive a physical occupancy snapshot and check synchronization with the logical game.
    def on_board(self, mask):
        self.mask = mask
        self.update_guidance()
        if mask == occupancy(fen_board(self.game.fen())):
            self.initialized = True
            self.restore_required = False
            self.pending = None
            self.report("Board synchronized.")
            if self.coaching:
                self.coaching.show_hint()
            # Restoring an invalid move resumes the existing recommendation.
            move = self.computer_move or self._coaching_move
            if move and self.guidance.move is None:
                self.guidance.start(move, mask)
        elif self.pending:
            self.try_move(self.pending)

    # Require a legal move and matching physical occupancy before updating the logical game.
    def try_move(self, move):
        if not re.fullmatch(r"[a-h][1-8][a-h][1-8][qrbn]?", move):
            self.report("Use a UCI move such as e2e4 or e7e8q.")
            return False
        if not self.initialized or self.restore_required or self.mask is None:
            self.report("Restore the physical board to the logical position first.")
            return False
        if self.engine is not None and self.game.fen().split()[1] == self.computer:
            wanted = self.computer_move
            if wanted and len(move) == 4 and wanted[:4] == move:
                move = wanted  # Use the engine's explicit promotion choice.
            if not wanted or move != wanted:
                self.restore_required = True
                self.guidance.clear()
                self.report("Restore the board, then follow the requested computer move.")
                return False
        legal = self.game.legal_moves()
        choices = [m for m in legal if m == move or (len(move) == 4 and m[:4] == move)]
        if not choices:
            self.pending = None
            self.restore_required = True
            self.guidance.clear()
            self._mark(move[:2], move[2:4], "ILLEGAL")
            self.report("Illegal move. Logical state unchanged; restore the board.")
            return False
        if len(choices) != 1:
            self.pending = None
            self.report("Promotion choice required: enter commit e7e8q (or r/b/n).")
            return False
        uci = choices[0]
        if expected_occupancy(self.game.fen(), uci) != self.mask:
            self.pending = move
            self.report("Waiting for the complete physical move.")
            return False
        if not self.game.play(uci):
            raise RuntimeError("Rules engine rejected its generated legal move")
        self.pending = None
        self.computer_move = None
        self._coaching_move = None
        self.guidance.clear()
        self._mark(uci[:2], uci[2:4], "LEGAL")
        self.report(self.game.board_text())
        if self.game.status():
            self.report(self.game.status())
        if self.coaching:
            self.coaching.show_hint()
        return True


# Connect rules, opponent and MCU events in the physical-board game loop.
def run(args):
    coaching_requested = (getattr(args, "coaching", False) or
                          getattr(args, "coach_white", None) is not None or
                          getattr(args, "coach_black", None) is not None)
    settings = configure_coaching(args) if coaching_requested else None
    if coaching_requested and settings is None:
        return 0
    with ExitStack() as stack:
        engine = stack.enter_context(create_opponent(args)) if args.mode == "pvc" and not coaching_requested else None
        game = stack.enter_context(Game())
        coaching = stack.enter_context(CoachingSession(game, settings, lambda: create_openrouter(args.model))) if coaching_requested else None
        link = stack.enter_context(ScbLink.open(args.port))
        manager = PhysicalGame(game, link, engine=engine, computer=args.computer[0],
                               movetime_ms=args.movetime, coaching=coaching,
                               led_hints=getattr(args, "led_hints", "staged"))
        stack.callback(manager.close)
        if engine:
            print(f"Opponent: {engine.name}. Computer plays {args.computer}.")
        if coaching:
            print("AI Coaching: two human players. Hints do not move pieces.")
            coaching.show_settings()
        for attempt in range(30):
            try:
                link.request("SCAN")
                break
            except DeviceError as exc:
                if str(exc) != "NOT_READY" or attempt == 29:
                    raise
                time.sleep(0.05)
        print(game.board_text())
        print("Arrange the standard initial position. Commands: board, commit <uci>, retry, quit.")
        if coaching:
            print("Coaching commands: coach white on/off, coach black on/off, coach, hint.")
        while True:
            try:
                frame = link.events.get(timeout=BOARD_EVENT_POLL_S)
                if frame.kind == "BOARD":
                    manager.on_board(int(frame.payload, 16))
                elif frame.kind == "EVENT" and frame.payload.startswith("MOVE "):
                    manager.try_move(frame.payload.split()[1])
                elif frame.kind in {"FAULT", "EVENT"}:
                    print(frame.kind, frame.payload)
            except queue.Empty:
                pass
            manager.update_guidance()
            manager.maybe_computer_turn()
            if select.select([sys.stdin], [], [], 0)[0]:
                line = sys.stdin.readline().strip().lower()
                if not line or line == "quit":
                    break
                if line == "board":
                    print(game.board_text())
                elif coaching and (line == "hint" or line.split()[0] == "coach"):
                    if (not manager.initialized or manager.restore_required or
                            manager.mask != occupancy(fen_board(game.fen()))):
                        print("Synchronize the physical board before requesting or changing coaching.")
                    else:
                        coaching.handle_command(line)
                elif line == "retry":
                    manager.opponent_failed = False
                    manager.maybe_computer_turn()
                elif line.startswith("commit "):
                    manager.try_move(line.split(maxsplit=1)[1])
                else:
                    print("Use board, commit <uci>, retry, or quit.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pi rules console with SCB Master PCB V3 ESP32-S3 sensor input")
    parser.add_argument("--port", default="/dev/ttyACM0")
    parser.add_argument("--mode", choices=["pvp", "pvc"], default="pvp")
    add_opponent_arguments(parser)
    add_coaching_arguments(parser)
    add_led_hint_arguments(parser)
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, DeviceError, EngineError, OpenRouterError, TimeoutError, ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
````

## S39 — pi5/app/game_store.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–117**. SHA-256: `298f89d588f45e3407ca2be2257fc0dc6951ebae529a1c9f32e1e6e3491b907c`.

Definitions (original line numbers): `database_path` L9–L14; `GameStore` L17–L117; `GameStore.__init__` L18–L33; `GameStore.close` L35–L36; `GameStore.board_settings` L38–L39; `GameStore.save_board_port` L41–L45; `GameStore.player` L47–L52; `GameStore.start` L54–L63; `GameStore.move` L65–L75; `GameStore.checkpoint` L77–L84; `GameStore.interrupt_previous` L86–L90; `GameStore.history` L92–L100; `GameStore.review` L102–L117.

````python
"""Shared SQLite players and actual games; never seeds demonstration records."""
from pathlib import Path
import os
import sqlite3

SCHEMA = Path(__file__).resolve().parents[1] / "storage" / "schema.sql"


def database_path(value=None):
    # 实际数据放在代码目录外，更新程序时可以保留玩家和对局。
    if value or os.environ.get("SCB_PLAYER_DB"):
        return Path(value or os.environ["SCB_PLAYER_DB"]).expanduser()
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / "scb" / "players.sqlite3"


class GameStore:
    def __init__(self, path=None):
        # 打开本地 SQLite 文件，并启用外键和共享表结构。
        self.path = database_path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=0.25)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version > 2:
            self.db.close()
            raise ValueError("This database needs a newer application version")
        try:
            self.db.executescript(SCHEMA.read_text())
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.db.close()

    def board_settings(self):
        return dict(self.db.execute("SELECT port FROM board_settings WHERE id=1").fetchone())

    def save_board_port(self, port):
        # 只记住串口，不自动连接；旧旋转设置归零且不再使用。
        # Keep the old schema column for compatibility, but never apply rotations.
        with self.db:
            self.db.execute("UPDATE board_settings SET port=?,orientation=0 WHERE id=1", (port,))

    def player(self, player_id):
        # 开始游戏前确认玩家 ID 确实存在，不能只相信界面传来的值。
        row = self.db.execute("SELECT id,name FROM players WHERE id=?", (player_id,)).fetchone()
        if row is None:
            raise ValueError("Choose a saved player")
        return dict(row)

    def start(self, white, black, mode, minutes, fen, clocks, *, result="*", reason=""):
        # 正式开始才创建对局；保存双方当时的名字，返回新对局 ID。
        with self.db:
            cur = self.db.execute("""INSERT INTO games
                (white_player_id,black_player_id,white_name,black_name,mode,minutes,
                 initial_fen,current_fen,status,white_ms,black_ms,result,reason,ended_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,CASE WHEN ?='*' THEN NULL ELSE CURRENT_TIMESTAMP END)""",
                (white.get("id"), black.get("id"), white["name"], black["name"], mode,
                 minutes, fen, fen, "active" if result == "*" else "completed", *clocks, result, reason, result))
        return cur.lastrowid

    def move(self, game_id, ply, uci, fen, clocks, result="*", reason=""):
        # 插入走法和更新当前局面必须一起成功；with 负责提交或回滚。
        with self.db:
            row = self.db.execute("SELECT status FROM games WHERE id=?", (game_id,)).fetchone()
            if row is None or row[0] != "active":
                raise ValueError("Game is no longer active")
            self.db.execute("INSERT INTO game_moves(game_id,ply,uci,fen,white_ms,black_ms) VALUES(?,?,?,?,?,?)",
                            (game_id, ply, uci, fen, *clocks))
            self.db.execute("""UPDATE games SET current_fen=?,white_ms=?,black_ms=?,result=?,reason=?,
                status=?,ended_at=CASE WHEN ?<>'*' THEN CURRENT_TIMESTAMP ELSE NULL END WHERE id=?""",
                (fen, *clocks, result, reason, "completed" if result != "*" else "active", result, game_id))

    def checkpoint(self, game_id, clocks, status, reason="", result="*"):
        # 暂停、继续和结束时保存状态与时钟，不必每次界面刷新都写盘。
        if status not in {"active", "paused", "completed", "interrupted"}:
            raise ValueError("Invalid game state")
        with self.db:
            self.db.execute("""UPDATE games SET white_ms=?,black_ms=?,status=?,reason=?,result=?,
                ended_at=CASE WHEN ? IN ('completed','interrupted') THEN CURRENT_TIMESTAMP ELSE NULL END
                WHERE id=?""", (*clocks, status, reason, result, status, game_id))

    def interrupt_previous(self):
        # 重启后将上次未结束的对局标为中断，保留历史但不自动续局。
        with self.db:
            self.db.execute("""UPDATE games SET status='interrupted',reason='Service stopped before this game ended',
                ended_at=CURRENT_TIMESTAMP WHERE status IN ('active','paused')""")

    def history(self, offset=0):
        # 最新对局在前，每次取四条，供 History 页面分页显示。
        if not isinstance(offset, int) or offset < 0:
            raise ValueError("Invalid history page")
        total = self.db.execute("SELECT count(*) FROM games").fetchone()[0]
        offset = min(offset, ((total - 1) // 4) * 4) if total else 0
        rows = self.db.execute("""SELECT id,white_name AS white,black_name AS black,mode,result,status,
            created_at,reason FROM games ORDER BY id DESC LIMIT 4 OFFSET ?""", (offset,)).fetchall()
        return {"type": "history", "offset": offset, "total": total, "games": [dict(r) for r in rows]}

    def review(self, game_id, ply):
        # 第 0 步读初始 FEN，其余读已保存的每步 FEN；不操作实体棋盘。
        if not isinstance(ply, int) or ply < 0:
            raise ValueError("Invalid review position")
        game = self.db.execute("SELECT * FROM games WHERE id=?", (game_id,)).fetchone()
        if game is None:
            raise ValueError("Saved game not found")
        total = self.db.execute("SELECT count(*) FROM game_moves WHERE game_id=?", (game_id,)).fetchone()[0]
        ply = min(ply, total)
        row = self.db.execute("SELECT fen,uci FROM game_moves WHERE game_id=? AND ply=?", (game_id, ply)).fetchone() if ply else None
        if ply and row is None:
            raise ValueError("Saved move sequence is incomplete")
        return {"type": "review", "game_id": game_id, "ply": ply, "total": total,
                "fen": row["fen"] if row else game["initial_fen"], "move": row["uci"] if row else "",
                "white": game["white_name"], "black": game["black_name"], "result": game["result"],
                "status": game["status"], "reason": game["reason"]}
````

## S40 — pi5/storage/schema.sql

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–50**. SHA-256: `975b90a8e2be9b60da0c57365246531829399655c37bc0fd92779222f065a815`.

````text
PRAGMA foreign_keys=ON;
BEGIN IMMEDIATE;
-- 玩家档案：ID 是固定身份，名字允许修改，但不能重复。
CREATE TABLE IF NOT EXISTS players (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL COLLATE NOCASE UNIQUE CHECK(length(name) BETWEEN 1 AND 24 AND name=trim(name)),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
-- 只保存一条界面状态，记住当前选中的玩家；删除玩家后清空关联。
CREATE TABLE IF NOT EXISTS ui_state (
 id INTEGER PRIMARY KEY CHECK(id=1),
 selected_player_id INTEGER REFERENCES players(id) ON DELETE SET NULL
);
INSERT OR IGNORE INTO ui_state(id,selected_player_id) VALUES(1,NULL);
-- 每局的总记录；名字保存为历史快照，改名或删除玩家不会抹去旧名字。
CREATE TABLE IF NOT EXISTS games (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 white_player_id INTEGER REFERENCES players(id) ON DELETE SET NULL,
 black_player_id INTEGER REFERENCES players(id) ON DELETE SET NULL,
 white_name TEXT NOT NULL, black_name TEXT NOT NULL,
 mode TEXT NOT NULL CHECK(mode IN ('pvp','pvc','coach')),
 minutes INTEGER NOT NULL CHECK(minutes IN (0,5,10)),
 initial_fen TEXT NOT NULL, current_fen TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('active','paused','completed','interrupted')),
 result TEXT NOT NULL DEFAULT '*' CHECK(result IN ('*','1-0','0-1','1/2-1/2')),
 reason TEXT NOT NULL DEFAULT '',
 white_ms INTEGER, black_ms INTEGER,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 ended_at TEXT
);
-- ply 表示一方走一次；每步保存走法、走完后的 FEN 和双方剩余时间。
-- 同一局的步数不能重复；删除整局时，关联的走法一并删除。
CREATE TABLE IF NOT EXISTS game_moves (
 game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
 ply INTEGER NOT NULL CHECK(ply>0),
 uci TEXT NOT NULL, fen TEXT NOT NULL,
 white_ms INTEGER, black_ms INTEGER,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(game_id,ply)
);
-- The orientation column is retained only for compatibility and is not used.
-- 记住选择的串口；旧 orientation 字段仅保留兼容，不再用于旋转棋盘。
CREATE TABLE IF NOT EXISTS board_settings (
 id INTEGER PRIMARY KEY CHECK(id=1),
 port TEXT NOT NULL DEFAULT '', orientation INTEGER NOT NULL DEFAULT 0 CHECK(orientation BETWEEN 0 AND 7)
);
INSERT OR IGNORE INTO board_settings(id) VALUES(1);
PRAGMA user_version=2;
COMMIT;
````

## S41 — pi5/rules/python/scb_rules.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–119**. SHA-256: `be1ba5f9fcd35f4f1030c41a0e647c1f9be9af1e12d97012268e55d2dffc3716`.

Definitions (original line numbers): `Game` L20–L119; `Game.__init__` L24–L69; `Game.close` L71–L74; `Game.__enter__` L76–L77; `Game.__exit__` L79–L80; `Game.text` L82–L86; `Game.fen` L89–L90; `Game.legal_moves` L93–L94; `Game.board_text` L96–L97; `Game.play` L100–L107; `Game.status` L110–L119.

````python
#!/usr/bin/env python3
"""Small Python wrapper around the project's C chess-rules library."""

import ctypes
import os
from pathlib import Path
import sys


PI_ROOT = Path(__file__).resolve().parents[2]
LIBRARY_NAME = "libscb_rules.dylib" if sys.platform == "darwin" else "libscb_rules.so"
LIBRARY_CANDIDATES = [PI_ROOT / "build" / "lib" / LIBRARY_NAME,
                      PI_ROOT.parent / "build" / "lib" / LIBRARY_NAME]
if sys.platform == "darwin":
    LIBRARY_CANDIDATES.append(PI_ROOT.parent / "tools" / "mac_test" / "binaries" / LIBRARY_NAME)
DEFAULT_LIBRARY = next((p for p in LIBRARY_CANDIDATES if p.is_file()), LIBRARY_CANDIDATES[0])
LIBRARY = Path(os.environ.get("SCB_RULES_LIBRARY", str(DEFAULT_LIBRARY)))


class Game:
    """Own a rules-engine game and expose its text-based C API to Python."""

    # Load the native C API with ctypes and create a libchess-backed game.
    def __init__(self, library=LIBRARY, *, fen=None):
        rules = ctypes.CDLL(str(library))
        rules.scb_rules_create.restype = ctypes.c_void_p
        rules.scb_rules_destroy.argtypes = [ctypes.c_void_p]
        for name in ("scb_rules_is_legal_move", "scb_rules_play_move"):
            function = getattr(rules, name)
            function.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            function.restype = ctypes.c_bool
        for name in ("scb_rules_fen", "scb_rules_board_text", "scb_rules_legal_moves"):
            function = getattr(rules, name)
            function.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
            function.restype = ctypes.c_size_t
        for name in (
            "scb_rules_is_checkmate",
            "scb_rules_is_stalemate",
            "scb_rules_is_draw",
            "scb_rules_is_in_check",
        ):
            function = getattr(rules, name)
            function.argtypes = [ctypes.c_void_p]
            function.restype = ctypes.c_bool
        self.rules = rules
        self.move_history = []
        self.handle = None
        if fen is None:
            self.handle = rules.scb_rules_create()
        else:
            if not isinstance(fen, str) or "\0" in fen:
                raise ValueError("FEN syntax: expected one ASCII FEN line")
            try:
                encoded=fen.encode("ascii")
            except UnicodeEncodeError as exc:
                raise ValueError("FEN syntax: ASCII characters only") from exc
            try:
                create=rules.scb_rules_create_fen
            except AttributeError as exc:
                raise RuntimeError("Rebuild the native rules library for Custom Mode support") from exc
            create.argtypes=[ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t]
            create.restype=ctypes.c_void_p
            error=ctypes.create_string_buffer(256)
            self.handle=create(encoded,error,len(error))
            if not self.handle:
                raise ValueError(error.value.decode("ascii") or "Invalid custom position")
        if not self.handle:
            raise RuntimeError("Could not create the chess rules engine.")
        self.initial_fen = self.fen()

    def close(self):
        if self.handle:
            self.rules.scb_rules_destroy(self.handle)
            self.handle = None

    def __enter__(self):
        return self

    def __exit__(self, _exc_type, _exc_value, _traceback):
        self.close()

    def text(self, name, size):
        buffer = ctypes.create_string_buffer(size)
        if not getattr(self.rules, name)(self.handle, buffer, size) and name != "scb_rules_legal_moves":
            raise RuntimeError(f"Could not read {name} from the rules engine.")
        return buffer.value.decode("ascii")

    # Read the logical position from the native rules library in FEN format.
    def fen(self):
        return self.text("scb_rules_fen", 128)

    # Read the legal-move list generated by libchess.
    def legal_moves(self):
        return self.text("scb_rules_legal_moves", 4096).split()

    def board_text(self):
        return self.text("scb_rules_board_text", 256)

    # Ask the native rules layer to validate/apply a move, then record accepted history.
    def play(self, move):
        try:
            accepted = self.rules.scb_rules_play_move(self.handle, move.encode("ascii"))
            if accepted:
                self.move_history.append(move)
            return accepted
        except UnicodeEncodeError:
            return False

    # Read check, checkmate, stalemate and supported draw conditions from the rules layer.
    def status(self):
        if self.rules.scb_rules_is_checkmate(self.handle):
            return "Checkmate. White wins." if self.fen().split()[1] == "b" else "Checkmate. Black wins."
        if self.rules.scb_rules_is_stalemate(self.handle):
            return "Stalemate."
        if self.rules.scb_rules_is_draw(self.handle):
            return "Draw by repetition or the 50-move rule."
        if self.rules.scb_rules_is_in_check(self.handle):
            return "Check."
        return ""
````

## S42 — pi5/rules/src/libchess_adapter.cpp

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–164**. SHA-256: `3d138a17ea88bc0abb8b1998af7c5aeded8138903b3ccdf7dd57762206c24e96`.

Definitions (original line numbers): `copy_text` L19; `piece_character` L28; `scb_rules_create` L47; `scb_rules_create_fen` L56; `scb_rules_destroy` L71; `scb_rules_is_legal_move` L76; `scb_rules_play_move` L88; `scb_rules_side_to_move` L100; `scb_rules_is_in_check` L105; `scb_rules_is_checkmate` L109; `scb_rules_is_stalemate` L113; `scb_rules_is_draw` L117; `scb_rules_fen` L121; `scb_rules_board_text` L126; `scb_rules_legal_moves` L147.

````cpp
#include "scb/libchess_adapter.h"

#include <libchess/position.hpp>

#include <cctype>
#include <cstring>
#include <new>
#include <string>
#include "fen_validation.h"

// 真正的 libchess 棋盘藏在这里，C 文件只会看到一个指针。
struct ScbRulesGame {
    libchess::Position position{"startpos"};
};

namespace {

// 把 C++ 字符串交给 C 使用，空间不够时就直接返回失败。
size_t copy_text(const std::string &text, char *output, size_t capacity) {
    if (output == nullptr || capacity == 0 || text.size() + 1 > capacity) {
        if (output != nullptr && capacity > 0) output[0] = '\0';
        return 0;
    }
    std::memcpy(output, text.c_str(), text.size() + 1);
    return text.size();
}

char piece_character(const libchess::Position &position, int square) {
    static constexpr char symbols[] = "pnbrqk";
    const libchess::Square location{square};
    const libchess::Piece piece = position.piece_on(location);
    if (piece == libchess::Piece::None) return '.';

    // 白棋显示成大写，黑棋显示成小写，看起来更直观。
    char symbol = symbols[static_cast<int>(piece)];
    if (position.occupancy(libchess::Side::White).get(location)) {
        symbol = static_cast<char>(std::toupper(static_cast<unsigned char>(symbol)));
    }
    return symbol;
}

}  

// 从这里开始都是给 C 文件调用的接口。
extern "C" {

ScbRulesGame *scb_rules_create(void) {
    try {
        return new ScbRulesGame;
    } catch (...) {
        // 创建失败时不让异常跑进 C 代码，用空指针表示失败。
        return nullptr;
    }
}

ScbRulesGame *scb_rules_create_fen(const char *fen, char *error, size_t capacity) {
    if(error && capacity) error[0]='\0';
    try {
        auto normalized=checked_fen(fen);
        ScbRulesGame *game=new ScbRulesGame;
        game->position.set_fen(normalized);
        return game;
    } catch(const std::exception &exc) {
        copy_text(exc.what(), error, capacity);
    } catch(...) {
        copy_text("Could not initialize custom position", error, capacity);
    }
    return nullptr;
}

void scb_rules_destroy(ScbRulesGame *game) {
    delete game;
}

/* Expose libchess legal-move validation through the C API used by Python/C callers. */
bool scb_rules_is_legal_move(const ScbRulesGame *game, const char *uci) {
    if (game == nullptr || uci == nullptr) return false;
    try {
        // parse_move 找不到这个合法走法时会报错。
        (void)game->position.parse_move(uci);
        return true;
    } catch (...) {
        return false;
    }
}

/* Parse a legal UCI move and apply it to the native logical position. */
bool scb_rules_play_move(ScbRulesGame *game, const char *uci) {
    if (game == nullptr || uci == nullptr) return false;
    try {
        // 先让 libchess 检查，确认没问题后再更新棋盘。
        const libchess::Move move = game->position.parse_move(uci);
        game->position.makemove(move);
        return true;
    } catch (...) {
        return false;
    }
}

ScbRulesSide scb_rules_side_to_move(const ScbRulesGame *game) {
    if (game == nullptr || game->position.turn() == libchess::Side::White) return SCB_RULES_WHITE;
    return SCB_RULES_BLACK;
}

bool scb_rules_is_in_check(const ScbRulesGame *game) {
    return game != nullptr && game->position.in_check();
}

bool scb_rules_is_checkmate(const ScbRulesGame *game) {
    return game != nullptr && game->position.is_checkmate();
}

bool scb_rules_is_stalemate(const ScbRulesGame *game) {
    return game != nullptr && game->position.is_stalemate();
}

bool scb_rules_is_draw(const ScbRulesGame *game) {
    return game != nullptr && game->position.is_draw();
}

size_t scb_rules_fen(const ScbRulesGame *game, char *output, size_t capacity) {
    if (game == nullptr) return 0;
    return copy_text(game->position.get_fen(), output, capacity);
}

size_t scb_rules_board_text(const ScbRulesGame *game, char *output, size_t capacity) {
    if (game == nullptr) return 0;

    std::string text;
    text.reserve(160);
    // 从第八行往下打印，就是平常看到的白方视角。
    for (int rank = 7; rank >= 0; --rank) {
        text += static_cast<char>('1' + rank);
        text += ' ';
        for (int file = 0; file < 8; ++file) {
            text += piece_character(game->position, rank * 8 + file);
            text += ' ';
        }
        text += '\n';
    }
    text += "  a b c d e f g h\n";
    text += game->position.turn() == libchess::Side::White ? "White to move\n" : "Black to move\n";
    return copy_text(text, output, capacity);
}

/* Export libchess legal moves as UCI text, normalizing castling notation. */
size_t scb_rules_legal_moves(const ScbRulesGame *game, char *output, size_t capacity) {
    if (game == nullptr) return 0;

    std::string text;
    for (const libchess::Move &move : game->position.legal_moves()) {
        if (!text.empty()) text += ' ';
        if (move.type() == libchess::MoveType::ksc) {
            text += game->position.turn() == libchess::Side::White ? "e1g1" : "e8g8";
        } else if (move.type() == libchess::MoveType::qsc) {
            text += game->position.turn() == libchess::Side::White ? "e1c1" : "e8c8";
        } else {
            text += static_cast<std::string>(move);
        }
    }
    return copy_text(text, output, capacity);
}

}  // extern "C"
````

## S43 — pi5/app/stockfish_engine.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–241**. SHA-256: `2a8d763f9b5f7a40a866e931b5789a7f70ce0c689851484b3fef7b4f381a1f2b`.

Definitions (original line numbers): `EngineError` L23–L24; `resolve_engine` L27–L43; `Stockfish` L46–L211; `Stockfish.__init__` L48–L81; `Stockfish._read_output` L84–L89; `Stockfish._send` L92–L99; `Stockfish._until` L101–L120; `Stockfish._ready` L122–L124; `Stockfish.new_game` L126–L129; `Stockfish.best_move` L132–L181; `Stockfish.choose` L184–L186; `Stockfish.close` L188–L205; `Stockfish.__enter__` L207–L208; `Stockfish.__exit__` L210–L211; `self_test` L214–L226.

````python
"""Local Stockfish process, using UCI. No network or cloud API is used."""
from __future__ import annotations

import os
import platform
import queue
import re
import shutil
import subprocess
import threading
import time
from collections import deque
from pathlib import Path
from software_limits import (DEFAULT_MOVE_TIME_MS, MAX_ENGINE_TURN_MS,
                             DEFAULT_ENGINE_THREADS, DEFAULT_ENGINE_HASH_MB)

ROOT = Path(__file__).resolve().parents[1]
BUNDLED = ROOT / "engines" / "stockfish" / "stockfish-linux-arm64-universal"
MOVE = re.compile(r"[a-h][1-8][a-h][1-8][qrbn]?\Z")
START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"


class EngineError(RuntimeError):
    pass


def resolve_engine(executable=None):
    explicit = executable or os.environ.get("STOCKFISH_EXECUTABLE")
    if explicit:
        candidate = Path(explicit).expanduser().resolve()
    elif platform.system() == "Linux" and platform.machine().lower() in {"aarch64", "arm64"}:
        candidate = BUNDLED
    elif platform.system() == "Darwin" and (ROOT.parent / "tools" / "mac_test" / "binaries" / "stockfish-macos-universal").is_file():
        candidate = ROOT.parent / "tools" / "mac_test" / "binaries" / "stockfish-macos-universal"
    else:
        found = shutil.which("stockfish")
        candidate = Path(found) if found else Path("/usr/games/stockfish")
    if not candidate.is_file():
        raise EngineError("Stockfish not found. Restore the bundled engine for your platform "
                          "or use --engine or STOCKFISH_EXECUTABLE for another build.")
    if not os.access(candidate, os.X_OK):
        raise EngineError(f"Engine is not executable. Run: chmod +x {candidate}")
    return candidate


class Stockfish:
    # Launch the local Stockfish process, complete UCI setup and configure engine options.
    def __init__(self, executable=None, threads=DEFAULT_ENGINE_THREADS,
                 hash_mb=DEFAULT_ENGINE_HASH_MB, skill=10, startup_timeout=15):
        if not 1 <= threads <= 4 or not 16 <= hash_mb <= 512 or not 0 <= skill <= 20:
            raise ValueError("Use threads 1..4, hash 16..512 MB, skill 0..20")
        self.executable = resolve_engine(executable)
        self.name = "Stockfish"
        self.options = set()
        self._lines = queue.Queue()
        self._recent = deque(maxlen=12)
        self._transaction = threading.Lock()
        self._closed = False
        self.last_search_ms = None
        try:
            self.process = subprocess.Popen(
                [str(self.executable)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, bufsize=1,
            )
        except OSError as exc:
            raise EngineError(f"Cannot run {self.executable}: {exc}") from exc
        self._reader = threading.Thread(target=self._read_output, daemon=True)
        self._reader.start()
        try:
            self._send("uci")
            self._until(lambda line: line == "uciok", startup_timeout)
            for name, value in [("Threads", threads), ("Hash", hash_mb),
                                ("Ponder", "false"), ("UCI_Chess960", "false"),
                                ("Skill Level", skill)]:
                if name in self.options:
                    self._send(f"setoption name {name} value {value}")
            self._ready(startup_timeout)
            self.new_game()
        except Exception:
            self.close()
            raise

    # Read engine output in the background so searches do not block pipe reception.
    def _read_output(self):
        try:
            for line in self.process.stdout:
                self._lines.put(line.rstrip("\r\n"))
        finally:
            self._lines.put(None)

    # Write one UCI command to the local engine process.
    def _send(self, command):
        if self._closed or self.process.poll() is not None:
            raise EngineError("Stockfish process is not running")
        try:
            self.process.stdin.write(command + "\n")
            self.process.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise EngineError("Stockfish process disconnected") from exc

    def _until(self, predicate, timeout):
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Stockfish response timed out")
            try:
                line = self._lines.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError("Stockfish response timed out") from exc
            if line is None:
                raise EngineError("Stockfish exited: " + " / ".join(self._recent))
            self._recent.append(line)
            if line.startswith("id name "):
                self.name = line[8:]
            match = re.match(r"option name (.+?) type ", line)
            if match:
                self.options.add(match[1])
            if predicate(line):
                return line

    def _ready(self, timeout=5):
        self._send("isready")
        self._until(lambda line: line == "readyok", timeout)

    def new_game(self):
        with self._transaction:
            self._send("ucinewgame")
            self._ready()

    # Send position/go through UCI, enforce the response budget and validate bestmove.
    def best_move(self, fen, legal_moves, movetime_ms=DEFAULT_MOVE_TIME_MS, history=None, *, initial_fen=START_FEN):
        # Short searches remain available to explicit diagnostic/test callers.
        if not isinstance(movetime_ms, int) or not 50 <= movetime_ms <= MAX_ENGINE_TURN_MS:
            raise ValueError("movetime_ms must be 50..5000 (game entry points use 2000..5000)")
        legal = tuple(legal_moves)
        if not legal:
            return None
        if not all(isinstance(m, str) and MOVE.fullmatch(m) for m in legal):
            raise ValueError("Invalid legal-move list")
        if not isinstance(fen, str) or any(ord(ch) < 32 or ord(ch) > 126 for ch in fen):
            raise ValueError("FEN must be one ASCII line")
        if len(fen.split()) != 6:
            raise ValueError("Expected complete six-field FEN")
        if history is not None:
            history = tuple(history)
            if not all(isinstance(m, str) and MOVE.fullmatch(m) for m in history):
                raise ValueError("Invalid game history")
        if not isinstance(initial_fen, str) or len(initial_fen.split()) != 6 or any(ord(c)<32 or ord(c)>126 for c in initial_fen):
            raise ValueError("Expected one ASCII six-field starting FEN")
        with self._transaction:
            started = time.monotonic()
            deadline = started + MAX_ENGINE_TURN_MS / 1000
            try:
                self._ready(min(1.0, deadline - time.monotonic()))
                if history is None:
                    self._send("position fen " + fen)
                else:
                    # Preserve repetition history when using our start-position Game.
                    self._send(("position startpos" if initial_fen == START_FEN else "position fen " + initial_fen) + (" moves " + " ".join(history) if history else ""))
                remaining_ms = int((deadline - time.monotonic()) * 1000) - 50
                if remaining_ms < 1:
                    raise TimeoutError("Engine turn exceeded the 5-second response budget")
                search_ms = min(movetime_ms, remaining_ms)
                self._send(f"go movetime {search_ms} searchmoves " + " ".join(legal))
                result = self._until(lambda line: line.startswith("bestmove "),
                                     min(search_ms / 1000 + 0.5, deadline - time.monotonic()))
                self.last_search_ms = (time.monotonic() - started) * 1000
                if self.last_search_ms >= MAX_ENGINE_TURN_MS:
                    raise TimeoutError("Engine turn exceeded the 5-second response budget")
            except TimeoutError:
                # An uncertain search is discarded; never reuse a stale bestmove.
                try:
                    self._send("stop")
                finally:
                    self.close()
                raise
            move = result.split()[1]
            if move not in legal:
                raise EngineError(f"Stockfish returned a move rejected by the rules layer: {move}")
            return move

    # Adapt the Game position, legal moves and history to best_move().
    def choose(self, game, movetime_ms=DEFAULT_MOVE_TIME_MS):
        return self.best_move(game.fen(), game.legal_moves(), movetime_ms,
                              getattr(game, "move_history", None))

    def close(self):
        if self._closed:
            return
        try:
            if self.process.poll() is None:
                self._send("quit")
                try:
                    self.process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait(timeout=2)
        finally:
            self._closed = True
            if self.process.stdin:
                self.process.stdin.close()
            self._reader.join(timeout=1)
            if self.process.stdout:
                self.process.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def self_test(executable=None):
    import hashlib
    opening = [f"{f}2{f}{rank}" for f in "abcdefgh" for rank in "34"] + ["b1a3", "b1c3", "g1f3", "g1h3"]
    black = [f"{f}7{f}{rank}" for f in "abcdefgh" for rank in "65"] + ["b8a6", "b8c6", "g8f6", "g8h6"]
    with Stockfish(executable) as engine:
        first = engine.best_move(START_FEN, opening, 100)
        reply = engine.best_move("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
                                 black, 100, history=["e2e4"])
        return {"engine": engine.name, "executable": str(engine.executable),
                "sha256": hashlib.sha256(engine.executable.read_bytes()).hexdigest(),
                "platform": platform.system(), "machine": platform.machine(),
                "uci_handshake": "passed", "start_position_move": first,
                "reply_to_e2e4": reply, "legal_move_check": "passed", "network_used": False}


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description="Test the bundled local Stockfish engine")
    parser.add_argument("--engine")
    parser.add_argument("--self-test", action="store_true", required=True)
    parser.add_argument("--report")
    args = parser.parse_args()
    result = self_test(args.engine)
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    print(serialized)
    if args.report:
        Path(args.report).write_text(serialized + "\n", encoding="utf-8")
````

## S44 — pi5/app/ui_coach.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–15**. SHA-256: `ba85c746bd7193482cb53d01959780962afe6cc8017aba7ad2c77057bb94f838`.

Definitions (original line numbers): `request_ui_coaching` L8–L15.

````python
"""Noninteractive UI adapter for the existing OpenRouter coaching transport."""
import os

from api_key_store import load_api_key
from openrouter_engine import OpenRouter, OpenRouterError, ask_coaching_hint


def request_ui_coaching(fen, legal):
    # 只在已选择 coaching 的回合读取本机 Key，不在 GUI 后台弹出终端输入。
    key = os.environ.get("OPENROUTER_API_KEY", "").strip() or load_api_key()
    if not key:
        raise OpenRouterError("No AI coaching key is saved on this Pi. Set it up, then retry.", retryable=False)
    provider = OpenRouter(key, timeout=8, attempts=1, report=lambda *_: None)
    # 向工作线程传局面和合法走法的快照，不共享可变的棋规对象。
    return ask_coaching_hint(fen, legal, provider.api_key, provider.model, provider.timeout)
````

## S45 — pi5/app/openrouter_engine.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–262**. SHA-256: `11d25b0069eda9eae4df5f287780a4b3db1f8e5cbc8d19776b9b420350ccf3ed`.

Definitions (original line numbers): `CoachingHint` L22–L24; `OpenRouterError` L27–L30; `OpenRouterError.__init__` L28–L30; `validate_api_key` L33–L42; `read_response` L45–L87; `api_error` L90–L113; `chat_completion` L116–L162; `legal_position` L165–L172; `ask_ai_move` L175–L187; `ask_coaching_hint` L190–L217; `OpenRouter` L220–L262; `OpenRouter.__init__` L221–L229; `OpenRouter.choose` L231–L238; `OpenRouter.coach` L240–L246; `OpenRouter._retry` L248–L256; `OpenRouter.__enter__` L258–L259; `OpenRouter.__exit__` L261–L262.

````python
"""OpenRouter chess opponent. Only validated UCI moves leave this module.

API reference: https://openrouter.ai/docs/api/api-reference/chat/create-a-chat-completion
"""
from __future__ import annotations

import json
import gzip
import os
import re
import zlib
from http.client import HTTPException
from dataclasses import dataclass
from urllib import error, request

ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
MOVE = re.compile(r"[a-h][1-8][a-h][1-8][qrbn]?\Z")
MAX_RESPONSE_BYTES = 2 * 1024 * 1024


@dataclass(frozen=True)
class CoachingHint:
    move: str
    hint: str


class OpenRouterError(RuntimeError):
    def __init__(self, message, retryable=True):
        super().__init__(message)
        self.retryable = retryable


def validate_api_key(value):
    if not isinstance(value, str) or not value.strip():
        raise OpenRouterError("Set OPENROUTER_API_KEY before starting AI Mode.", retryable=False)
    key = value.strip()
    if any(not 33 <= ord(character) <= 126 for character in key):
        raise OpenRouterError(
            "OPENROUTER_API_KEY contains non-ASCII characters, spaces or control characters. "
            "Paste your actual OpenRouter API key; replace any placeholder text.", retryable=False,
        )
    return key


def read_response(response):
    """Expose only response-format metadata, never raw bodies or credentials."""
    headers = getattr(response, "headers", {}) or {}
    media_type = headers.get("Content-Type", "unknown").split(";", 1)[0].strip().lower()
    if not re.fullmatch(r"[a-z0-9.+-]+/[a-z0-9.+-]+", media_type):
        media_type = "unknown"
    encoding = headers.get("Content-Encoding", "identity").strip().lower()
    if encoding not in {"identity", "gzip", "deflate"}:
        raise OpenRouterError("OpenRouter returned unsupported response compression. Check your network/proxy.",
                              retryable=False)
    status = getattr(response, "status", None)
    status = str(status) if isinstance(status, int) else "unknown"
    raw = response.read(MAX_RESPONSE_BYTES + 1)
    details = f"HTTP {status}, type={media_type}, encoding={encoding}, bytes={len(raw)}"
    if len(raw) > MAX_RESPONSE_BYTES:
        raise OpenRouterError(f"OpenRouter response exceeded the size limit ({details}).", retryable=False)
    try:
        if encoding == "gzip" or raw.startswith(b"\x1f\x8b"):
            raw = gzip.decompress(raw)
        elif encoding == "deflate":
            raw = zlib.decompress(raw)
    except (OSError, EOFError, zlib.error) as exc:
        raise OpenRouterError(f"OpenRouter returned damaged compressed data ({details}).") from exc
    if len(raw) > MAX_RESPONSE_BYTES:
        raise OpenRouterError(f"OpenRouter decoded response exceeded the size limit ({details}).", retryable=False)
    try:
        text = raw.decode("utf-8-sig").strip().lstrip("\ufeff").lstrip()
    except UnicodeError as exc:
        raise OpenRouterError(f"OpenRouter returned non-UTF-8 data ({details}). Check your network/proxy.") from exc
    if not text:
        raise OpenRouterError(f"OpenRouter returned an empty response ({details}). Try again or check your network/proxy.")
    if media_type == "text/html" or text.lower().startswith(("<!doctype html", "<html")):
        raise OpenRouterError(f"OpenRouter returned an HTML page instead of API JSON ({details}). "
                              "Check your network/proxy or a sign-in/block page.", retryable=False)
    if media_type == "text/event-stream" or text.startswith(("data:", ": OPENROUTER")):
        raise OpenRouterError(f"OpenRouter returned an event stream despite stream=false ({details}). "
                              "Check your network/proxy.", retryable=False)
    try:
        return json.loads(text)
    except ValueError as exc:
        raise OpenRouterError(f"OpenRouter returned malformed JSON ({details}; "
                              f"line={getattr(exc, 'lineno', 'unknown')}, column={getattr(exc, 'colno', 'unknown')}). "
                              "The response may be incomplete; retry or check your network/proxy.") from exc


def api_error(result, status=None, retry_after=None):
    """Report actionable API error codes without echoing arbitrary server text."""
    problem = result.get("error") if isinstance(result, dict) else None
    code = problem.get("code", status) if isinstance(problem, dict) else status
    if isinstance(code, str) and code.isdecimal():
        code = int(code)
    if not isinstance(code, int):
        code = None
    hints = {
        400: "Check the model ID and request settings.",
        401: "Check your OpenRouter API key; use --set-api-key to replace the saved key.",
        402: "Check your OpenRouter account credits and spending limits.",
        403: "Check your account permissions and model access.",
        404: "Check OPENROUTER_MODEL or --model.",
        429: "Rate limit reached; wait before retrying.",
        503: "No available provider; try again later or choose another model.",
    }
    retryable = code is None or code == 408 or code >= 500
    message = f"OpenRouter API error {code if code is not None else 'unknown'}. "
    message += hints.get(code, "Try again or choose another OpenRouter model.")
    if retry_after is not None:
        message += " The server requested a delay; wait before retrying."
        retryable = False
    return OpenRouterError(message, retryable=retryable)


def chat_completion(messages, api_key, model, timeout=120):
    """Shared HTTP transport for the opponent and the coach."""
    api_key = validate_api_key(api_key)
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": 2048,
        "stream": False,
    }
    api_request = request.Request(
        ENDPOINT, data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
                 "Accept": "application/json", "Accept-Encoding": "identity",
                 "User-Agent": "Smart-Chess-Board/1.0"},
        method="POST",
    )
    try:
        with request.urlopen(api_request, timeout=timeout) as response:
            result = read_response(response)
    except error.HTTPError as exc:
        try:
            result = read_response(exc)
        except OpenRouterError as detail:
            raise OpenRouterError(f"OpenRouter HTTP {exc.code}. {detail}",
                                  retryable=detail.retryable and (exc.code == 408 or exc.code >= 500)) from exc
        finally:
            exc.close()
        raise api_error(result, exc.code, (exc.headers or {}).get("Retry-After")) from exc
    except KeyboardInterrupt as exc:
        raise OpenRouterError("OpenRouter request cancelled.", retryable=False) from exc
    except (error.URLError, TimeoutError, OSError, HTTPException) as exc:
        raise OpenRouterError("OpenRouter connection failed or timed out.") from exc
    if not isinstance(result, dict):
        raise OpenRouterError("OpenRouter returned an unexpected response format.")
    if result.get("error"):
        raise api_error(result)
    choices = result.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise OpenRouterError("OpenRouter returned no move.")
    choice = choices[0]
    message = choice.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if choice.get("finish_reason") in {"error", "content_filter", "length"}:
        raise OpenRouterError("OpenRouter did not finish a move; try again or choose another model.")
    if not isinstance(content, str) or not content.strip():
        raise OpenRouterError("OpenRouter returned no move; try again or choose another model.")
    return content.strip()


def legal_position(fen, legal_moves):
    fields = fen.split()
    legal = tuple(legal_moves)
    if len(fields) != 6 or fields[1] not in {"w", "b"}:
        raise ValueError("Expected a complete chess FEN")
    if not legal or not all(isinstance(m, str) and MOVE.fullmatch(m) for m in legal):
        raise ValueError("Expected legal UCI moves")
    return ("White" if fields[1] == "w" else "Black"), legal


def ask_ai_move(fen, legal_moves, api_key, model, timeout=120):
    """Keep the original OpenRouter request method, with side-aware prompts."""
    side, legal = legal_position(fen, legal_moves)
    messages = [
        {"role": "system", "content": f"You play {side} in standard chess. "
         "Pick one move from the supplied legal UCI moves. "
         "Reply with only that move, with no other text."},
        {"role": "user", "content": f"FEN: {fen}\nLegal UCI moves: {' '.join(legal)}"},
    ]
    move = chat_completion(messages, api_key, model, timeout).lower()
    if move not in legal:
        raise OpenRouterError("OpenRouter returned a move outside the legal-move list.")
    return move


def ask_coaching_hint(fen, legal_moves, api_key, model, timeout=120):
    side, legal = legal_position(fen, legal_moves)
    messages = [
        {"role": "system", "content": f"You coach {side}, the player to move, in a game between two humans. "
         "Recommend exactly one move from the supplied legal UCI moves and explain its purpose "
         "in one short English sentence, at most 20 words. Focus only on this player's next move. "
         'Return only a JSON object with string fields "move" and "hint", without Markdown.'},
        {"role": "user", "content": f"FEN: {fen}\nLegal UCI moves: {' '.join(legal)}"},
    ]
    content = chat_completion(messages, api_key, model, timeout)
    try:
        advice = json.loads(content)
    except ValueError as exc:
        raise OpenRouterError("AI coach returned an invalid hint format; try again.") from exc
    if not isinstance(advice, dict):
        raise OpenRouterError("AI coach returned an invalid hint format; try again.")
    move, hint = advice.get("move"), advice.get("hint")
    if not isinstance(move, str) or move.strip().lower() not in legal:
        raise OpenRouterError("AI coach suggested a move outside the legal-move list.")
    if not isinstance(hint, str) or not hint.strip() or len(hint) > 1000:
        raise OpenRouterError("AI coach returned no usable explanation; try again.")
    hint = " ".join(hint.split())
    if not hint.isprintable():
        raise OpenRouterError("AI coach returned an unusable explanation; try again.")
    words = hint.split()
    if len(words) > 20:
        hint = " ".join(words[:20]) + "..."
    return CoachingHint(move.strip().lower(), hint)


class OpenRouter:
    def __init__(self, api_key=None, model=None, timeout=120, attempts=3, report=print):
        self.api_key = validate_api_key(api_key if api_key is not None else os.environ.get("OPENROUTER_API_KEY", ""))
        self.model = (model or os.environ.get("OPENROUTER_MODEL") or "openrouter/free").strip()
        if not self.model or any(ord(c) < 32 for c in self.model):
            raise ValueError("Provide a valid OpenRouter model ID")
        if timeout <= 0 or not 1 <= attempts <= 3:
            raise ValueError("Use a positive timeout and 1..3 attempts")
        self.timeout, self.attempts, self.report = timeout, attempts, report
        self.name = f"OpenRouter ({self.model})"

    def choose(self, game, movetime_ms=500):
        # movetime_ms configures Stockfish only; OpenRouter uses its HTTP timeout.
        legal = tuple(game.legal_moves())
        if not legal:
            return None
        fen = game.fen()
        return self._retry(lambda: ask_ai_move(fen, legal, self.api_key, self.model, self.timeout),
                           "AI is thinking")

    def coach(self, game):
        legal = tuple(game.legal_moves())
        if not legal:
            return None
        fen = game.fen()
        return self._retry(lambda: ask_coaching_hint(fen, legal, self.api_key, self.model, self.timeout),
                           "AI coach is thinking")

    def _retry(self, operation, label):
        for attempt in range(1, self.attempts + 1):
            self.report(f"{label}... (attempt {attempt}/{self.attempts})")
            try:
                return operation()
            except OpenRouterError as exc:
                if not exc.retryable or attempt == self.attempts:
                    raise
                self.report(str(exc))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass
````

## S46 — pi5/app/coaching.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–147**. SHA-256: `26686d0b29168846f9eb5235e906f4f5593fa5724561aa2015f84338dd544bce`.

Definitions (original line numbers): `add_coaching_arguments` L14–L17; `configure_coaching` L20–L38; `CoachingSession` L41–L118; `CoachingSession.__init__` L42–L49; `CoachingSession._notify_hint` L51–L53; `CoachingSession.show_settings` L55–L57; `CoachingSession.show_hint` L59–L89; `CoachingSession.handle_command` L91–L112; `CoachingSession.__enter__` L114–L115; `CoachingSession.__exit__` L117–L118; `run` L121–L147.

````python
"""Two human players, with independently optional OpenRouter coaching."""
from contextlib import ExitStack
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rules" / "python"))
from scb_rules import Game
from openrouter_engine import OpenRouterError
from opponents import create_openrouter

SIDES = {"w": "White", "b": "Black"}


def add_coaching_arguments(parser):
    parser.add_argument("--coaching", action="store_true", help="Two human players with optional AI hints")
    parser.add_argument("--coach-white", choices=["on", "off"], help="White's independent coaching setting")
    parser.add_argument("--coach-black", choices=["on", "off"], help="Black's independent coaching setting")


def configure_coaching(args):
    settings = {}
    for side, name in SIDES.items():
        setting = getattr(args, f"coach_{name.lower()}", None)
        while setting is None:
            try:
                answer = input(f"{name} AI coaching [on/off] > ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                return None
            if answer in {"q", "quit"}:
                return None
            if answer in {"on", "enable", "yes", "y", "1"}:
                setting = "on"
            elif answer in {"off", "disable", "no", "n", "0"}:
                setting = "off"
            else:
                print("Choose on or off (or quit).")
        settings[side] = setting == "on"
    return settings


class CoachingSession:
    def __init__(self, game, settings, coach_factory, report=print, on_hint=None):
        self.game, self.report = game, report
        self.enabled = dict(settings)
        self.coach_factory = coach_factory
        self._coach = None
        self._resources = ExitStack()
        self._last_position = None
        self.on_hint = on_hint

    def _notify_hint(self, advice):
        if self.on_hint:
            self.on_hint(advice)

    def show_settings(self):
        self.report("AI Coaching: " + ", ".join(
            f"{name}={'ON' if self.enabled[side] else 'OFF'}" for side, name in SIDES.items()))

    def show_hint(self, force=False):
        fen = self.game.fen()
        side = fen.split()[1]
        if not self.enabled[side]:
            self._notify_hint(None)
            if force:
                self.report(f"{SIDES[side]} coaching is OFF. Use coach {SIDES[side].lower()} on to enable it.")
            return None
        status = self.game.status()
        if status and status != "Check.":
            self._notify_hint(None)
            return None
        if not force and self._last_position == fen:
            return None
        self._last_position = fen
        self._notify_hint(None)
        try:
            if self._coach is None:
                self._coach = self._resources.enter_context(self.coach_factory())
            advice = self._coach.coach(self.game)
            if advice is None:
                return None
            if advice.move not in self.game.legal_moves():
                raise OpenRouterError("AI coach suggested an illegal move.")
        except OpenRouterError as exc:
            self.report(f"AI Coaching unavailable: {exc}")
            self.report("Both players can continue. Enter hint to retry on an enabled turn.")
            return None
        self.report(f"AI Coaching [{SIDES[side]}] > {advice.move}: {advice.hint}")
        self._notify_hint(advice)
        return advice

    def handle_command(self, line):
        parts = line.split()
        if parts == ["hint"]:
            self.show_hint(force=True)
            return True
        if parts == ["coach"]:
            self.show_settings()
            return True
        if parts and parts[0] == "coach":
            if len(parts) == 3 and parts[1] in {"white", "black"} and parts[2] in {"on", "off"}:
                side = parts[1][0]
                self.enabled[side] = parts[2] == "on"
                self.show_settings()
                if self.game.fen().split()[1] == side:
                    if self.enabled[side]:
                        self.show_hint(force=True)
                    else:
                        self._notify_hint(None)
            else:
                self.report("Use coach white on/off, coach black on/off, coach, or hint.")
            return True
        return False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return self._resources.__exit__(*args)


def run(args):
    settings = configure_coaching(args)
    if settings is None:
        return 0
    with Game() as game, CoachingSession(game, settings, lambda: create_openrouter(args.model)) as coaching:
        print("AI Coaching: two human players. Hints are optional; enter your own move.")
        print("Commands: e2e4, coach white on/off, coach black on/off, coach, hint, quit.")
        coaching.show_settings()
        while True:
            print(game.board_text())
            status = game.status()
            if status:
                print(status)
                if status != "Check.":
                    return 0
            coaching.show_hint()
            side = game.fen().split()[1]
            try:
                line = input(f"{SIDES[side]} > ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                return 0
            if line in {"q", "quit"}:
                return 0
            if coaching.handle_command(line):
                continue
            if not game.play(line):
                print("Illegal move. Position unchanged.")
````

## S47 — pi5/app/opponents.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–65**. SHA-256: `726cbf83cf4bc631cdc217eb6b2b5f32a0aeed9baf20fed128afab4beeff57fa`.

Definitions (original line numbers): `add_opponent_arguments` L15–L26; `prompt_api_key` L29–L38; `configure_api_key` L41–L44; `create_openrouter` L47–L59; `create_opponent` L62–L65.

````python
"""Shared opponent options for keyboard and physical-board games."""
import argparse
import getpass
import os
import sys
import warnings

from openrouter_engine import OpenRouter, OpenRouterError
from api_key_store import load_api_key, save_api_key
from stockfish_engine import Stockfish
from software_limits import (game_move_time, DEFAULT_MOVE_TIME_MS,
                             DEFAULT_ENGINE_THREADS, DEFAULT_ENGINE_HASH_MB)


def add_opponent_arguments(parser, default="local"):
    parser.add_argument("--opponent", choices=["local", "openrouter"], default=default,
                        help="local = Stockfish; openrouter = AI Mode")
    parser.add_argument("--computer", choices=["white", "black"], default="black")
    parser.add_argument("--engine", help="Local Stockfish executable")
    parser.add_argument("--movetime", type=game_move_time, default=DEFAULT_MOVE_TIME_MS,
                        help="Local search time in milliseconds (2000..5000; default 3000)")
    parser.add_argument("--skill", type=int, choices=range(21), default=10,
                        help="Local Stockfish skill (0..20)")
    parser.add_argument("--threads", type=int, default=DEFAULT_ENGINE_THREADS)
    parser.add_argument("--hash", type=int, default=DEFAULT_ENGINE_HASH_MB, dest="hash_mb")
    parser.add_argument("--model", help="OpenRouter model ID (or OPENROUTER_MODEL)")


def prompt_api_key():
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            return getpass.getpass("OpenRouter API Key (hidden; remembered locally): ")
    except (EOFError, KeyboardInterrupt) as exc:
        raise OpenRouterError("AI Mode setup cancelled.", retryable=False) from exc
    except getpass.GetPassWarning as exc:
        raise OpenRouterError("Cannot hide API key input in this terminal. "
                              "Use Terminal or set OPENROUTER_API_KEY.", retryable=False) from exc


def configure_api_key():
    save_api_key(prompt_api_key())
    print("OpenRouter key saved locally. Future games will load it automatically.")
    return 0


def create_openrouter(model=None):
    key = os.environ.get("OPENROUTER_API_KEY", "").strip() or load_api_key()
    entered = not key and sys.stdin.isatty()
    if entered:
        key = prompt_api_key()
    provider = OpenRouter(api_key=key, model=model)
    if entered:
        try:
            save_api_key(provider.api_key)
            print("OpenRouter key remembered locally for future games.")
        except OpenRouterError as exc:
            print(f"{exc} The key is available for this game only.", file=sys.stderr)
    return provider


def create_opponent(args):
    if args.opponent == "openrouter":
        return create_openrouter(args.model)
    return Stockfish(args.engine, args.threads, args.hash_mb, args.skill)
````

## S48 — pi5/app/move_guidance.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–62**. SHA-256: `eda367c7d67f4e77b2c960658efa1e9f161ecf94c15622e176377dc9e00bf94c`.

Definitions (original line numbers): `add_led_hint_arguments` L10–L12; `MoveGuidance` L15–L62; `MoveGuidance.__init__` L16–L21; `MoveGuidance._send` L23–L24; `MoveGuidance.start` L26–L38; `MoveGuidance.update` L40–L57; `MoveGuidance.clear` L59–L62.

````python
"""Non-blocking square LED guidance using the existing ESP32 line protocol."""
import time

from software_limits import FEEDBACK_ACK_TIMEOUT_S

HINT_DELAY_S = 5.0
HINT_BLINK_HALF_PERIOD_S = 0.5


def add_led_hint_arguments(parser):
    parser.add_argument("--led-hints", choices=["staged", "both"], default="staged",
                        help="Square LEDs: source first, then blinking destination (default), or both steady")


class MoveGuidance:
    def __init__(self, link, mode="staged", clock=None):
        if mode not in {"staged", "both"}:
            raise ValueError("LED hint mode must be staged or both")
        self.link, self.mode = link, mode
        self._clock = clock or time.monotonic
        self.move = None

    def _send(self, command):
        self.link.request(command, timeout=FEEDBACK_ACK_TIMEOUT_S)

    def start(self, move, mask):
        self.move = move
        self._started_at = self._clock()
        self._destination_at = None
        self._target_on = False
        source_index = (int(move[1]) - 1) * 8 + ord(move[0]) - ord("a")
        self._source_bit = 1 << source_index
        self._source_seen = mask is not None and bool(mask & self._source_bit)
        if self.mode == "both":
            self._send(f"MARK {move[:2]} {move[2:4]} LEGAL")
        else:
            self._send("LED_CLEAR")
            self._send(f"LED {move[:2]} 0 0 20")

    def update(self, mask):
        if self.move is None or self.mode == "both":
            return
        now = self._clock()
        lifted = False
        if mask is not None:
            occupied = bool(mask & self._source_bit)
            lifted = self._source_seen and not occupied
            self._source_seen |= occupied
        if self._destination_at is None:
            if not lifted and now - self._started_at < HINT_DELAY_S:
                return
            self._destination_at = now
        # Derive phase from elapsed time; delayed polls never replay missed flashes.
        target_on = int((now - self._destination_at) / HINT_BLINK_HALF_PERIOD_S) % 2 == 0
        if target_on != self._target_on:
            self._send(f"LED {self.move[2:4]} 0 {20 if target_on else 0} 0")
            self._target_on = target_on

    def clear(self):
        if self.move is not None:
            self.move = None
            self._send("LED_CLEAR")
````

## S49 — pi5/app/software_limits.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–20**. SHA-256: `23e8c71666ce477c56c35974f0ef86d279701f6c96f2f262dbe46b2a221a1bd2`.

Definitions (original line numbers): `game_move_time` L13–L20.

````python
"""Software targets from the Team 24 specification, not hardware measurements."""
import argparse

DEFAULT_MOVE_TIME_MS = 3000
MIN_GAME_MOVE_TIME_MS = 2000
MAX_ENGINE_TURN_MS = 5000
DEFAULT_ENGINE_THREADS = 1
DEFAULT_ENGINE_HASH_MB = 16
FEEDBACK_ACK_TIMEOUT_S = 0.08
BOARD_EVENT_POLL_S = 0.005


def game_move_time(value):
    try:
        value = int(value)
    except (ValueError, TypeError) as exc:
        raise argparse.ArgumentTypeError("Move time must be 2000..5000 ms") from exc
    if not MIN_GAME_MOVE_TIME_MS <= value <= MAX_ENGINE_TURN_MS:
        raise argparse.ArgumentTypeError("Move time must be 2000..5000 ms")
    return value
````

## S50 — pi5/app/led_diagnostics.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–271**. SHA-256: `69c0f0cd548e372988f7b8b2960017e831fa975234b74ce445c805c8db02f8ea`.

Definitions (original line numbers): `square_index` L16–L19; `square_name` L22–L23; `LedDiagnostics` L26–L271; `LedDiagnostics.__init__` L27–L46; `LedDiagnostics._cancel` L48–L53; `LedDiagnostics._clear` L55–L62; `LedDiagnostics.enter` L64–L74; `LedDiagnostics.start` L76–L82; `LedDiagnostics.pause` L84–L89; `LedDiagnostics.resume` L91–L95; `LedDiagnostics.manual` L97–L106; `LedDiagnostics.load` L108–L116; `LedDiagnostics.stop` L118–L121; `LedDiagnostics.lost` L123–L130; `LedDiagnostics._submit` L132–L139; `LedDiagnostics._pattern_tasks` L141–L145; `LedDiagnostics.update` L147–L238; `LedDiagnostics.state` L240–L249; `LedDiagnostics.close` L251–L271.

````python
"""Diagnostic-only LED ownership and cooperative sequencing on the existing LED executor.

No serial connection, clock/game/store mutation, motor command or dedicated thread
is created here. The service loop alone changes state; a single worker may have
one bounded request in flight. Exit retains ownership until a final clear ACK.
"""
from collections import deque
import time

CHANNEL_LIMIT = 32  # Existing SCB_LED_CHANNEL_LIMIT; checked against firmware by tests.
COLORS = {"red": (32, 0, 0), "green": (0, 32, 0), "blue": (0, 0, 32),
          "white": (32, 32, 32), "off": (0, 0, 0)}
CODES = {rgb: name[0].upper() if name != "off" else "." for name, rgb in COLORS.items()}


def square_index(square):
    if not isinstance(square, str) or len(square) != 2 or square[0] not in "abcdefgh" or square[1] not in "12345678":
        raise ValueError("Choose a square a1-h8")
    return (int(square[1]) - 1) * 8 + ord(square[0]) - 97


def square_name(index):
    return chr(97 + index % 8) + str(index // 8 + 1)


class LedDiagnostics:
    def __init__(self, executor, now=time.monotonic):
        self.executor, self.now = executor, now
        self.owned = self.closing = self.running = self.paused = False
        self.mode, self.phase = "", "closed"
        self.message = "LED diagnostics inactive. Commanded states are not optical verification."
        self.pixels = ["?"] * 64
        self.known = self.clear_acknowledged = False
        self.future = None
        self.generation = 0
        self.queue = deque()
        self.link = self.blocked_link = None
        self.needs_clear = False
        self.clear_stage = "status"
        self.after_clear = "idle"
        self.auto_square = self.auto_color = 0
        self.due = 0
        self.pattern = self.color = "off"
        self.selected = "a1"
        self.started = self.ended = None
        self.transition_index = 0

    def _cancel(self):
        self.generation += 1
        self.queue.clear()
        if self.future is not None:
            self.future.cancel()  # Running requests finish before the final clear.
        self.running = self.paused = False

    def _clear(self, after="idle", closing=False):
        self._cancel()
        self.needs_clear, self.clear_stage, self.after_clear = True, "status", after
        self.blocked_link = None  # Explicit Stop/Back may retry a bounded clear; errors do not loop.
        self.closing = closing
        self.clear_acknowledged = False
        self.phase = "stopping" if closing else "clearing"
        self.ended = self.now()

    def enter(self, mode, link):
        if mode not in {"auto", "manual", "current"}:
            raise ValueError("Unknown LED diagnostic page")
        if self.owned:
            raise ValueError("Finish clearing the previous LED diagnostic first")
        if link is None:
            raise ValueError("Connect the board in Sensor Test first")
        self.owned, self.mode, self.link = True, mode, link
        self.blocked_link = None
        self._clear()
        self.message = "Checking idle outputs and clearing LEDs..."

    def start(self):
        if self.mode != "auto" or not self.owned or self.closing:
            raise ValueError("Open Automatic RGB Test first")
        self.auto_square = self.auto_color = 0
        self.pattern = "automatic RGB"
        self._clear("auto")
        self.message = "Starting all 64 squares: red, green, blue, off."

    def pause(self):
        if self.mode != "auto" or not self.running:
            raise ValueError("No automatic sequence is running")
        self.paused = True
        self.phase = "paused"
        self.message = "Paused; the last dispatched color may finish. No next color is queued."

    def resume(self):
        if not self.paused:
            raise ValueError("Automatic sequence is not paused")
        self.paused = False
        self.phase, self.due = "running", self.now() + .2

    def manual(self, square, color):
        if self.mode != "manual" or not self.owned or self.closing:
            raise ValueError("Open Manual LED Test first")
        index = square_index(square)
        if color not in COLORS:
            raise ValueError("Choose red, green, blue, white or off")
        self.selected, self.color = square, color
        # Coalesce unsent taps per square; keep at most 64 manual commands.
        self.queue = deque(t for t in self.queue if t[1] != index)
        self.queue.append(("manual", index, color))

    def load(self, pattern):
        if self.mode != "current" or not self.owned or self.closing:
            raise ValueError("Open Current Limit Test first")
        if pattern not in {"maximum", "red", "green", "blue", "white", "transition"}:
            raise ValueError("Unknown load pattern")
        self.pattern = pattern
        self.transition_index = 0
        self._clear("pattern")
        self.message = "Applying existing 32/255 limit; external current measurement required."

    def stop(self, exit_mode=False):
        if self.owned:
            self._clear(closing=exit_mode)
            self.message = "Finishing in-flight request, then clearing LEDs..."

    def lost(self):
        if not self.owned:
            return
        self._clear(closing=True)
        self.pixels, self.known = ["?"] * 64, False
        self.phase = "disconnected"
        self.blocked_link = self.link
        self.message = "Disconnected. Sequence stopped; LEDs unknown. Reconnect to acknowledge a clear."

    def _submit(self, command, tag, index=None, color=None):
        generation, link = self.generation, self.link
        def operation():
            if generation != self.generation:
                return None
            return link.request(command, timeout=.4)
        self.future = self.executor.submit(operation)
        self.pending = (generation, tag, index, color)

    def _pattern_tasks(self):
        color = ("red", "green", "blue", "white")[self.transition_index] if self.pattern == "transition" else \
                "white" if self.pattern == "maximum" else self.pattern
        self.queue = deque(("load", i, color) for i in range(64))
        self.color, self.phase = color, "applying"

    def update(self, link, normal_busy=False):
        if not self.owned:
            return
        if link is not self.link:
            if self.link is not None:
                self.lost()
            self.link = link
            if link is not None:
                self.blocked_link = None
                self.phase = "clearing"
        if link is None:
            if self.phase != "disconnected":
                self.lost()
            return
        if self.future is not None:
            if not self.future.done():
                return
            future, pending = self.future, self.pending
            self.future = None
            generation, tag, index, color = pending
            if generation != self.generation:
                return  # Stale completion never updates commanded state or restarts a sequence.
            try:
                frame = future.result()
                if frame is None:
                    return
                if tag == "status":
                    from ui_hardware import values
                    status = values(frame)
                    if any(status.get(k) != "0" for k in ("armed", "moving", "magnet")):
                        raise ValueError("Actuators must be safely idle for LED diagnostics")
                    if not self.closing and status.get("fault") != "NONE":
                        raise ValueError("Resolve the board fault in Sensor Test before LED diagnostics")
                    self.clear_stage = "clear"
                else:
                    if frame.kind != "ACK":
                        raise ValueError("LED command not acknowledged")
                    if tag == "clear":
                        self.pixels, self.known, self.clear_acknowledged = ["."] * 64, True, True
                        self.needs_clear = False
                        if self.closing:
                            self.owned, self.closing, self.phase = False, False, "closed"
                            self.message = "Clear acknowledged; normal LED ownership restored. Verify actual darkness."
                            return
                        self.phase, self.color = "idle", "off"
                        if self.after_clear == "idle":
                            self.pattern = "off"
                        if self.after_clear in {"auto", "pattern"}:
                            self.started, self.ended = self.now(), None
                        if self.after_clear == "auto":
                            self.running, self.phase, self.due = True, "running", self.now()
                        elif self.after_clear == "pattern":
                            self._pattern_tasks()
                    else:
                        self.pixels[index], self.clear_acknowledged = CODES[COLORS[color]], False
                        self.selected, self.color = square_name(index), color
                        if tag == "auto_color":
                            self.auto_color += 1
                            self.due = self.now() + .2
                        elif tag == "auto_off":
                            self.auto_square += 1
                            self.auto_color = 0
                            if self.auto_square == 64:
                                self.running, self.phase, self.ended = False, "completed", self.now()
                                self.message = "Sequence complete: commanded 64 RGB tests. Visual verification required; no automatic PASS."
                        elif tag == "load" and not self.queue:
                            self.phase, self.due = "holding", self.now() + 1.0
            except Exception as exc:
                self._cancel()
                self.needs_clear = True
                self.known, self.clear_acknowledged = False, False
                self.pixels, self.blocked_link, self.phase = ["?"] * 64, link, "error"
                self.message = f"LED communication/safety error: {exc}. Stop/Back or reconnect; clear is unverified."
                return
        if normal_busy or self.blocked_link is link:
            return
        if self.needs_clear:
            self._submit("STATUS" if self.clear_stage == "status" else "LED_CLEAR", self.clear_stage)
            return
        if self.queue:
            tag, index, color = self.queue.popleft()
            rgb = COLORS[color]
            self._submit(f"LED {square_name(index)} {rgb[0]} {rgb[1]} {rgb[2]}", tag, index, color)
        elif self.running and not self.paused and self.now() >= self.due:
            index = self.auto_square
            color = ("red", "green", "blue")[self.auto_color] if self.auto_color < 3 else "off"
            rgb = COLORS[color]
            self._submit(f"LED {square_name(index)} {rgb[0]} {rgb[1]} {rgb[2]}",
                         "auto_color" if self.auto_color < 3 else "auto_off", index, color)
        elif self.pattern == "transition" and self.phase == "holding" and self.now() >= self.due:
            self.transition_index = (self.transition_index + 1) % 4
            self._pattern_tasks()

    def state(self):
        elapsed = 0 if self.started is None else max(0, (self.ended if self.ended is not None else self.now()) - self.started)
        return {"owned": self.owned, "mode": self.mode, "phase": self.phase, "running": self.running,
                "paused": self.paused, "closing": self.closing, "pixels": "".join(self.pixels),
                "square": self.selected, "color": self.color, "pattern": self.pattern,
                "progress": self.auto_square, "active_leds": sum(p not in {".", "?"} for p in self.pixels),
                "known": self.known, "clear_acknowledged": self.clear_acknowledged,
                "channel_limit": CHANNEL_LIMIT, "rgb": list(COLORS.get(self.color, COLORS["off"])),
                "elapsed_ms": round(elapsed * 1000), "current_limit_a": 2.0,
                "measured_current_a": None, "optical_verified": False, "message": self.message}

    def close(self, link):
        if not self.owned:
            return
        self._cancel()
        if self.future is not None:
            try:
                self.future.result()  # Original request has bounded serial timeouts; drain before final clear.
            except Exception:
                pass
            self.future = None
        if link is not None:
            try:
                frame = link.request("LED_CLEAR", timeout=.6)
                self.clear_acknowledged = frame.kind == "ACK"
            except Exception:
                self.clear_acknowledged = False
        else:
            self.clear_acknowledged = False
        self.owned = False
        self.message = "Shutdown clear acknowledged; verify actual darkness." if self.clear_acknowledged else \
                       "Shutdown clear unacknowledged: physically verify LED power/output safety."
````

## S51 — pi5/app/position_presets.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–17**. SHA-256: `9e6019fcb617392c445a401efa8ba1eebe90d4d8da307ce4cb84d45d37f30d9f`.

Definitions (original line numbers): `validate_position` L14–L17.

````python
"""Normal-product position catalog; add entries here, never special-case gameplay."""
from board_game import Game

STANDARD_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
PRESETS = (
    {'id': 'standard', 'name': 'Standard Starting Position',
     'description': 'The standard chess starting position.', 'fen': STANDARD_FEN},
    {'id': 'basic-knight', 'name': 'Basic Knight Practice',
     'description': 'Practice knight movement and basic chess rules with widely spaced pieces.',
     'fen': 'K6k/8/8/8/8/8/P7/6N1 w - - 0 1'},
)


def validate_position(fen):
    """Same validated native initialization used by GameSession.prepare(fen=...)."""
    with Game(fen=fen) as game:
        return {'fen': game.fen(), 'status': game.status()}
````

## S52 — pi5/app/user_position_presets.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–181**. SHA-256: `9d468ca2082990e0b1efd86ac145979ae694a9b218e038cdc0f77768056a4608`.

Definitions (original line numbers): `preset_details` L23–L25; `PresetStorageError` L28–L29; `UserPositionPresets` L32–L181; `UserPositionPresets.__init__` L33–L37; `UserPositionPresets.name` L40–L46; `UserPositionPresets._read` L48–L77; `UserPositionPresets.reload` L79–L86; `UserPositionPresets.page` L88–L95; `UserPositionPresets._locked` L98–L107; `UserPositionPresets._write` L109–L138; `UserPositionPresets._unique` L140–L143; `UserPositionPresets._user` L145–L151; `UserPositionPresets.save` L153–L164; `UserPositionPresets.rename` L166–L173; `UserPositionPresets.delete` L175–L181.

````python
"""Persistent user positions, independent of game records and tracked source.

One small JSON document, validated with the production FEN API, atomically
replaced under a file lock. Corrupt input is preserved and mutations are blocked.
"""
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import tempfile
import uuid

from position_presets import PRESETS, validate_position
from board_game import fen_board

MAX_PRESETS = 256
MAX_FILE_BYTES = 256 * 1024
NAME_LIMIT = 24


def preset_details(preset, builtin=False):
    return dict(preset, builtin=builtin, piece_count=len(fen_board(preset['fen'])),
                starting_player=preset['fen'].split()[1])


class PresetStorageError(ValueError):
    pass


class UserPositionPresets:
    def __init__(self, path):
        self.path = Path(path)
        self.error = ''
        self.items = []
        self.reload()

    @staticmethod
    def name(value):
        if not isinstance(value, str):
            raise ValueError('Enter a preset name')
        value = value.strip()
        if not 1 <= len(value) <= NAME_LIMIT or any(ord(c) < 32 or ord(c) > 126 for c in value):
            raise ValueError('Use 1-24 printable English letters, numbers or punctuation')
        return value

    def _read(self):
        try:
            with self.path.open('rb') as source:
                raw = source.read(MAX_FILE_BYTES + 1)
        except FileNotFoundError:
            return []
        if len(raw) > MAX_FILE_BYTES:
            raise ValueError('Preset file exceeds the supported size')
        data = json.loads(raw)
        if (not isinstance(data, dict) or set(data) != {'version', 'presets'} or
                type(data['version']) is not int or data['version'] != 1 or
                not isinstance(data['presets'], list) or len(data['presets']) > MAX_PRESETS):
            raise ValueError('Unsupported preset file format')
        names = {p['name'].casefold() for p in PRESETS}
        ids = set()
        result = []
        for p in data['presets']:
            if not isinstance(p, dict) or set(p) != {'id', 'name', 'fen'}:
                raise ValueError('Invalid saved preset entry')
            if not isinstance(p['id'], str) or not re.fullmatch(r'user-[0-9a-f]{32}', p['id']) or p['id'] in ids:
                raise ValueError('Invalid or duplicate saved preset ID')
            name = self.name(p['name'])
            if name.casefold() in names:
                raise ValueError('Duplicate saved preset name')
            if not isinstance(p['fen'], str):
                raise ValueError('Saved preset requires a complete FEN string')
            fen = validate_position(p['fen'])['fen']
            ids.add(p['id']); names.add(name.casefold())
            result.append(dict(id=p['id'], name=name, fen=fen))
        return result

    def reload(self):
        try:
            self.items = self._read()
            self.error = ''
        except (OSError, ValueError, RuntimeError, UnicodeError) as exc:
            self.items = []
            self.error = f'Cannot read My Presets: {exc}. The original file is unchanged; restore a valid backup before saving.'
        return not self.error

    def page(self, section='builtin', offset=0):
        if section not in {'builtin', 'user'} or type(offset) is not int or offset < 0:
            raise ValueError('Invalid preset library page')
        self.reload()
        rows = PRESETS if section == 'builtin' else self.items
        offset = min(offset, (len(rows)-1)//4*4) if rows else 0
        return dict(section=section, offset=offset, total=len(rows), storage_error=self.error,
                    presets=[preset_details(p, section == 'builtin') for p in rows[offset:offset+4]])

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.with_suffix(self.path.suffix + '.lock').open('a') as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                if not self.reload():
                    raise PresetStorageError(self.error)
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def _write(self, items):
        temporary = None
        replaced = False
        try:
            fd, temporary = tempfile.mkstemp(prefix='.position-presets-', suffix='.tmp', dir=self.path.parent)
            with os.fdopen(fd, 'w', encoding='utf-8') as target:
                json.dump({'version': 1, 'presets': items}, target, ensure_ascii=True, indent=2)
                target.write('\n')
                target.flush()
                os.fsync(target.fileno())
            os.replace(temporary, self.path)
            temporary = None
            replaced = True
            # Persist the directory entry as well as the file on normal local filesystems.
            directory = os.open(self.path.parent, os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
            self.items, self.error = items, ''
        except OSError as exc:
            self.reload()
            detail = 'File was replaced, but durability could not be confirmed' if replaced else 'Previous presets were not replaced'
            raise PresetStorageError(f'Preset write failed: {exc}. {detail}.') from exc
        finally:
            if temporary is not None:
                try:
                    os.unlink(temporary)
                except OSError:
                    pass

    def _unique(self, name, excluding=None):
        if any(p['name'].casefold() == name.casefold() for p in PRESETS) or any(
                p['name'].casefold() == name.casefold() and p['id'] != excluding for p in self.items):
            raise ValueError('A preset with this name already exists. Choose another name; presets are never overwritten.')

    def _user(self, ident):
        if any(p['id'] == ident for p in PRESETS):
            raise ValueError('Built-in presets cannot be renamed, deleted or overwritten')
        for p in self.items:
            if p['id'] == ident:
                return p
        raise ValueError('Saved preset no longer exists; reopen My Presets')

    def save(self, name, fen):
        name = self.name(name)
        if not isinstance(fen, str):
            raise ValueError('Enter a complete six-field FEN position')
        fen = validate_position(fen)['fen']  # No occupancy, GameSession mutation or game record write.
        with self._locked():
            self._unique(name)
            if len(self.items) >= MAX_PRESETS:
                raise ValueError('My Presets is full (256 positions); delete an unused preset first')
            p = dict(id='user-' + uuid.uuid4().hex, name=name, fen=fen)
            self._write(self.items + [p])
        return p

    def rename(self, ident, name):
        name = self.name(name)
        with self._locked():
            old = self._user(ident)
            self._unique(name, ident)
            new = dict(old, name=name)
            self._write([new if p['id'] == ident else p for p in self.items])
        return new

    def delete(self, ident, confirmed=False):
        if confirmed is not True:
            raise ValueError('Confirm deletion of this preset first')
        with self._locked():
            old = self._user(ident)
            self._write([p for p in self.items if p['id'] != ident])
        return old
````

## S53 — pi5/app/ui_launcher.py

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–89**. SHA-256: `a261b4b18f9bbf5a2a70e971d6277a8b413518a8816d05315d9d2a5b56a59b2d`.

Definitions (original line numbers): `main` L14–L81.

````python
"""Run one native UI with its local service; retain SQLite history on exit."""
import argparse
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

from game_store import database_path
from ui_service import socket_path


def main():
    # 启动入口：保证 C 界面和 Python 后台使用同一数据库及 socket。
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    arguments = args.arguments
    if arguments[:1] == ["--"]:
        arguments = arguments[1:]
    if any(arg in {"--smoke-test", "--input-test", "--snapshots", "--service-test", "--custom-service-test"} for arg in arguments):
        return subprocess.call([args.binary, *arguments])
    database = None
    if "--database" in arguments:
        index = arguments.index("--database")
        if index + 1 >= len(arguments):
            raise ValueError("--database requires a path")
        database = arguments[index+1]
    path = database_path(database)
    sock = socket_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    sock.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    log_path = path.parent / "ui_service.log"
    env = dict(os.environ, SCB_PLAYER_DB=str(path), SCB_UI_SOCKET=str(sock))
    service = None
    ui = None
    try:
        with log_path.open("a") as log:
            # 先启动后台并等待可连接，再打开图形界面。
            service = subprocess.Popen([sys.executable, "-B", str(Path(__file__).with_name("ui_service.py")),
                                        "--socket", str(sock), "--database", str(path)],
                                       env=env, stdout=log, stderr=log)
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                if service.poll() is not None:
                    raise RuntimeError(f"Game service could not start. Close any other SCB UI. See {log_path}")
                if sock.exists():
                    # Connect only to the newly started service; its process lock prevents duplicates.
                    try:
                        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as probe:
                            probe.settimeout(0.1)
                            probe.connect(str(sock))
                            if probe.recv(64):
                                break
                    except OSError:
                        pass
                time.sleep(0.05)
            else:
                raise RuntimeError(f"Timed out starting the game service. See {log_path}")
            ui = subprocess.Popen([args.binary, *arguments], env=env)
            return ui.wait()
    except KeyboardInterrupt:
        return 130
    finally:
        # 界面退出后收尾后台，让未结束对局和串口得到正常处理。
        if ui and ui.poll() is None:
            ui.terminate()
            try:
                ui.wait(timeout=3)
            except subprocess.TimeoutExpired:
                ui.kill()
                ui.wait()
        if service and service.poll() is None:
            service.terminate()
            try:
                service.wait(timeout=10)
            except subprocess.TimeoutExpired:
                service.kill()
                service.wait()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
````

## S54 — pi5/ui/src/scb_ui.c

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–1972**. SHA-256: `d636b895c80246c46d25b63d5b9496eaa56e23acba8d72f3efdf12043493a101`.

Definitions (original line numbers): `font` L114; `root` L123; `box` L124; `text` L136; `clipped_text` L148; `button` L155; `disable` L181; `reload_players` L185; `shell` L196; `feature` L235; `home` L246; `setup` L262; `profiles` L336; `player_editor` L376; `history` L404; `dropdown_event` L444; `draw_position` L448; `board_setup` L486; `active_game` L527; `diagnostic_square` L608; `diagnostics` L614; `coaching_page` L666; `instructions` L681; `review` L708; `move_editor` L737; `delete_dialog` L762; `save_player` L772; `editor_event` L792; `operation_error` L796; `service_online` L809; `state_flag` L812; `label_value` L813; `button_value` L816; `command` L819; `request_history` L834; `end_dialog` L835; `refresh_live` L846; `click` L1085; `scb_ui_show` L1294; `scb_ui_init` L1339; `scb_ui_shutdown` L1359; `scb_ui_quit_requested` L1366; `scb_ui_preview_setup` L1367; `scb_ui_preview_feedback` L1373; `scb_ui_text_input` L1385; `scb_ui_backspace` L1388; `scb_ui_submit` L1391; `scb_ui_tick` L1397; `scb_ui_screen_name` L1439; `scb_ui_write_hotspots` L1440; `press` L1456; `label_bounds` L1466; `scb_ui_smoke_test` L1484; `wait_json` L1702; `scb_ui_service_test` L1715; `press_action` L1852; `feedback_test_stage` L1859; `wait_preset_ui` L1867; `scb_ui_custom_service_test` L1883.

````c
/* Native Pi UI: real players, local service events, physical games and saved review. */
#include "scb_ui.h"
#include "player_store.h"
#include "ui_bridge.h"
#include <inttypes.h>
#include <stdarg.h>
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BG 0xF8F7F3
#define PAPER 0xFFFFFF
#define INK 0x20231F
#define MUTED 0x666A60
#define GOLD 0xCEB888
#define SOFT 0xEEE8DB
#define RED 0xA94337

typedef enum {
    A_NONE, A_NAV, A_SELECT, A_NEW, A_EDIT, A_SAVE, A_CANCEL, A_DELETE,
    A_CONFIRM_DELETE, A_PAGE, A_RETRY, A_MODE, A_SIDE, A_CLOCK, A_PICK,
    A_USE_PLAYER, A_PREPARE, A_CHECK, A_VERIFIED, A_START, A_PAUSE, A_END,
    A_CONFIRM_END, A_HINT, A_CONFIRM_MOVE, A_PROMOTE, A_CONNECT,
    A_HISTORY_PAGE, A_REVIEW, A_REVIEW_STEP, A_GUIDANCE, A_SCAN, A_SQUARE, A_CONFIRM_COMPUTER, A_COACH, A_COACH_RETRY,
    A_RESET_FAULT, A_EXECUTE_COMPUTER, A_AUTOMATED_MOVEMENT, A_ROTATE_DIAGNOSTICS, A_QUIT,
    A_LED_OPEN, A_LED_START, A_LED_PAUSE, A_LED_RESUME, A_LED_STOP, A_LED_RESTART,
    A_LED_COLOR, A_LED_SQUARE, A_LED_CLEAR, A_LED_PATTERN,
    A_POSITION_KIND, A_CUSTOM_PIECE, A_CUSTOM_SQUARE, A_CUSTOM_CLEAR, A_CUSTOM_STANDARD,
    A_CUSTOM_TURN, A_CUSTOM_VALIDATE, A_PRESET_LOAD, A_FEN_APPLY, A_ADVANCED_APPLY, A_CUSTOM_CASTLE, A_CUSTOM_PAGE,
    A_PRESET_SAVE, A_PRESET_SECTION, A_PRESET_RENAME, A_PRESET_DELETE, A_PRESET_SUBMIT, A_PRESET_CANCEL
} Action;
typedef struct {
    lv_obj_t *obj;
    const char *id, *target;
    Action action;
    int64_t value;
} Hit;
static Hit hits[128];
static unsigned hit_count;
static UiScreen current;
static PlayerStore store;
static ScbPlayer rows[SCB_PLAYER_PAGE_SIZE], selected;
static int row_count, player_count, page_offset;
static bool data_ok;
static bool quit_requested;
static int64_t editing_id, deleting_id;
static lv_obj_t *name_input, *form_error;
static char database_path[4096];
static const char *screen_names[] = {"home", "setup", "profiles", "history", "player-editor", "board-setup", "game", "review", "move-editor", "diagnostics", "instructions", "coaching", "board-test", "led-test", "led-auto", "led-manual", "led-current", "custom-editor", "position-presets", "fen-import", "position-advanced", "required-pieces"};
static const char *mode_codes[] = {"pvp", "pvc", "coach"};
static const char *mode_titles[] = {"Two players", "Vs computer", "With coaching"};
static UiBridge bridge;
static struct {
    /* 界面中的临时选择；真正的对局状态由 Python 后台确认。 */
    int mode, human, minutes, pick_side, port_index, history_offset, review_return;
    ScbPlayer white, black;
    bool verified, show_hint, ending, review_pending, reconnecting, guidance[2], human_guidance, automated_movement;
    int selected_square, coach[2], diagnostic_rotation;
    int64_t review_id, review_ply, review_total;
    char instruction_move[8];
} config;
static lv_obj_t *title_label, *status_label, *clock_labels[2], *last_move_label;
static lv_obj_t *pause_button, *hint_button, *end_button, *move_button;
static lv_obj_t *check_button, *start_button, *verified_button, *connection_button;
static lv_obj_t *port_dropdown;
static lv_obj_t *review_count, *review_move, *review_previous, *review_next, *continue_button;
static lv_obj_t *piece_images[64], *sensor_tiles[64], *custom_tiles[64], *setup_tiles[64];
static uint64_t setup_expected;
static lv_obj_t *coaching_buttons[2], *coaching_text, *coaching_retry;
static lv_obj_t *guidance_buttons[3], *scan_button, *sensor_detail, *sensor_timing, *computer_confirm;
static lv_obj_t *fault_reset_button, *automatic_button, *automation_setting, *automation_notice;
static char local_notice[256], port_options[1600];
static unsigned last_changes;
static uint32_t last_live_refresh;
static bool end_dialog_open;
static int led_color_choice, led_pending_screen = -1;
static lv_obj_t *led_tiles[64], *led_summary, *led_message, *led_controls[8], *led_entry[3];
static struct {
    bool custom, valid, continue_after_validate, starting, displayed_known;
    uint64_t displayed_mask;
    unsigned revision;
    int piece, preset_offset, required_offset;
    int preset_section, preset_dialog;
    unsigned preset_request_id;
    bool save_after_validate, preset_loading, preset_pending;
    char preset_target[48];
    lv_obj_t *preset_error, *preset_submit, *preset_cancel;
    char fen[201], import_fen[201], cells[64], side, rights[8], ep[4], half[16], full[16], message[256];
    lv_obj_t *half_input, *full_input, *ep_input, *keyboard;
    int castle_bits;
} position;
static void position_reset(void);
static void position_action(Hit hit);
static void position_reply(void);
static void custom_editor(void);
static void preset_positions(void);
static void preset_request_list(void);
static void preset_dialog(bool rename, int index);
static void preset_delete_dialog(int index);
static void preset_reply(void);
static void preset_action(Hit hit);
static void fen_import(void);
static void position_advanced(void);
static void required_pieces(void);
static bool service_online(void);
static bool state_flag(const char *path);
static void refresh_live(void);
static void request_history(void);
static void draw_position(int x, int y, int size, const char *fen);
static int diagnostic_square(int row, int column, int quarter_turns);
static bool command(const char *format, ...);

static const lv_font_t *font(int size) {
    switch(size) {
        case 20: return &lv_font_montserrat_20;
        case 28: return &lv_font_montserrat_28;
        case 32: return &lv_font_montserrat_32;
        case 40: return &lv_font_montserrat_40;
        default: return &lv_font_montserrat_24;
    }
}
static lv_obj_t *root(void) { return lv_screen_active(); }
static lv_obj_t *box(lv_obj_t *parent, int x, int y, int w, int h, uint32_t fill, int radius) {
    /* 卡片的公共样式；坐标相对于 parent，而不是始终相对于屏幕。 */
    lv_obj_t *o = lv_obj_create(parent);
    lv_obj_remove_style_all(o);
    lv_obj_set_pos(o, x, y);
    lv_obj_set_size(o, w, h);
    lv_obj_set_style_bg_color(o, lv_color_hex(fill), 0);
    lv_obj_set_style_bg_opa(o, LV_OPA_COVER, 0);
    lv_obj_set_style_radius(o, radius, 0);
    lv_obj_remove_flag(o, LV_OBJ_FLAG_SCROLLABLE);
    return o;
}
static lv_obj_t *text(lv_obj_t *parent, const char *value, int x, int y, int w, int size, uint32_t color) {
    /* 创建文字控件，统一字体、颜色和自动换行。 */
    lv_obj_t *o = lv_label_create(parent);
    lv_obj_set_pos(o, x, y);
    lv_obj_set_width(o, w);
    lv_obj_set_style_text_font(o, font(size), 0);
    lv_obj_set_style_text_color(o, lv_color_hex(color), 0);
    lv_obj_set_style_text_line_space(o, 5, 0);
    lv_label_set_long_mode(o, LV_LABEL_LONG_WRAP);
    lv_label_set_text(o, value);
    return o;
}
static void clipped_text(lv_obj_t *parent, const char *value, int x, int y, int w, int size, uint32_t color) {
    lv_obj_t *label = text(parent, value, x, y, w, size, color);
    lv_label_set_long_mode(label, LV_LABEL_LONG_DOT);
    lv_obj_set_height(label, 40);
}
static void click(lv_event_t *event);
static void editor_event(lv_event_t *event);
static lv_obj_t *button(lv_obj_t *parent, const char *title, int x, int y, int w, int h,
                        bool primary, const char *id, Action action, int64_t value, const char *target) {
    /* 创建按钮并绑定动作；真正点击后统一进入 click()。 */
    lv_obj_t *b = lv_button_create(parent);
    lv_obj_remove_style_all(b);
    lv_obj_set_pos(b, x, y);
    lv_obj_set_size(b, w, h);
    lv_obj_set_style_radius(b, 20, 0);
    lv_obj_set_style_bg_color(b, lv_color_hex(primary ? INK : SOFT), 0);
    lv_obj_set_style_bg_opa(b, LV_OPA_COVER, 0);
    lv_obj_set_style_bg_color(b, lv_color_hex(primary ? 0x3A4035 : 0xDDD3BF), LV_STATE_PRESSED);
    lv_obj_set_style_bg_color(b, lv_color_hex(0xE6E5DF), LV_STATE_DISABLED);
    lv_obj_set_style_text_color(b, lv_color_hex(primary ? PAPER : INK), 0);
    lv_obj_set_style_text_color(b, lv_color_hex(0x92978C), LV_STATE_DISABLED);
    lv_obj_set_style_text_font(b, font(28), 0);
    lv_obj_t *label = lv_label_create(b);
    lv_label_set_text(label, title);
    lv_obj_set_width(label, w - 28);
    lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_CENTER, 0);
    lv_obj_center(label);
    if(hit_count >= sizeof(hits) / sizeof(hits[0])) abort();
    Hit *hit = &hits[hit_count++];
    *hit = (Hit){b, id, target, action, value};
    lv_obj_add_event_cb(b, click, LV_EVENT_CLICKED, hit);
    return b;
}
static void disable(lv_obj_t *o, bool condition) {
    if(condition) lv_obj_add_state(o, LV_STATE_DISABLED);
    else lv_obj_remove_state(o, LV_STATE_DISABLED);
}
static bool reload_players(void) {
    memset(&selected, 0, sizeof(selected));
    row_count = player_count = 0;
    data_ok = player_store_page(&store, page_offset, rows, &row_count, &player_count);
    if(data_ok && page_offset && page_offset >= player_count) {
        page_offset = player_count ? ((player_count - 1) / SCB_PLAYER_PAGE_SIZE) * SCB_PLAYER_PAGE_SIZE : 0;
        data_ok = player_store_page(&store, page_offset, rows, &row_count, &player_count);
    }
    if(data_ok) data_ok = player_store_selected(&store, &selected);
    return data_ok;
}
static void shell(const char *title, const char *subtitle) {
    /* 清理上一页控件并建立公共页头；后台的游戏状态不在这里删除。 */
    lv_obj_clean(root());
    hit_count = 0;
    name_input = form_error = NULL;
    title_label = status_label = last_move_label = NULL;
    clock_labels[0] = clock_labels[1] = NULL;
    pause_button = hint_button = end_button = move_button = NULL;
    check_button = start_button = verified_button = connection_button = NULL;
    port_dropdown = NULL;
    coaching_buttons[0] = coaching_buttons[1] = coaching_text = coaching_retry = NULL;
    for(int i = 0; i < 3; ++i) guidance_buttons[i] = NULL;
    scan_button = sensor_detail = sensor_timing = computer_confirm = NULL;
    fault_reset_button = automatic_button = automation_setting = automation_notice = NULL;
    memset(sensor_tiles, 0, sizeof(sensor_tiles));
    memset(custom_tiles, 0, sizeof(custom_tiles));
    memset(setup_tiles, 0, sizeof(setup_tiles));
    review_count = review_move = review_previous = review_next = continue_button = NULL;
    memset(piece_images, 0, sizeof(piece_images));
    end_dialog_open = false;
    lv_obj_set_style_bg_color(root(), lv_color_hex(BG), 0);
    lv_obj_set_style_text_color(root(), lv_color_hex(INK), 0);
    lv_obj_remove_flag(root(), LV_OBJ_FLAG_SCROLLABLE);
    button(root(), "Quit Game", 32, 16, 240, 56, false, "quit-game", A_QUIT, 0, "desktop");
    if(current != UI_HOME) {
        /* 回放可能从不同页面进入，返回时使用记住的来源。 */
        UiScreen back = current == UI_PLAYER_EDITOR ? UI_PROFILES :
            current == UI_CUSTOM_EDITOR ? UI_SETUP :
            current == UI_POSITION_PRESETS || current == UI_FEN_IMPORT || current == UI_POSITION_ADVANCED ? UI_CUSTOM_EDITOR :
            current == UI_REQUIRED_PIECES ? UI_BOARD_SETUP :
            current == UI_REVIEW ? (UiScreen)config.review_return : (current == UI_MOVE_EDITOR || current == UI_INSTRUCTIONS || current == UI_COACHING) ? UI_GAME :
            current == UI_BOARD_SETUP ? (config.reconnecting ? UI_GAME : UI_SETUP) :
            current == UI_DIAGNOSTICS || current == UI_LED_TEST ? UI_BOARD_TEST :
            current == UI_LED_AUTO || current == UI_LED_MANUAL || current == UI_LED_CURRENT ? UI_LED_TEST : UI_HOME;
        button(root(), LV_SYMBOL_LEFT, 32, 88, 80, 80, false, "back", A_NAV, back, screen_names[back]);
    }
    title_label = text(root(), title, current == UI_HOME ? 32 : 136, 104, current == UI_HOME ? 656 : 552, 40, INK);
    text(root(), subtitle, 32, 190, 656, 24, MUTED);
}
static void feature(const char *title, const char *description, const char *symbol,
                    int x, int y, const char *id, UiScreen destination, bool primary) {
    bool has_page = destination < UI_SCREEN_COUNT;
    lv_obj_t *b = button(root(), "", x, y, 320, 244, primary, id,
                         has_page ? A_NAV : A_NONE, has_page ? destination : 0,
                         has_page ? screen_names[destination] : NULL);
    uint32_t color = primary ? PAPER : INK;
    text(b, symbol, 24, 26, 100, 40, primary ? GOLD : MUTED);
    text(b, title, 24, 104, 272, 32, color);
    if(description[0]) text(b, description, 24, 158, 272, 20, primary ? 0xDCDDD4 : MUTED);
}
static void home(void) {
    /* 主菜单四个入口，加上实际选中的玩家和当前游戏状态。 */
    reload_players();
    shell("Smart Chess Board", "Play, manage players and review your recorded games.");
    feature("New game", "Two players, computer\nor AI coaching", LV_SYMBOL_PLAY, 32, 280, "new-game", UI_SETUP, true);
    feature("Players", "Create, select and\nmanage saved players", LV_SYMBOL_DIRECTORY, 368, 280, "players", UI_PROFILES, false);
    feature("History", "Recorded results\nand move-by-move review", LV_SYMBOL_LIST, 32, 544, "history", UI_HISTORY, false);
    feature("Board test", "Sensor view and\nisolated LED diagnostics", LV_SYMBOL_SETTINGS, 368, 544, "diagnostics", UI_BOARD_TEST, false);
    lv_obj_t *card = box(root(), 32, 836, 656, 144, PAPER, 24);
    text(card, "SELECTED PLAYER", 24, 22, 608, 20, MUTED);
    clipped_text(card, !data_ok ? "Database unavailable" : selected.id ? selected.name : "No player selected", 24, 68, 608, 32, INK);
    status_label = text(root(), "", 32, 1012, 656, 24, MUTED);
    lv_obj_set_height(status_label, 84);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    continue_button = button(root(), "Open current game", 32, 1120, 656, 88, false, "continue-game", A_NAV, UI_GAME, "game");
}
static void setup(void) {
    /* 读取玩家并显示模式、执棋颜色和时间；此时还没有正式开局。 */
    reload_players();
    if(config.white.id) player_store_get(&store, config.white.id, &config.white);
    if(config.black.id) player_store_get(&store, config.black.id, &config.black);
    if(config.mode != 1 && !config.white.id && selected.id) config.white = selected;
    if(config.mode == 1) {
        ScbPlayer *human = config.human ? &config.black : &config.white;
        if(!human->id && selected.id) *human = selected;
    }
    shell("New game", "Choose how to play and where to begin.");
    text(root(), "STARTING POSITION", 32, 242, 656, 20, MUTED);
    button(root(), "Traditional", 32, 280, 320, 56, !position.custom, "position-traditional", A_POSITION_KIND, 0, NULL);
    button(root(), "Custom Mode", 368, 280, 320, 56, position.custom, "position-custom", A_POSITION_KIND, 1, "custom-editor");
    text(root(), "GAME MODE", 32, 342, 656, 20, MUTED);
    const char *names[] = {"Two\nplayers", "Vs\ncomputer", "With\ncoaching"};
    for(int i = 0; i < 3; ++i)
        button(root(), names[i], 32+i*224, 376, 208, 76, config.mode == i,
               i == 0 ? "mode-pvp" : i == 1 ? "mode-computer" : "mode-coach", A_MODE, i, NULL);
    text(root(), "PLAYERS / TAP TO CHOOSE", 32, 460, 656, 20, MUTED);
    ScbPlayer *players[] = {&config.white, &config.black};
    for(int i = 0; i < 2; ++i) {
        bool computer = config.mode == 1 && i != config.human;
        lv_obj_t *b = button(root(), "", 32+i*336, 504, 320, 144, false,
                             i ? "choose-black" : "choose-white", A_PICK, i, "profiles");
        text(b, i ? "BLACK" : "WHITE", 24, 20, 272, 20, MUTED);
        clipped_text(b, computer ? "Stockfish" : players[i]->id ? players[i]->name : "Choose player", 24, 68, 272, 24, INK);
        disable(b, computer);
    }
    if(config.mode == 1) {
        text(root(), "YOUR SIDE", 32, 690, 656, 20, MUTED);
        button(root(), "White", 32, 736, 320, 80, !config.human, "side-white", A_SIDE, 0, NULL);
        button(root(), "Black", 368, 736, 320, 80, config.human != 0, "side-black", A_SIDE, 1, NULL);
    } else if(config.mode == 2) {
        text(root(), "AI COACHING / EACH PLAYER CHOOSES", 32, 678, 656, 20, MUTED);
        for(int i = 0; i < 2; ++i) {
            text(root(), i ? "Black" : "White", 32, 728+i*68, 140, 24, INK);
            button(root(), "ON", 200, 716+i*68, 224, 56, config.coach[i] == 1,
                   i ? "coach-black-on" : "coach-white-on", A_COACH, i*2+1, NULL);
            button(root(), "OFF", 440, 716+i*68, 248, 56, config.coach[i] == 0,
                   i ? "coach-black-off" : "coach-white-off", A_COACH, i*2, NULL);
        }
    } else {
        text(root(), "Two people playing on the physical board.", 32, 710, 656, 24, MUTED);
        text(root(), "Only legal, matching moves advance the game.", 32, 760, 656, 20, MUTED);
    }
    text(root(), "TIME CONTROL", 32, 860, 656, 20, MUTED);
    const int minutes[] = {5, 10, 0};
    const char *times[] = {"5 min", "10 min", "No clock"};
    for(int i = 0; i < 3; ++i)
        button(root(), times[i], 32+i*224, 904, 208, 88, config.minutes == minutes[i],
               i == 0 ? "clock-five" : i == 1 ? "clock-ten" : "clock-none", A_CLOCK, minutes[i], NULL);
    if(config.mode == 0) {
        for(int i = 0; i < 2; ++i) {
            char label[40];
            snprintf(label, sizeof(label), "%s Guidance: %s", i ? "Black" : "White", config.guidance[i] ? "ON" : "OFF");
            lv_obj_t *control = button(root(), label, 32+i*336, 1010, 320, 64, false,
                                      i ? "setup-guidance-black" : "setup-guidance", A_GUIDANCE, i, NULL);
            lv_obj_set_style_text_font(control, font(20), 0);
        }
    } else if(config.mode == 1) {
        lv_obj_t *control = button(root(), config.human_guidance ? "Human Player\nGuidance: ON" : "Human Player\nGuidance: OFF",
                                  32, 1010, 320, 64, false, "setup-guidance-human", A_GUIDANCE, 2, NULL);
        lv_obj_set_style_text_font(control, font(20), 0);
        control = button(root(), config.automated_movement ? "Automated Movement:\nON" : "Automated Movement:\nOFF",
                         368, 1010, 320, 64, false, "setup-automated-movement", A_AUTOMATED_MOVEMENT, 0, NULL);
        lv_obj_set_style_text_font(control, font(20), 0);
    } else if(config.mode == 2)
        text(root(), "Online AI advice is optional for each player.", 32, 1020, 656, 20, MUTED);
    status_label = text(root(), "", 32, 1084, 656, 20, RED);
    lv_obj_set_height(status_label, 36);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    button(root(), "Set up the board  " LV_SYMBOL_RIGHT, 32, 1128, 656, 96, true, "prepare", A_PREPARE, 0, "board-setup");
}
static void profiles(void) {
    /* 每次从数据库读取玩家；没有记录时显示空状态，不填入示例。 */
    reload_players();
    shell("Players", "Create and manage your saved player profiles.");
    char count[64];
    snprintf(count, sizeof(count), "%d saved player%s", player_count, player_count == 1 ? "" : "s");
    text(root(), data_ok ? count : "Player database unavailable", 32, 260, 656, 24, data_ok ? MUTED : RED);
    if(!data_ok || !player_count) {
        lv_obj_t *empty = box(root(), 32, 314, 656, 332, PAPER, 24);
        text(empty, data_ok ? "No players yet" : "Could not load players", 24, 32, 608, 32, INK);
        text(empty, data_ok ? "Create your first player below.\nNames are saved on this Pi." : store.error,
             24, 112, 608, 24, data_ok ? MUTED : RED);
    } else {
        for(int i = 0; i < row_count; ++i) {
            bool active = selected.id == rows[i].id;
            lv_obj_t *b = button(root(), "", 32, 314 + i * 114, 656, 100, active,
                                 "select-player", A_SELECT, rows[i].id, NULL);
            clipped_text(b, rows[i].name, 24, 14, 608, 28, active ? PAPER : INK);
            text(b, active ? "Selected" : "Tap to select", 24, 60, 608, 20, active ? 0xDCDDD4 : MUTED);
        }
    }
    disable(button(root(), LV_SYMBOL_LEFT, 32, 784, 120, 64, false, "previous-players", A_PAGE, -1, NULL), !data_ok || !page_offset);
    disable(button(root(), LV_SYMBOL_RIGHT, 568, 784, 120, 64, false, "next-players", A_PAGE, 1, NULL), !data_ok || page_offset + row_count >= player_count);
    char page[64];
    snprintf(page, sizeof(page), "Page %d / %d", page_offset / SCB_PLAYER_PAGE_SIZE + 1,
             player_count ? (player_count - 1) / SCB_PLAYER_PAGE_SIZE + 1 : 1);
    lv_obj_t *page_label = text(root(), data_ok ? page : "Unavailable", 178, 800, 364, 24, MUTED);
    lv_obj_set_style_text_align(page_label, LV_TEXT_ALIGN_CENTER, 0);
    char choice[80];
    snprintf(choice, sizeof(choice), "Selected: %s", selected.id ? selected.name : "None");
    ScbPlayerStats stats = {0};
    bool stats_ok = data_ok && selected.id && player_store_stats(&store, selected.id, &stats);
    if(stats_ok) snprintf(choice, sizeof(choice), "Completed: %d   W: %d   L: %d   Draw: %d", stats.completed, stats.wins, stats.losses, stats.draws);
    clipped_text(root(), !data_ok ? "Selection unavailable" : stats_ok ? choice : "Select a player to view game counts", 32, 850, 656, 20, MUTED);
    button(root(), data_ok ? "Create player" : "Retry database", 32, 892, 656, 84, true,
           data_ok ? "create-player" : "retry-database", data_ok ? A_NEW : A_RETRY, 0, "player-editor");
    disable(button(root(), "Rename", 32, 996, 320, 80, false, "rename-player", A_EDIT, 0, "player-editor"), !data_ok || !selected.id);
    disable(button(root(), "Delete", 368, 996, 320, 80, false, "delete-player", A_DELETE, selected.id, NULL), !data_ok || !selected.id);
    disable(button(root(), "Use selected player", 32, 1112, 656, 88, true, "use-player", A_USE_PLAYER, 0, "setup"), !data_ok || !selected.id);
}
static void player_editor(void) {
    /* 新建和改名共用输入页，将屏幕键盘绑定到名字输入框。 */
    shell(editing_id ? "Rename player" : "Create player", "Save a player name to your local database.");
    text(root(), "PLAYER NAME", 32, 272, 656, 20, MUTED);
    name_input = lv_textarea_create(root());
    lv_obj_set_pos(name_input, 32, 316);
    lv_obj_set_size(name_input, 656, 104);
    lv_obj_set_style_text_font(name_input, font(28), 0);
    lv_textarea_set_one_line(name_input, true);
    lv_obj_set_height(name_input, 104);
    lv_textarea_set_max_length(name_input, SCB_PLAYER_NAME_MAX);
    lv_textarea_set_placeholder_text(name_input, "Enter a name");
    lv_textarea_set_text(name_input, editing_id ? selected.name : "");
    lv_obj_add_event_cb(name_input, editor_event, LV_EVENT_READY, NULL);
    form_error = text(root(), "", 32, 448, 656, 24, RED);
    lv_obj_set_height(form_error, 88);
    lv_label_set_long_mode(form_error, LV_LABEL_LONG_DOT);
    text(root(), "1-24 characters. Use English letters, numbers,\nspaces or punctuation. Names must be unique.", 32, 552, 656, 20, MUTED);
    lv_obj_t *keyboard = lv_keyboard_create(root());
    lv_obj_set_align(keyboard, LV_ALIGN_TOP_LEFT);
    lv_obj_set_pos(keyboard, 16, 684);
    lv_obj_set_size(keyboard, 688, 420);
    lv_obj_set_style_text_font(keyboard, font(24), 0);
    lv_keyboard_set_textarea(keyboard, name_input);
    lv_obj_add_event_cb(keyboard, editor_event, LV_EVENT_CANCEL, NULL);
    button(root(), "Save player", 32, 1140, 320, 88, true, "save-player", A_SAVE, 0, NULL);
    button(root(), "Cancel", 368, 1140, 320, 88, false, "cancel-editor", A_CANCEL, 0, "profiles");
}
static void history(void) {
    /* 显示后台查询出的真实对局；点击卡片后请求这局的回放。 */
    shell("Game history", "Real recorded games, including unfinished sessions.");
    int64_t total = ui_json_int(&bridge, bridge.history, "$.total", -1);
    int64_t offset = ui_json_int(&bridge, bridge.history, "$.offset", config.history_offset);
    if(total <= 0) {
        lv_obj_t *card = box(root(), 32, 320, 656, 320, PAPER, 24);
        text(card, total == 0 ? "No saved games yet" : "History is not loaded", 24, 36, 608, 32, INK);
        text(card, total == 0 ? "Completed and interrupted games will appear here." : "Waiting for the local game service.", 24, 124, 608, 24, MUTED);
    } else {
        for(int i = 0; i < 4; ++i) {
            char path[80], white[40], black[40], result[32], state[32], title[128], date[40], mode[16];
            snprintf(path, sizeof(path), "$.games[%d].id", i);
            int64_t id = ui_json_int(&bridge, bridge.history, path, 0);
            if(!id) break;
            snprintf(path, sizeof(path), "$.games[%d].white", i);
            ui_json_text(&bridge, bridge.history, path, white, sizeof(white));
            snprintf(path, sizeof(path), "$.games[%d].black", i);
            ui_json_text(&bridge, bridge.history, path, black, sizeof(black));
            snprintf(path, sizeof(path), "$.games[%d].result", i);
            ui_json_text(&bridge, bridge.history, path, result, sizeof(result));
            snprintf(path, sizeof(path), "$.games[%d].status", i);
            ui_json_text(&bridge, bridge.history, path, state, sizeof(state));
            lv_obj_t *b = button(root(), "", 32, 290+i*190, 656, 166, false, "review-game", A_REVIEW, id, "review");
            snprintf(title, sizeof(title), "%s vs %s", white, black);
            clipped_text(b, title, 24, 22, 608, 28, INK);
            snprintf(title, sizeof(title), "%s / %s", result, state);
            text(b, title, 24, 66, 608, 24, MUTED);
            snprintf(path, sizeof(path), "$.games[%d].created_at", i);
            ui_json_text(&bridge, bridge.history, path, date, sizeof(date));
            snprintf(path, sizeof(path), "$.games[%d].mode", i);
            ui_json_text(&bridge, bridge.history, path, mode, sizeof(mode));
            snprintf(title, sizeof(title), "%s / %s", date, mode);
            clipped_text(b, title, 24, 112, 608, 20, MUTED);
        }
    }
    disable(button(root(), LV_SYMBOL_LEFT " Previous", 32, 1090, 320, 88, false, "previous-history", A_HISTORY_PAGE, -4, NULL), total < 0 || offset <= 0);
    disable(button(root(), "Next " LV_SYMBOL_RIGHT, 368, 1090, 320, 88, false, "next-history", A_HISTORY_PAGE, 4, NULL), total < 0 || offset + 4 >= total);
    status_label = text(root(), "", 32, 1192, 656, 20, RED);
}
static void dropdown_event(lv_event_t *event) {
    lv_obj_t *o = lv_event_get_target(event);
    if(o == port_dropdown) config.port_index = (int)lv_dropdown_get_selected(o);
}
static void draw_position(int x, int y, int size, const char *fen) {
    /* 按 FEN 绘制棋子，用于开局目标图和历史回放。 */
    char pieces[64];
    memset(pieces, '.', sizeof(pieces));
    if(fen) {
        unsigned index = 0;
        for(const char *p = fen; *p && *p != ' ' && index < 64; ++p) {
            if(*p >= '1' && *p <= '8') index += (unsigned)(*p - '0');
            else if(*p != '/') pieces[index++] = *p;
        }
    }
    int cell = size / 8;
    if(current == UI_BOARD_SETUP) setup_expected = 0;
    for(int r = 0; r < 8; ++r) {
        char rank[2] = {(char)('8'-r), 0};
        text(root(), rank, x-24, y+r*cell+cell/2-12, 20, 20, MUTED);
        for(int c = 0; c < 8; ++c) {
            int square = diagnostic_square(r, c, config.diagnostic_rotation);
            int index = (7-square/8)*8+square%8; /* 所有棋盘共用传感器页方向；FEN 存储不变。 */
            if(current == UI_BOARD_SETUP && pieces[index]!='.') setup_expected |= UINT64_C(1)<<square;
            lv_obj_t *tile = box(root(), x+c*cell, y+r*cell, cell, cell, ((square/8+square%8)&1) ? 0xA49B85 : 0xE9E3D5, 0);
            piece_images[index] = lv_image_create(tile);
            lv_obj_center(piece_images[index]);
            if(pieces[index] == '.') lv_obj_add_flag(piece_images[index], LV_OBJ_FLAG_HIDDEN);
            else {
                char path[2048];
                bool white = pieces[index] >= 'A' && pieces[index] <= 'Z';
                char piece = white ? (char)(pieces[index] + ('a'-'A')) : pieces[index];
                snprintf(path, sizeof(path), "P:%s/%s-%c.png", SCB_UI_ASSET_DIR, white ? "white" : "black", piece);
                lv_image_set_src(piece_images[index], path);
            }
        }
    }
    for(int c = 0; c < 8; ++c) {
        char file[2] = {(char)('a'+c), 0};
        text(root(), file, x+c*cell+cell/2-6, y+size+10, 22, 20, MUTED);
    }
}
static void board_setup(void) {
    /* 图中是目标摆放，不是传感器实况；检查占用后还需人工确认棋种。 */
    config.reconnecting = state_flag("$.active");
    shell(config.reconnecting ? "Board connection" : "Set up the board",
          config.reconnecting ? "Reconnect and restore the last accepted position." :
          "Target layout / sensors detect presence, not piece type.");
    text(root(), mode_titles[config.mode], 32, 252, 656, 20, MUTED);
    button(root(), "Pieces / differences", 368, 860, 320, 48, false, "required-pieces", A_NAV, UI_REQUIRED_PIECES, "required-pieces");
    /* 此处是开局连接，独立 Board test 页复用同一个后台连接。 */
    port_dropdown = lv_dropdown_create(root());
    lv_obj_set_pos(port_dropdown, 32, 300);
    lv_obj_set_size(port_dropdown, 432, 64);
    lv_obj_set_style_text_font(port_dropdown, font(24), 0);
    lv_dropdown_set_options(port_dropdown, "No USB serial ports");
    lv_obj_add_event_cb(port_dropdown, dropdown_event, LV_EVENT_VALUE_CHANGED, NULL);
    port_options[0] = '\0';
    connection_button = button(root(), "Connect board", 480, 300, 208, 64, true, "connect-board", A_CONNECT, 0, NULL);
    lv_obj_set_style_text_font(connection_button, font(24), 0);
    char fen[201];
    bool saved_position = config.reconnecting && ui_json_text(&bridge, bridge.state, "$.fen", fen, sizeof(fen));
    draw_position(144, 390, 432, saved_position ? fen : position.custom ? position.fen : "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR");
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int square=diagnostic_square(row,col,config.diagnostic_rotation);
        /* 在棋子上方绘制透明边框，避免图片遮住红框。 */
        setup_tiles[square]=box(root(),144+col*54,390+row*54,54,54,PAPER,0);
        lv_obj_set_style_bg_opa(setup_tiles[square],LV_OPA_TRANSP,0);
        lv_obj_remove_flag(setup_tiles[square],LV_OBJ_FLAG_CLICKABLE);
    }
    status_label = text(root(), "", 32, 914, 656, 20, MUTED);
    lv_obj_set_height(status_label, 60);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    if(config.reconnecting) {
        /* 对局断线时复用连接入口；不会创建新对局或重置当前棋局。 */
        button(root(), "Return to game", 32, 988, 656, 72, true, "return-game", A_NAV, UI_GAME, "game");
        return;
    }
    check_button = button(root(), "Check position", 32, 988, 656, 72, false, "check-position", A_CHECK, 0, NULL);
    verified_button = button(root(), "I verified piece types and colors", 32, 1080, 656, 64, false, "verify-pieces", A_VERIFIED, 0, NULL);
    lv_obj_set_style_text_font(verified_button, font(24), 0);
    start_button = button(root(), "Start game", 32, 1160, 656, 64, true, "start-game", A_START, 0, "game");
}
static void active_game(void) {
    /* 先创建时钟和状态控件，后续由 refresh_live() 更新内容。 */
    shell("Current game", "Live turns, clocks and accepted physical moves.");
    for(int i = 0; i < 2; ++i) {
        lv_obj_t *card = box(root(), 32+i*336, 266, 320, 180, PAPER, 24);
        text(card, i ? "BLACK" : "WHITE", 24, 18, 272, 20, MUTED);
        char name[40];
        ui_json_text(&bridge, bridge.state, i ? "$.black" : "$.white", name, sizeof(name));
        clipped_text(card, name[0] ? name : "Not started", 24, 55, 272, 24, INK);
        clock_labels[i] = text(card, "--:--", 24, 100, 272, 40, INK);
    }
    lv_obj_t *last = box(root(), 32, 472, 656, 96, SOFT, 20);
    text(last, "LAST MOVE", 24, 18, 240, 20, MUTED);
    last_move_label = text(last, "No moves yet", 286, 28, 346, 28, INK);
    lv_obj_t *info = box(root(), 32, 590, 656, 310, PAPER, 24);
    text(info, "GAME STATUS / MOVE FEEDBACK", 24, 20, 608, 20, MUTED);
    /* 多个错误格子可上下滚动查看，不能用省略号截掉恢复指引。 */
    char mode[16];
    ui_json_text(&bridge, bridge.state, "$.mode", mode, sizeof(mode));
    lv_obj_t *feedback = box(info, 24, 76, 608, !strcmp(mode, "pvc") ? 100 : 160, PAPER, 0);
    lv_obj_add_flag(feedback, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_scroll_dir(feedback, LV_DIR_VER);
    lv_obj_set_scrollbar_mode(feedback, LV_SCROLLBAR_MODE_AUTO);
    status_label = text(feedback, "", 0, 0, 608, 24, INK);
    lv_obj_set_height(status_label, LV_SIZE_CONTENT);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_WRAP);
    if(!strcmp(mode, "coach")) {
        for(int i = 0; i < 2; ++i) {
            coaching_buttons[i] = button(info, "", 24+i*312, 248, 296, 48, false,
                                         i ? "game-coach-black" : "game-coach-white", A_COACH, i, NULL);
            lv_obj_set_style_text_font(coaching_buttons[i], font(20), 0);
        }
        hint_button = button(root(), "AI coaching", 32, 940, 208, 80, false, "ai-coaching", A_NAV, UI_COACHING, "coaching");
        lv_obj_set_style_text_font(hint_button, font(24), 0);
    } else if(!strcmp(mode, "pvc")) {
        guidance_buttons[2] = button(info, "Human Player Guidance: OFF", 24, 184, 608, 48, false,
                                     "game-guidance-human", A_GUIDANCE, 2, NULL);
        lv_obj_set_style_text_font(guidance_buttons[2], font(20), 0);
        automation_setting = button(info, "Automated Movement: OFF", 24, 248, 608, 48, false,
                                    "game-automated-movement", A_AUTOMATED_MOVEMENT, 0, NULL);
        lv_obj_set_style_text_font(automation_setting, font(20), 0);
        automation_notice = text(root(), "Manual execution.", 32, 904, 656, 20, MUTED);
    } else {
        for(int i = 0; i < 2; ++i) {
            guidance_buttons[i] = button(info, i ? "Black Guidance: OFF" : "White Guidance: OFF",
                                         24+i*312, 248, 296, 48, false,
                                         i ? "game-guidance-black" : "game-guidance", A_GUIDANCE, i, NULL);
            lv_obj_set_style_text_font(guidance_buttons[i], font(20), 0);
        }
        hint_button = button(root(), "Hint", 32, 940, 208, 80, false, "hint", A_HINT, 0, NULL);
    }
    if(!strcmp(mode, "pvc")) {
        pause_button = button(root(), "Pause", 32, 940, 320, 80, true, "pause", A_PAUSE, 0, NULL);
        end_button = button(root(), "End", 368, 940, 320, 80, false, "end", A_END, 0, NULL);
    } else {
    pause_button = button(root(), "Pause", 256, 940, 208, 80, true, "pause", A_PAUSE, 0, NULL);
    end_button = button(root(), "End", 480, 940, 208, 80, false, "end", A_END, 0, NULL);
    }
    move_button = button(root(), "Confirm move", 32, 1040, 656, 80, false, "confirm-move", A_CONFIRM_MOVE, 0, "move-editor");
    char first[8];
    bool promotions = ui_json_text(&bridge, bridge.state, "$.promotions[0]", first, sizeof(first));
    if(promotions) {
        lv_obj_add_flag(move_button, LV_OBJ_FLAG_HIDDEN);
        const char *names[] = {"Queen", "Rook", "Bishop", "Knight"};
        const char pieces[] = {'q','r','b','n'};
        char wanted[8];
        ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
        if(wanted[0]) {
            button(root(), "Computer move / confirm placement", 32, 1040, 656, 80, false,
                   "computer-instructions", A_NAV, UI_INSTRUCTIONS, "instructions");
        } else {
            for(int i = 0; i < 4; ++i) button(root(), names[i], 32+i*168, 1040, 152, 80, false, "promote", A_PROMOTE, pieces[i], NULL);
        }
    }
    lv_obj_t *position = button(root(), "View position", 32, 1140, 320, 80, false, "view-position", A_REVIEW,
                                ui_json_int(&bridge, bridge.state, "$.game_id", 0), "review");
    disable(position, ui_json_int(&bridge, bridge.state, "$.game_id", 0) <= 0);
    disable(button(root(), "Board connection", 368, 1140, 320, 80, false, "game-connection", A_NAV, UI_BOARD_SETUP, "board-setup"),
            !state_flag("$.active"));
}
/* 将屏幕格子反算为原始棋盘坐标；旋转只改变显示，不修改传感器数据。 */
static int diagnostic_square(int row, int column, int quarter_turns) {
    /* 后台已将 MCU 上起编号换成标准棋局坐标；所有页面左下角为 a1。
     * 传感器 O 的实物屏幕位置不变，只改编号及棋子赋值。 */
    (void)quarter_turns;
    return (7-row)*8+column;
}
static void diagnostics(void) {
    /* 固定实物显示方向：横轴 a-h、纵轴从下到上 1-8。 */
    shell("Board / Sensor Test", "Live occupancy only / piece types are not detected.");
    port_dropdown = lv_dropdown_create(root());
    lv_obj_set_pos(port_dropdown, 32, 270);
    lv_obj_set_size(port_dropdown, 432, 72);
    lv_obj_set_style_text_font(port_dropdown, font(24), 0);
    lv_dropdown_set_options(port_dropdown, "No USB serial ports");
    lv_obj_add_event_cb(port_dropdown, dropdown_event, LV_EVENT_VALUE_CHANGED, NULL);
    port_options[0] = '\0';
    connection_button = button(root(), "Connect", 480, 270, 208, 72, true, "connect-board", A_CONNECT, 0, NULL);
    lv_obj_set_style_text_font(connection_button, font(24), 0);
    text(root(), "O occupied / blank empty / ? unknown", 32, 358, 432, 20, MUTED);
    char rotation[48];
    snprintf(rotation, sizeof(rotation), "View: %d CW " LV_SYMBOL_REFRESH, config.diagnostic_rotation*90);
    lv_obj_t *rotate = button(root(), rotation, 480, 350, 208, 48, false,
                             "rotate-board", A_ROTATE_DIAGNOSTICS, 0, NULL);
    lv_obj_set_style_text_font(rotate, font(20), 0);
    lv_obj_add_flag(rotate, LV_OBJ_FLAG_HIDDEN);
    for(int r = 0; r < 8; ++r) {
        char rank[2] = {(char)('8'-r), 0};
        text(root(), rank, 82, 420+r*62, 24, 20, MUTED);
        for(int c = 0; c < 8; ++c) {
            int square = diagnostic_square(r, c, config.diagnostic_rotation);
            sensor_tiles[square] = button(root(), "?", 112+c*62, 400+r*62, 62, 62, false,
                                         "sensor-square", A_SQUARE, square, NULL);
            lv_obj_set_style_radius(sensor_tiles[square], 0, 0);
        }
    }
    for(int c = 0; c < 8; ++c) {
        char file[2] = {(char)('a'+c), 0};
        text(root(), file, 136+c*62, 908, 24, 20, MUTED);
    }
    sensor_detail = text(root(), "", 32, 950, 656, 24, INK);
    lv_obj_set_height(sensor_detail, 64);
    sensor_timing = text(root(), "", 32, 1022, 656, 20, MUTED);
    lv_obj_set_height(sensor_timing, 92);
    lv_label_set_long_mode(sensor_timing, LV_LABEL_LONG_DOT);
    scan_button = button(root(), "Scan now", 32, 1132, 208, 80, true, "scan-board", A_SCAN, 0, NULL);
    fault_reset_button = button(root(), "Reset fault", 256, 1132, 208, 80, false, "reset-fault", A_RESET_FAULT, 0, NULL);
    lv_obj_t *current_game = button(root(), "Current game", 480, 1132, 208, 80, false, "sensor-game", A_NAV, UI_GAME, "game");
    lv_obj_set_style_text_font(scan_button, font(20), 0);
    lv_obj_set_style_text_font(fault_reset_button, font(20), 0);
    lv_obj_set_style_text_font(current_game, font(20), 0);
    status_label = text(root(), "", 32, 1220, 656, 20, RED);
    lv_obj_set_height(status_label, 48);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
}
#include "led_test_ui.inc"
#include "custom_position_ui.inc"
#include "user_preset_ui.inc"

static void coaching_page(void) {
    shell("AI coaching", "Optional online advice / each player decides independently.");
    for(int i = 0; i < 2; ++i) {
        coaching_buttons[i] = button(root(), "", 32+i*336, 278, 320, 80, false,
                                     i ? "game-coach-black" : "game-coach-white", A_COACH, i, NULL);
        lv_obj_set_style_text_font(coaching_buttons[i], font(24), 0);
    }
    lv_obj_t *panel = box(root(), 32, 400, 656, 630, PAPER, 24);
    lv_obj_add_flag(panel, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_scroll_dir(panel, LV_DIR_VER);
    coaching_text = text(panel, "", 24, 28, 608, 24, INK);
    coaching_retry = button(root(), "Request AI advice", 32, 1060, 656, 80, true,
                            "retry-ai-coach", A_COACH_RETRY, 0, NULL);
    text(root(), "Advice does not move pieces or change the game.\nYou can continue if the service is unavailable.", 32, 1166, 656, 20, MUTED);
}
static void instructions(void) {
    shell("Computer move", "Follow the steps on the physical board.");
    char move[8];
    ui_json_text(&bridge, bridge.state, "$.computer_move", move, sizeof(move));
    snprintf(config.instruction_move, sizeof(config.instruction_move), "%s", move);
    text(root(), move[0] ? move : "No computer move pending", 32, 274, 656, 40, INK);
    lv_obj_t *card = box(root(), 32, 352, 656, 600, PAPER, 24);
    char lines[1400] = "", step[256], path[80];
    for(int i = 0; i < 5; ++i) {
        snprintf(path, sizeof(path), "$.computer_action.steps[%d]", i);
        if(!ui_json_text(&bridge, bridge.state, path, step, sizeof(step))) break;
        size_t used = strlen(lines);
        snprintf(lines+used, sizeof(lines)-used, "%d. %s\n\n", i+1, step);
    }
    text(card, lines[0] ? lines : "Waiting for a validated computer move.", 24, 32, 608, 28, INK);
    automation_notice = text(root(), "", 32, 954, 656, 20, MUTED);
    status_label = text(root(), "", 32, 976, 656, 24, MUTED);
    lv_obj_set_height(status_label, 104);
    lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
    computer_confirm = button(root(), "I placed the specified replacement", 32, 1100, 656, 80, true,
                              "confirm-computer", A_CONFIRM_COMPUTER, 0, NULL);
    lv_obj_set_style_text_font(computer_confirm, font(24), 0);
    automatic_button = button(root(), "Execute automatically", 32, 1100, 656, 80, true,
                              "execute-computer", A_EXECUTE_COMPUTER, 0, NULL);
    lv_obj_set_style_text_font(automatic_button, font(24), 0);
    text(root(), "Hall sensors check occupancy; confirm the actual piece yourself.", 32, 1200, 656, 20, MUTED);
}
static void review(void) {
    /* 显示已保存的局面，Previous/Next 只改变查看的步数。 */
    shell("Review game", "Saved positions / the physical board is not moved.");
    char fen[128], names[120], white[40], black[40];
    bool loaded = ui_json_text(&bridge, bridge.review, "$.fen", fen, sizeof(fen)) &&
                  ui_json_int(&bridge, bridge.review, "$.game_id", 0) == config.review_id;
    ui_json_text(&bridge, bridge.review, "$.white", white, sizeof(white));
    ui_json_text(&bridge, bridge.review, "$.black", black, sizeof(black));
    snprintf(names, sizeof(names), "%s vs %s", white, black);
    text(root(), loaded ? names : "Loading saved game...", 32, 260, 656, 24, MUTED);
    draw_position(64, 330, 592, loaded ? fen : NULL);
    review_move = text(root(), "", 32, 968, 656, 28, INK);
    lv_obj_set_height(review_move, 40);
    lv_label_set_long_mode(review_move, LV_LABEL_LONG_DOT);
    review_count = text(root(), "", 32, 1022, 656, 24, MUTED);
    review_previous = button(root(), LV_SYMBOL_LEFT " Previous", 32, 1100, 320, 96, false, "previous-move", A_REVIEW_STEP, -1, NULL);
    review_next = button(root(), "Next " LV_SYMBOL_RIGHT, 368, 1100, 320, 96, true, "next-move", A_REVIEW_STEP, 1, NULL);
    if(loaded) {
        config.review_ply = ui_json_int(&bridge, bridge.review, "$.ply", 0);
        config.review_total = ui_json_int(&bridge, bridge.review, "$.total", 0);
        char value[96], move[8];
        ui_json_text(&bridge, bridge.review, "$.move", move, sizeof(move));
        lv_label_set_text(review_move, move[0] ? move : "Starting position");
        snprintf(value, sizeof(value), "Position %" PRId64 " of %" PRId64, config.review_ply+1, config.review_total+1);
        lv_label_set_text(review_count, value);
    }
    disable(review_previous, !loaded || config.review_ply <= 0 || config.review_pending);
    disable(review_next, !loaded || config.review_ply >= config.review_total || config.review_pending);
}
static void move_editor(void) {
    /* 传感器走法不明确时输入 UCI；后台仍会检查合法性与实际占用。 */
    shell("Confirm move", "Use this for an ambiguous or special physical move.");
    text(root(), "UCI MOVE / FOR EXAMPLE e2e4", 32, 272, 656, 20, MUTED);
    name_input = lv_textarea_create(root());
    lv_obj_set_pos(name_input, 32, 316);
    lv_obj_set_style_text_font(name_input, font(28), 0);
    lv_obj_set_width(name_input, 656);
    lv_textarea_set_one_line(name_input, true);
    lv_obj_set_height(name_input, 104);
    lv_textarea_set_max_length(name_input, 5);
    lv_textarea_set_placeholder_text(name_input, "e2e4");
    lv_obj_add_event_cb(name_input, editor_event, LV_EVENT_READY, NULL);
    form_error = text(root(), "", 32, 448, 656, 20, RED);
    text(root(), "Finish moving the real pieces first. The service\nchecks legality and the matching occupied squares.", 32, 490, 656, 24, MUTED);
    lv_obj_t *keyboard = lv_keyboard_create(root());
    lv_obj_set_align(keyboard, LV_ALIGN_TOP_LEFT);
    lv_obj_set_pos(keyboard, 16, 684);
    lv_obj_set_size(keyboard, 688, 420);
    lv_obj_set_style_text_font(keyboard, font(24), 0);
    lv_keyboard_set_textarea(keyboard, name_input);
    lv_obj_add_event_cb(keyboard, editor_event, LV_EVENT_CANCEL, NULL);
    button(root(), "Confirm", 32, 1140, 320, 88, true, "save-move", A_SAVE, 0, "game");
    button(root(), "Cancel", 368, 1140, 320, 88, false, "cancel-move", A_NAV, UI_GAME, "game");
}
static void delete_dialog(void) {
    lv_obj_t *overlay = box(root(), 0, 0, 720, 1280, 0x30342D, 0);
    lv_obj_set_style_bg_opa(overlay, 190, 0);
    lv_obj_t *dialog = box(overlay, 32, 390, 656, 450, PAPER, 30);
    text(dialog, "Delete this player?", 32, 32, 592, 32, INK);
    clipped_text(dialog, selected.name, 32, 112, 592, 28, INK);
    text(dialog, "This removes the saved player from this Pi.", 32, 180, 592, 24, MUTED);
    button(dialog, "Delete", 32, 326, 280, 88, true, "confirm-delete", A_CONFIRM_DELETE, deleting_id, NULL);
    button(dialog, "Cancel", 328, 326, 296, 88, false, "cancel-delete", A_CANCEL, 0, "profiles");
}
static void save_player(void) {
    /* 两个表单共用保存入口：走法发给后台，玩家写入 SQLite。 */
    if(current == UI_MOVE_EDITOR && name_input) {
        const char *move = lv_textarea_get_text(name_input);
        size_t n = strlen(move);
        if((n == 4 || n == 5) && move[0] >= 'a' && move[0] <= 'h' && move[1] >= '1' && move[1] <= '8' &&
           move[2] >= 'a' && move[2] <= 'h' && move[3] >= '1' && move[3] <= '8' && (n == 4 || strchr("qrbn", move[4]))) {
            if(command("{\"cmd\":\"commit\",\"move\":\"%s\"}", move)) scb_ui_show(UI_GAME);
            else if(form_error) lv_label_set_text(form_error, local_notice);
        } else if(form_error) lv_label_set_text(form_error, "Use e2e4 or e7e8q (lowercase).");
        return;
    }
    if(!name_input || current != UI_PLAYER_EDITOR) return;
    const char *name = lv_textarea_get_text(name_input);
    bool ok = editing_id ? player_store_rename(&store, editing_id, name) : player_store_create(&store, name);
    if(ok) {
        page_offset = 0;
        scb_ui_show(UI_PROFILES);
    } else lv_label_set_text(form_error, store.error);
}
static void editor_event(lv_event_t *event) {
    if(lv_event_get_code(event) == LV_EVENT_CANCEL) scb_ui_show(current == UI_MOVE_EDITOR ? UI_GAME : UI_PROFILES);
    else save_player();
}
static void operation_error(const char *message) {
    char saved[sizeof(store.error)];
    snprintf(saved, sizeof(saved), "%s", message);
    scb_ui_show(UI_PROFILES);
    lv_obj_t *overlay = box(root(), 0, 0, 720, 1280, 0x30342D, 0);
    lv_obj_set_style_bg_opa(overlay, 190, 0);
    lv_obj_t *dialog = box(overlay, 32, 390, 656, 450, PAPER, 30);
    text(dialog, "Player could not be updated", 32, 32, 592, 28, INK);
    lv_obj_t *detail = text(dialog, saved, 32, 112, 592, 24, RED);
    lv_obj_set_height(detail, 180);
    lv_label_set_long_mode(detail, LV_LABEL_LONG_DOT);
    button(dialog, "Close", 32, 326, 592, 88, true, "close-error", A_CANCEL, 0, "profiles");
}
static bool service_online(void) {
    return bridge.connected && bridge.state[0] && (uint32_t)(lv_tick_get() - bridge.last_state) < 2000;
}
static bool state_flag(const char *path) { return service_online() && ui_json_int(&bridge, bridge.state, path, 0) != 0; }
static void label_value(lv_obj_t *label, const char *value) {
    if(label && strcmp(lv_label_get_text(label), value)) lv_label_set_text(label, value);
}
static void button_value(lv_obj_t *button_object, const char *value) {
    if(button_object) label_value(lv_obj_get_child(button_object, 0), value);
}
static bool command(const char *format, ...) {
    /* 把用户操作排入本机通信队列；发送成功不等于后台执行成功。 */
    char request[1024];
    va_list arguments;
    va_start(arguments, format);
    int n = vsnprintf(request, sizeof(request), format, arguments);
    va_end(arguments);
    local_notice[0] = '\0';
    if(n < 0 || (size_t)n >= sizeof(request) || !ui_bridge_send(&bridge, "%s", request)) {
        snprintf(local_notice, sizeof(local_notice), "%s", bridge.error[0] ? bridge.error : "Game service unavailable.");
        label_value(status_label, local_notice);
        return false;
    }
    return true;
}
static void request_history(void) { command("{\"cmd\":\"history\",\"offset\":%d}", config.history_offset); }
static void end_dialog(void) {
    end_dialog_open = true;
    lv_obj_t *overlay = box(root(), 0, 0, 720, 1280, 0x30342D, 0);
    lv_obj_set_style_bg_opa(overlay, 190, 0);
    lv_obj_t *dialog = box(overlay, 32, 280, 656, 740, PAPER, 30);
    text(dialog, "End game / record result", 32, 32, 592, 28, INK);
    const char *names[] = {"End without a result", "White wins", "Black wins", "Draw"};
    for(int i = 0; i < 4; ++i)
        button(dialog, names[i], 32, 120+i*112, 592, 88, i != 0, "confirm-end", A_CONFIRM_END, i, NULL);
    button(dialog, "Cancel", 32, 600, 592, 88, false, "cancel-end", A_CANCEL, 0, NULL);
}
static void refresh_live(void) {
    /* 根据后台状态更新文字和按钮，避免每次更新都重建整个页面。 */
    bool online = service_online(), active = state_flag("$.active"), paused = state_flag("$.paused");
    bool known = state_flag("$.board_known"), board_connected = state_flag("$.board_connected");
    char message[8192], error[512], value[256], mode[16];
    ui_json_text(&bridge, bridge.state, "$.mode", mode, sizeof(mode));
    message[0] = error[0] = '\0';
    if(local_notice[0]) snprintf(message, sizeof(message), "%s", local_notice);
    else if(!online) snprintf(message, sizeof(message), "Game service unavailable. Launch with pi5/start.sh ui.");
    else if(ui_json_text(&bridge, bridge.state, "$.error", error, sizeof(error)) && error[0]) snprintf(message, sizeof(message), "%s", error);
    else ui_json_text(&bridge, bridge.state, "$.message", message, sizeof(message));
    if(current == UI_HOME) {
        if(!local_notice[0] && online && !error[0]) snprintf(message, sizeof(message), "%s / %s", board_connected ? "Board connected" : "Board not connected", active ? paused ? "Game paused" : "Game in progress" : "No active game");
        if(continue_button) disable(continue_button, !online || ui_json_int(&bridge, bridge.state, "$.game_id", 0) <= 0);
    }
    if(current == UI_SETUP) for(unsigned i=0;i<hit_count;++i)
        if(hits[i].action==A_POSITION_KIND) disable(hits[i].obj, active || paused || state_flag("$.led_diagnostics.owned"));
    if(current == UI_REQUIRED_PIECES) {
        char mask[20]; ui_json_text(&bridge,bridge.state,"$.board",mask,sizeof(mask));
        if(position.displayed_known!=known || position.displayed_mask!=strtoull(mask,NULL,16)) required_pieces();
    }
    if(current == UI_CUSTOM_EDITOR) {
        disable(scan_button,!online || !board_connected || state_flag("$.usb_busy"));
        char sensor_status[96];
        custom_sensor_refresh(sensor_status, sizeof(sensor_status));
        snprintf(message, sizeof(message), "%s\n%s", sensor_status,
                 position.message[0] ? position.message : "Sensors check presence, not piece type/color.");
    }
    if(current == UI_POSITION_PRESETS) {
        char storage_error[512];ui_json_text(&bridge,bridge.presets,"$.storage_error",storage_error,sizeof(storage_error));
        snprintf(message,sizeof(message),"%s",storage_error[0] ? storage_error:position.message);
    }
    if(current == UI_BOARD_SETUP) {
        /* 新鲜占用匹配且人工确认后才启用 Start，后台还会再次检查。 */
        bool ready = state_flag("$.ready") && known;
        if(!ready) config.verified = false;
        if(check_button) disable(check_button, !online || !board_connected || state_flag("$.usb_busy"));
        if(start_button) disable(start_button, !ready || !config.verified || active);
        if(verified_button) {
            disable(verified_button, !ready);
            button_value(verified_button, config.verified ? "Verified: piece types and colors" : "I verified piece types and colors");
            lv_obj_set_style_bg_color(verified_button, lv_color_hex(config.verified ? 0xE6EEE7 : SOFT), 0);
        }
    }
    if(current == UI_GAME) {
        char fen[128], move[8], hint[1400], promotion[8], wanted[8], engine_error[512];
        ui_json_text(&bridge, bridge.state, "$.fen", fen, sizeof(fen));
        ui_json_text(&bridge, bridge.state, "$.last_move", move, sizeof(move));
        ui_json_text(&bridge, bridge.state, "$.hint", hint, sizeof(hint));
        ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
        ui_json_text(&bridge, bridge.state, "$.engine_error", engine_error, sizeof(engine_error));
        if(!online) label_value(title_label, "Service disconnected");
        else if(!active) label_value(title_label, ui_json_int(&bridge, bridge.state, "$.game_id", 0) > 0 ? "Game ended" : "No active game");
        else label_value(title_label, paused ? "Game paused" : strstr(fen, " w ") ? "White to move" : "Black to move");
        for(int i = 0; i < 2; ++i) {
            int64_t ms = ui_json_int(&bridge, bridge.state, i ? "$.black_ms" : "$.white_ms", -1);
            if(ms < 0 || !online) snprintf(value, sizeof(value), "--:--");
            else snprintf(value, sizeof(value), "%02" PRId64 ":%02" PRId64, (ms+999)/60000, ((ms+999)/1000)%60);
            label_value(clock_labels[i], value);
        }
        label_value(last_move_label, move[0] ? move : "No moves yet");
        if(active && !paused && !state_flag("$.motion_active") && !state_flag("$.restore") && !state_flag("$.ambiguous") && !error[0] && !local_notice[0]) {
            if(engine_error[0]) snprintf(message, sizeof(message), "%s unavailable: %s", !strcmp(mode, "coach") ? "AI coaching" : "Stockfish", engine_error);
            else if(wanted[0] && !state_flag("$.restore"))
                snprintf(message, sizeof(message), "Stockfish plays %s.\nOpen Computer move for physical steps.", wanted);
            else if((config.show_hint || !strcmp(mode, "coach")) && hint[0] && !state_flag("$.restore")) snprintf(message, sizeof(message), "%s", hint);
        }
        char game_status[160], source[8], destination[8], path[80];
        ui_json_text(&bridge, bridge.state, "$.game_status", game_status, sizeof(game_status));
        if(game_status[0] && !paused && !state_flag("$.restore") && !error[0]) {
            size_t used = strlen(message);
            snprintf(message+used, sizeof(message)-used, "\n%s", game_status);
        }
        if(state_flag("$.guidance") && !state_flag("$.restore") && !paused && !error[0] &&
           ui_json_text(&bridge, bridge.state, "$.legal_source", source, sizeof(source)) && source[0]) {
            snprintf(message, sizeof(message), "Lifted %s / legal destinations:", source);
            bool any = false;
            for(int i = 0; i < 27; ++i) {
                snprintf(path, sizeof(path), "$.legal_destinations[%d]", i);
                if(!ui_json_text(&bridge, bridge.state, path, destination, sizeof(destination))) break;
                size_t used = strlen(message);
                snprintf(message+used, sizeof(message)-used, "%s%s", any ? ", " : " ", destination);
                any = true;
            }
            if(!any) strncat(message, " none", sizeof(message)-strlen(message)-1);
        }
        char correction[6400];
        if(online && active && ui_json_text(&bridge, bridge.state, "$.board_correction.text", correction, sizeof(correction)) && correction[0]) {
            /* 保留原错误原因，把具体缺少/多出的格子放在其后；不改变恢复门槛。 */
            size_t used = strlen(message);
            snprintf(message+used, sizeof(message)-used, "\n%s", correction);
        }
        bool has_promotion = ui_json_text(&bridge, bridge.state, "$.promotions[0]", promotion, sizeof(promotion));
        bool promotion_controls = false;
        for(unsigned i = 0; i < hit_count; ++i) if(hits[i].action == A_PROMOTE || !strcmp(hits[i].id, "computer-instructions")) promotion_controls = true;
        if(!end_dialog_open && has_promotion != promotion_controls) {
            scb_ui_show(UI_GAME);
            return;
        }
        if(hint_button) disable(hint_button, !active || (strcmp(mode, "coach") && (paused || !state_flag("$.synced") || state_flag("$.thinking"))));
        bool clock_expired = ui_json_int(&bridge, bridge.state, "$.white_ms", -1) == 0 ||
                             ui_json_int(&bridge, bridge.state, "$.black_ms", -1) == 0;
        disable(pause_button, !active || (paused && (!state_flag("$.synced") || clock_expired)));
        disable(end_button, !active);
        disable(move_button, !active || paused || !known || state_flag("$.motion_busy"));
        button_value(pause_button, paused ? "Resume" : "Pause");
        for(int i = 0; i < 3; ++i) if(guidance_buttons[i]) {
            const char *path = i == 2 ? "$.guidance_human" : i ? "$.guidance_black" : "$.guidance_white";
            snprintf(value, sizeof(value), "%s Guidance: %s", i == 2 ? "Human Player" : i ? "Black" : "White",
                     state_flag(path) ? "ON" : "OFF");
            button_value(guidance_buttons[i], value);
            disable(guidance_buttons[i], !active);
        }
        button_value(move_button, wanted[0] ? "Computer move / instructions" : "Confirm move");
    }
    if(current == UI_GAME || current == UI_COACHING) {
        for(int i = 0; i < 2; ++i) if(coaching_buttons[i]) {
            snprintf(value, sizeof(value), "%s AI: %s", i ? "Black" : "White", state_flag(i ? "$.coach_black" : "$.coach_white") ? "ON" : "OFF");
            button_value(coaching_buttons[i], value);
            disable(coaching_buttons[i], !active || !online || strcmp(mode, "coach"));
        }
    }
    if(current == UI_COACHING) {
        char hint[1400], problem[512];
        ui_json_text(&bridge, bridge.state, "$.hint", hint, sizeof(hint));
        ui_json_text(&bridge, bridge.state, "$.engine_error", problem, sizeof(problem));
        const char *advice = !online ? "Game service unavailable." : !active ? "No active coaching game." :
            strcmp(mode, "coach") ? "AI coaching is available in With coaching mode." :
            !state_flag("$.coaching_enabled") ? "The current player has AI coaching OFF." :
            problem[0] ? problem : state_flag("$.thinking") ? "AI coach is thinking. You can keep playing." : hint[0] ? hint :
            "No AI advice yet. Request advice when the board is synchronized.";
        label_value(coaching_text, advice);
        disable(coaching_retry, !online || !active || paused || !state_flag("$.coaching_enabled") || !state_flag("$.synced") || state_flag("$.thinking"));
        button_value(coaching_retry, problem[0] ? "Retry AI advice" : "Request AI advice");
    }
    if(current == UI_BOARD_SETUP || current == UI_DIAGNOSTICS) {
        char options[sizeof(port_options)] = "", path[80], port[128];
        int count = 0;
        for(int i = 0; i < 8; ++i) {
            snprintf(path, sizeof(path), "$.ports[%d].port", i);
            if(!ui_json_text(&bridge, bridge.state, path, port, sizeof(port))) break;
            size_t used = strlen(options);
            snprintf(options+used, sizeof(options)-used, "%s%s", i ? "\n" : "", port);
            ++count;
        }
        if(!count) snprintf(options, sizeof(options), "No USB serial ports");
        if(strcmp(options, port_options)) {
            snprintf(port_options, sizeof(port_options), "%s", options);
            lv_dropdown_set_options(port_dropdown, options);
            if(config.port_index >= count) config.port_index = 0;
            lv_dropdown_set_selected(port_dropdown, (uint32_t)config.port_index);
        }
        disable(port_dropdown, !online || board_connected || state_flag("$.usb_busy") || !count);
        disable(connection_button, !online || state_flag("$.usb_busy") || (!count && !board_connected));
        button_value(connection_button, board_connected ? "Disconnect" : current == UI_DIAGNOSTICS ? "Connect" : "Connect board");
        if(online && !error[0] && !local_notice[0] && !board_connected)
            snprintf(message, sizeof(message), "Choose a USB port above, then connect the board.");
    }
    if(current == UI_BOARD_SETUP) {
        char sensor_status[96], previous[256];
        occupancy_borders(setup_tiles,setup_expected,sensor_status,sizeof(sensor_status));
        snprintf(previous,sizeof(previous),"%.255s",message);
        snprintf(message,sizeof(message),"%s\n%s",sensor_status,previous);
    }
    if(current == UI_DIAGNOSTICS) {
        char mask_text[32], expected_text[32];
        uint64_t mask = 0, expected = 0;
        if(known && ui_json_text(&bridge, bridge.state, "$.board", mask_text, sizeof(mask_text))) mask = strtoull(mask_text, NULL, 16);
        bool compare = known && ui_json_text(&bridge, bridge.state, "$.expected_board", expected_text, sizeof(expected_text));
        if(compare) expected = strtoull(expected_text, NULL, 16);
        for(int i = 0; i < 64; ++i) {
            bool occupied = known && ((mask >> i) & 1);
            button_value(sensor_tiles[i], !known ? "?" : occupied ? "O" : "");
            uint32_t color = !known ? 0xE6E5DF : occupied ? 0xCEDECE : ((i/8+i%8)&1) ? 0xA49B85 : 0xE9E3D5;
            lv_obj_set_style_bg_color(sensor_tiles[i], lv_color_hex(color), 0);
            lv_obj_set_style_border_width(sensor_tiles[i], compare && (((mask ^ expected) >> i) & 1) ? 3 : 0, 0);
            lv_obj_set_style_border_color(sensor_tiles[i], lv_color_hex(RED), 0);
        }
        int q = config.selected_square;
        int pcb_row = 0, pcb_col = 0;
        for(int r = 0; r < 8; ++r)
            for(int c = 0; c < 8; ++c)
                if(diagnostic_square(r, c, config.diagnostic_rotation) == q) {
                    pcb_row = r; pcb_col = c;
                }
        snprintf(value, sizeof(value), "Board %c%d / MCU raw %c%d: %s / %s", 'a'+pcb_col, 8-pcb_row, 'a'+q%8, 8-q/8, !known ? "Unavailable" : ((mask>>q)&1) ? "Occupied" : "Empty",
                 !known ? "No fresh sensor data" : compare ? mask == expected ? "Board matches" : "Red border = mismatch" : "No game position to compare");
        label_value(sensor_detail, value);
        int64_t period = ui_json_int(&bridge, bridge.state, "$.scan_timing.frame_us", -1);
        int64_t debounce = ui_json_int(&bridge, bridge.state, "$.scan_timing.debounce_us", -1);
        int64_t round_trip = ui_json_int(&bridge, bridge.state, "$.scan_round_trip_ms", -1);
        if(online && board_connected && period > 0)
            snprintf(value, sizeof(value), "MCU scan period: %.2f ms / %.1f Hz\nDebounce: %.2f ms / USB round trip: %" PRId64 " ms", period/1000.0, 1000000.0/period, debounce/1000.0, round_trip);
        else snprintf(value, sizeof(value), "Scan timing unavailable. Connect and press Scan now.");
        label_value(sensor_timing, value);
        disable(scan_button, !online || !board_connected || state_flag("$.usb_busy"));
        char fault[256];
        ui_json_text(&bridge, bridge.state, "$.fault", fault, sizeof(fault));
        disable(fault_reset_button, !online || !board_connected || !fault[0] || state_flag("$.usb_busy") || state_flag("$.motion_busy"));
        char diagnostic_error[160];
        if(ui_json_text(&bridge, bridge.state, "$.diagnostic_error", diagnostic_error, sizeof(diagnostic_error)) && diagnostic_error[0])
            snprintf(message, sizeof(message), "%s", diagnostic_error);
        else if(online && !error[0]) snprintf(message, sizeof(message), "%s", !known ? "Occupancy unavailable / no fresh scan" : mask ? "Live sensor data / tap a square" : "Empty board / valid sensor data");
    }
    if(current == UI_INSTRUCTIONS) {
        char wanted[8], replacement[32];
        ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
        if(online && strcmp(wanted, config.instruction_move)) {
            scb_ui_show(UI_GAME);
            return;
        }
        bool replacement_needed = ui_json_text(&bridge, bridge.state, "$.computer_action.replacement", replacement, sizeof(replacement));
        if(replacement_needed) {
            lv_obj_remove_flag(computer_confirm, LV_OBJ_FLAG_HIDDEN);
            snprintf(value, sizeof(value), "I placed the %s", replacement);
            button_value(computer_confirm, value);
        } else lv_obj_add_flag(computer_confirm, LV_OBJ_FLAG_HIDDEN);
        disable(computer_confirm, !active || paused || !known || !replacement_needed || state_flag("$.restore") || !state_flag("$.computer_action.placement_matches"));
        bool automatic = state_flag("$.automated_movement") && state_flag("$.automated_movement_ready") &&
                         state_flag("$.automatic_motion_enabled") && state_flag("$.computer_action.automatic_eligible");
        if(automatic) lv_obj_remove_flag(automatic_button, LV_OBJ_FLAG_HIDDEN);
        else lv_obj_add_flag(automatic_button, LV_OBJ_FLAG_HIDDEN);
        disable(automatic_button, !online || !active || paused || !state_flag("$.synced") || state_flag("$.motion_busy") || state_flag("$.usb_busy"));
        if(!wanted[0] && online && !error[0]) snprintf(message, sizeof(message), "No computer move pending. Return to the game.");
    }
    if(current == UI_BOARD_TEST || current == UI_LED_TEST || is_led_page(current)) refresh_led_page();
    if(current == UI_REVIEW && error[0]) label_value(review_move, error);
    if(automation_setting) {
        button_value(automation_setting, state_flag("$.automated_movement") ? "Automated Movement: ON" : "Automated Movement: OFF");
        disable(automation_setting, !online || !active || state_flag("$.motion_setting_locked"));
    }
    if(automation_notice)
        label_value(automation_notice, state_flag("$.automated_movement") && !state_flag("$.automated_movement_ready") ?
                    "Not ready. Use manual computer-move instructions." : "Manual execution.");
    char board_fault[256];
    if((current == UI_BOARD_SETUP || current == UI_GAME || current == UI_DIAGNOSTICS || current == UI_INSTRUCTIONS) && ui_json_text(&bridge, bridge.state, "$.fault", board_fault, sizeof(board_fault)) && board_fault[0])
        snprintf(message, sizeof(message), "Fault: %.150s. Resolve it; Board Test > Reset fault, then Resume.", board_fault);
    label_value(status_label, message);
}
static void click(lv_event_t *event) {
    /* 按绑定的 Action 分发点击；改设置、切页面或向后台发请求。 */
    Hit hit = *(Hit *)lv_event_get_user_data(event);
    if(lv_obj_has_state(hit.obj, LV_STATE_DISABLED)) return;
    switch(hit.action) {
        case A_NONE: break;
        /* 交给主循环正常退出，继续执行窗口、数据库及后台清理。 */
        case A_QUIT: quit_requested = true; break;
        case A_NAV:
            if(!strcmp(hit.id, "new-game")) config.automated_movement = false;
            if(hit.value == UI_PROFILES && current == UI_HOME) config.pick_side = -1;
            scb_ui_show((UiScreen)hit.value);
            if(hit.value == UI_HISTORY) request_history();
            break;
        case A_SELECT:
            if(!player_store_select(&store, hit.value)) operation_error(store.error);
            else scb_ui_show(UI_PROFILES);
            break;
        case A_NEW: editing_id = 0; scb_ui_show(UI_PLAYER_EDITOR); break;
        case A_EDIT: editing_id = selected.id; scb_ui_show(UI_PLAYER_EDITOR); break;
        case A_SAVE: save_player(); break;
        case A_CANCEL: scb_ui_show(current == UI_PLAYER_EDITOR ? UI_PROFILES : current); break;
        case A_DELETE: deleting_id = hit.value; delete_dialog(); break;
        case A_CONFIRM_DELETE:
            if(!player_store_delete(&store, hit.value)) operation_error(store.error);
            else scb_ui_show(UI_PROFILES);
            break;
        case A_PAGE:
            page_offset += (int)hit.value * SCB_PLAYER_PAGE_SIZE;
            if(page_offset < 0) page_offset = 0;
            scb_ui_show(UI_PROFILES);
            break;
        case A_RETRY:
            player_store_close(&store);
            player_store_open(&store, database_path);
            scb_ui_show(UI_PROFILES);
            break;
        case A_MODE: config.mode = (int)hit.value; scb_ui_show(UI_SETUP); break;
        case A_SIDE: {
            ScbPlayer human = config.human ? config.black : config.white;
            config.human = (int)hit.value;
            if(config.human) config.black = human;
            else config.white = human;
            scb_ui_show(UI_SETUP); break;
        }
        case A_CLOCK: config.minutes = (int)hit.value; scb_ui_show(UI_SETUP); break;
        case A_PICK: config.pick_side = (int)hit.value; scb_ui_show(UI_PROFILES); break;
        case A_USE_PLAYER:
            if(config.pick_side == 1 || (config.pick_side < 0 && config.mode == 1 && config.human)) config.black = selected;
            else config.white = selected;
            config.pick_side = -1;
            scb_ui_show(UI_SETUP); break;
        case A_PRESET_SAVE: case A_PRESET_SECTION: case A_PRESET_RENAME: case A_PRESET_DELETE:
        case A_PRESET_SUBMIT: case A_PRESET_CANCEL:
            preset_action(hit); break;
        case A_POSITION_KIND: case A_CUSTOM_PIECE: case A_CUSTOM_SQUARE: case A_CUSTOM_CLEAR:
        case A_CUSTOM_STANDARD: case A_CUSTOM_TURN: case A_CUSTOM_VALIDATE: case A_PRESET_LOAD:
        case A_FEN_APPLY: case A_ADVANCED_APPLY: case A_CUSTOM_CASTLE: case A_CUSTOM_PAGE:
            position_action(hit); break;
        case A_PREPARE: {
            if(position.custom && !position.valid) {
                snprintf(local_notice, sizeof(local_notice), "Validate the custom position before board setup.");
                label_value(status_label, local_notice);
                break;
            }
            if(config.mode == 2 && (config.coach[0] < 0 || config.coach[1] < 0)) {
                snprintf(local_notice, sizeof(local_notice), "White and Black must each choose AI coaching ON or OFF.");
                label_value(status_label, local_notice);
                break;
            }
            if((config.mode != 1 && (!config.white.id || !config.black.id || config.white.id == config.black.id)) ||
               (config.mode == 1 && !(config.human ? config.black.id : config.white.id))) {
                snprintf(local_notice, sizeof(local_notice), "%s", config.mode == 1 ? "Choose a saved human player." : "Choose two different saved players.");
                label_value(status_label, local_notice);
                break;
            }
            config.verified = false;
            config.show_hint = config.mode == 2;
            char quoted_fen[450];
            if(!ui_json_quote(&bridge, position.fen, quoted_fen, sizeof(quoted_fen))) break;
            if(command("{\"cmd\":\"prepare\",\"mode\":\"%s\",\"white_id\":%" PRId64 ",\"black_id\":%" PRId64 ",\"human\":\"%s\",\"minutes\":%d,\"guidance_white\":%s,\"guidance_black\":%s,\"guidance_human\":%s,\"automated_movement\":%s,\"coach_white\":%s,\"coach_black\":%s,\"starting_position\":\"%s\",\"fen\":%s}",
                mode_codes[config.mode], config.white.id, config.black.id, config.human ? "b" : "w", config.minutes, config.guidance[0] ? "true" : "false", config.guidance[1] ? "true" : "false", config.human_guidance ? "true" : "false", config.mode == 1 && config.automated_movement ? "true" : "false",
                config.coach[0] == 1 ? "true" : "false", config.coach[1] == 1 ? "true" : "false", position.custom ? "custom" : "traditional", quoted_fen)) scb_ui_show(UI_BOARD_SETUP);
            break;
        }
        case A_CHECK: config.verified = false; command("{\"cmd\":\"check\"}"); break;
        case A_VERIFIED: config.verified = !config.verified; refresh_live(); break;
        case A_START: position.starting = command("{\"cmd\":\"start\",\"verified\":%s}", config.verified ? "true" : "false"); break;
        case A_PAUSE: command(state_flag("$.paused") ? "{\"cmd\":\"resume\"}" : "{\"cmd\":\"pause\"}"); break;
        case A_END: end_dialog(); break;
        case A_CONFIRM_END: {
            const char *results[] = {"*", "1-0", "0-1", "1/2-1/2"};
            if(command("{\"cmd\":\"end\",\"result\":\"%s\"}", results[hit.value])) {
                config.ending = true;
                scb_ui_show(UI_GAME);
            }
            break;
        }
        case A_COACH:
            if(current == UI_SETUP) {
                config.coach[hit.value / 2] = (int)(hit.value % 2);
                scb_ui_show(UI_SETUP);
            } else command("{\"cmd\":\"coaching\",\"side\":\"%s\",\"enabled\":%s}", hit.value ? "b" : "w",
                           state_flag(hit.value ? "$.coach_black" : "$.coach_white") ? "false" : "true");
            break;
        case A_COACH_RETRY: command("{\"cmd\":\"hint\"}"); break;
        case A_HINT: config.show_hint = true; command("{\"cmd\":\"hint\"}"); break;
        case A_AUTOMATED_MOVEMENT:
            if(current == UI_SETUP) {
                config.automated_movement = !config.automated_movement;
                scb_ui_show(UI_SETUP);
            } else command("{\"cmd\":\"automated_movement\",\"enabled\":%s}", state_flag("$.automated_movement") ? "false" : "true");
            break;
        case A_GUIDANCE:
            if(current == UI_SETUP) {
                if(hit.value == 2) config.human_guidance = !config.human_guidance;
                else config.guidance[hit.value] = !config.guidance[hit.value];
                scb_ui_show(UI_SETUP);
            } else {
                char human[4];
                ui_json_text(&bridge, bridge.state, "$.human", human, sizeof(human));
                const char *side = hit.value == 2 ? human : hit.value ? "b" : "w";
                const char *path = hit.value == 2 ? "$.guidance_human" : hit.value ? "$.guidance_black" : "$.guidance_white";
                command("{\"cmd\":\"guidance\",\"side\":\"%s\",\"enabled\":%s}", side, state_flag(path) ? "false" : "true");
            }
            break;
        case A_SCAN: command("{\"cmd\":\"scan\"}"); break;
        case A_RESET_FAULT: command("{\"cmd\":\"reset_fault\"}"); break;
        case A_EXECUTE_COMPUTER: {
            char move[8];
            if(ui_json_text(&bridge, bridge.state, "$.computer_move", move, sizeof(move)))
                command("{\"cmd\":\"execute_computer\",\"move\":\"%s\"}", move);
            break;
        }
        case A_SQUARE: config.selected_square = (int)hit.value; refresh_live(); break;
        case A_ROTATE_DIAGNOSTICS:
            /* Fixed PCB view: rotation is disabled. */
            scb_ui_show(UI_DIAGNOSTICS);
            break;
        case A_LED_OPEN: {
            const char *modes[] = {"auto", "manual", "current"};
            if(command("{\"cmd\":\"led_diag_enter\",\"mode\":\"%s\"}", modes[hit.value]))
                scb_ui_show((UiScreen)(UI_LED_AUTO + hit.value));
            break;
        }
        case A_LED_START: command("{\"cmd\":\"led_diag_start\"}"); break;
        case A_LED_PAUSE: command("{\"cmd\":\"led_diag_pause\"}"); break;
        case A_LED_RESUME: command("{\"cmd\":\"led_diag_resume\"}"); break;
        case A_LED_STOP: command("{\"cmd\":\"led_diag_stop\"}"); break;
        case A_LED_RESTART: command("{\"cmd\":\"led_diag_restart\"}"); break;
        case A_LED_CLEAR: command("{\"cmd\":\"led_diag_clear\"}"); break;
        case A_LED_COLOR: led_color_choice = (int)hit.value; refresh_led_page(); break;
        case A_LED_SQUARE: {
            char square[3] = {(char)('a'+hit.value%8), (char)('1'+hit.value/8), 0};
            const char *colors[] = {"red", "green", "blue", "white", "off"};
            command("{\"cmd\":\"led_diag_manual\",\"square\":\"%s\",\"color\":\"%s\"}", square, colors[led_color_choice]);
            break;
        }
        case A_LED_PATTERN: {
            const char *patterns[] = {"maximum", "red", "green", "blue", "white", "transition"};
            command("{\"cmd\":\"led_diag_pattern\",\"pattern\":\"%s\"}", patterns[hit.value]);
            break;
        }
        case A_CONFIRM_COMPUTER: {
            char move[8];
            if(ui_json_text(&bridge, bridge.state, "$.computer_move", move, sizeof(move)))
                command("{\"cmd\":\"confirm_computer\",\"move\":\"%s\"}", move);
            break;
        }
        case A_CONFIRM_MOVE:
            { char wanted[8];
              ui_json_text(&bridge, bridge.state, "$.computer_move", wanted, sizeof(wanted));
              scb_ui_show(wanted[0] ? UI_INSTRUCTIONS : UI_MOVE_EDITOR); }
            break;
        case A_PROMOTE: {
            char move[8];
            if(ui_json_text(&bridge, bridge.state, "$.promotions[0]", move, sizeof(move))) {
                move[4] = (char)hit.value; move[5] = '\0';
                command("{\"cmd\":\"commit\",\"move\":\"%s\"}", move);
            }
            break;
        }
        case A_CONNECT:
            if(state_flag("$.board_connected")) command("{\"cmd\":\"disconnect\"}");
            else {
                char path[80], port[128], quoted[800];
                snprintf(path, sizeof(path), "$.ports[%d].port", config.port_index);
                if(ui_json_text(&bridge, bridge.state, path, port, sizeof(port)) && ui_json_quote(&bridge, port, quoted, sizeof(quoted)))
                    command("{\"cmd\":\"connect\",\"port\":%s}", quoted);
            }
            break;
        case A_HISTORY_PAGE:
            config.history_offset += (int)hit.value;
            if(config.history_offset < 0) config.history_offset = 0;
            request_history(); break;
        case A_REVIEW:
            config.review_return = current == UI_GAME ? UI_GAME : UI_HISTORY;
            config.review_id = hit.value;
            config.review_ply = current == UI_GAME ? 1000000 : 0;
            config.review_pending = true;
            bridge.review[0] = '\0';
            command("{\"cmd\":\"review\",\"game_id\":%" PRId64 ",\"ply\":%" PRId64 "}", config.review_id, config.review_ply);
            scb_ui_show(UI_REVIEW); break;
        case A_REVIEW_STEP:
            config.review_pending = true;
            command("{\"cmd\":\"review\",\"game_id\":%" PRId64 ",\"ply\":%" PRId64 "}", config.review_id, config.review_ply+hit.value);
            disable(review_previous, true); disable(review_next, true); break;
    }
}
void scb_ui_show(UiScreen screen) {
    /* 页面编号相当于路由，决定调用哪个页面创建函数。 */
    if(is_led_page(current) && screen != current) {
        char phase[32];
        ui_json_text(&bridge, bridge.state, "$.led_diagnostics.phase", phase, sizeof(phase));
        if(led_pending_screen < 0) command("{\"cmd\":\"led_diag_exit\"}");
        if(state_flag("$.led_diagnostics.owned") && strcmp(phase, "disconnected") && strcmp(phase, "error")) {
            led_pending_screen = (int)screen;
            return; /* Keep this page until the final clear is acknowledged. */
        }
        /* Disconnected/error mode has no sequence timer. Allow access to Sensor
         * Test for reconnection; backend ownership still blocks gameplay. */
    }
    bool entering_presets=screen==UI_POSITION_PRESETS && current!=screen;
    position.preset_dialog=0;
    position.preset_pending=false;
    position.preset_error=position.preset_submit=position.preset_cancel=NULL;
    current = screen;
    if(entering_presets) preset_request_list();
    switch(screen) {
        case UI_HOME: home(); break;
        case UI_SETUP: setup(); break;
        case UI_PROFILES: profiles(); break;
        case UI_HISTORY: history(); break;
        case UI_PLAYER_EDITOR: player_editor(); break;
        case UI_BOARD_SETUP: board_setup(); break;
        case UI_GAME: active_game(); break;
        case UI_REVIEW: review(); break;
        case UI_MOVE_EDITOR: move_editor(); break;
        case UI_DIAGNOSTICS: diagnostics(); break;
        case UI_INSTRUCTIONS: instructions(); break;
        case UI_COACHING: coaching_page(); break;
        case UI_CUSTOM_EDITOR: custom_editor(); break;
        case UI_POSITION_PRESETS: preset_positions(); break;
        case UI_FEN_IMPORT: fen_import(); break;
        case UI_POSITION_ADVANCED: position_advanced(); break;
        case UI_REQUIRED_PIECES: required_pieces(); break;
        case UI_BOARD_TEST: board_test_menu(); break;
        case UI_LED_TEST: led_test_menu(); break;
        case UI_LED_AUTO: case UI_LED_MANUAL: case UI_LED_CURRENT: led_test_page(); break;
        default: break;
    }
    refresh_live();
    lv_obj_update_layout(root());
}
void scb_ui_init(const char *path) {
    /* 打开玩家库、初始化本机通信，再显示首页。 */
    page_offset = 0;
    quit_requested = false;
    led_color_choice = 0;
    led_pending_screen = -1;
    editing_id = deleting_id = 0;
    memset(&config, 0, sizeof(config));
    position_reset();
    config.minutes = 10;
    config.diagnostic_rotation = 3; /* Fixed final Pi Terminal view. */
    config.coach[0] = config.coach[1] = -1;
    config.pick_side = -1;
    config.review_return = UI_HISTORY;
    local_notice[0] = '\0';
    player_store_open(&store, path);
    snprintf(database_path, sizeof(database_path), "%s", store.path);
    ui_bridge_init(&bridge, getenv("SCB_UI_TEST_MODE") != NULL);
    scb_ui_show(UI_HOME);
}
void scb_ui_shutdown(void) {
    if(state_flag("$.led_diagnostics.owned")) {
        ui_bridge_send(&bridge, "{\"cmd\":\"led_diag_exit\"}");
        ui_bridge_poll(&bridge, lv_tick_get());
    }
    ui_bridge_close(&bridge); player_store_close(&store);
}
bool scb_ui_quit_requested(void) { return quit_requested; }
void scb_ui_preview_setup(int mode) {
    /* 仅供离线版式渲染，不向后台发送设置。 */
    if(!bridge.disabled || mode < 0 || mode > 2) return;
    config.mode = mode;
    scb_ui_show(UI_SETUP);
}
void scb_ui_preview_feedback(UiScreen screen, int state) {
    /* 只供 --snapshots 的隔离预览，模拟数据绝不进入正常应用或真实数据库。 */
    if(!bridge.disabled || (screen!=UI_CUSTOM_EDITOR && screen!=UI_BOARD_SETUP)) return;
    position.custom=true;
    position_load("K6k/8/8/8/8/8/P7/6N1 w - - 0 1");
    snprintf(position.message,sizeof(position.message),"Preview fixture / simulated sensor data.");
    uint64_t expected=(UINT64_C(1)<<56)|(UINT64_C(1)<<63)|(UINT64_C(1)<<8)|(UINT64_C(1)<<6);
    uint64_t mask=state==2 ? (expected & ~(UINT64_C(1)<<8))|(UINT64_C(1)<<27):expected;
    bridge.connected=true; bridge.last_state=lv_tick_get();
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":%s,\"board\":\"%016" PRIX64 "\",\"message\":\"Preview fixture / simulated sensor data.\"}",state ? "true":"false",mask);
    scb_ui_show(screen);
}
void scb_ui_text_input(const char *value) {
    if((position.preset_dialog==1 || position.preset_dialog==2 || current == UI_PLAYER_EDITOR || current == UI_MOVE_EDITOR || current == UI_FEN_IMPORT || current == UI_POSITION_ADVANCED) && name_input) lv_textarea_add_text(name_input, value);
}
void scb_ui_backspace(void) {
    if((position.preset_dialog==1 || position.preset_dialog==2 || current == UI_PLAYER_EDITOR || current == UI_MOVE_EDITOR || current == UI_FEN_IMPORT || current == UI_POSITION_ADVANCED) && name_input) lv_textarea_delete_char(name_input);
}
void scb_ui_submit(void) {
    if(position.preset_dialog) preset_action((Hit){.action=A_PRESET_SUBMIT});
    else if(current == UI_FEN_IMPORT) position_action((Hit){.action=A_FEN_APPLY});
    else if(current == UI_POSITION_ADVANCED) position_action((Hit){.action=A_ADVANCED_APPLY});
    else save_player();
}
void scb_ui_tick(void) {
    /* 主循环反复调用：收后台消息，按结果跳转并更新实时显示。 */
    last_changes = ui_bridge_poll(&bridge, lv_tick_get());
    if(last_changes & SCB_BRIDGE_POSITION) position_reply();
    if(last_changes & SCB_BRIDGE_PRESETS) preset_reply();
    if(position.preset_pending && !service_online()) {
        position.preset_pending=false;
        disable(position.preset_submit,true);disable(position.preset_cancel,false);
        label_value(position.preset_error,"Connection lost. Changes may have been saved. Cancel and reopen My Presets before retrying.");
    }
    if(led_pending_screen >= 0) {
        char phase[32];
        ui_json_text(&bridge, bridge.state, "$.led_diagnostics.phase", phase, sizeof(phase));
        if(!state_flag("$.led_diagnostics.owned") || !service_online() ||
           !strcmp(phase, "disconnected") || !strcmp(phase, "error")) {
            UiScreen target = (UiScreen)led_pending_screen;
            led_pending_screen = -1;
            scb_ui_show(target);
        }
    }
    if((last_changes & SCB_BRIDGE_HISTORY) && current == UI_HISTORY) scb_ui_show(UI_HISTORY);
    if((last_changes & SCB_BRIDGE_REVIEW) && current == UI_REVIEW) {
        config.review_pending = false;
        scb_ui_show(UI_REVIEW);
    }
    if(current == UI_BOARD_SETUP && !config.reconnecting && (state_flag("$.active") ||
       (position.starting && ui_json_int(&bridge, bridge.state, "$.game_id", 0)>0))) {
        position.starting=false;
        scb_ui_show(UI_GAME);
    }
    if(config.ending && service_online() && !state_flag("$.active")) {
        config.ending = false;
        config.history_offset = 0;
        scb_ui_show(UI_HISTORY);
        request_history();
    }
    uint32_t now = lv_tick_get();
    if(last_changes || (uint32_t)(now - last_live_refresh) >= 200) {
        refresh_live();
        last_live_refresh = now;
    }
}
const char *scb_ui_screen_name(UiScreen screen) { return screen_names[screen]; }
void scb_ui_write_hotspots(FILE *out) {
    fputc('[', out);
    bool first = true;
    for(unsigned i = 0; i < hit_count; ++i) {
        Hit *hit = &hits[i];
        if(!hit->target) continue;
        lv_area_t a;
        lv_obj_get_coords(hit->obj, &a);
        if(!first) fputc(',', out);
        first = false;
        fprintf(out, "{\"id\":\"%s\",\"target\":\"%s\",\"x\":%d,\"y\":%d,\"w\":%d,\"h\":%d,\"disabled\":%s}",
                hit->id, hit->target, (int)a.x1, (int)a.y1, (int)(a.x2-a.x1+1), (int)(a.y2-a.y1+1),
                lv_obj_has_state(hit->obj, LV_STATE_DISABLED) ? "true" : "false");
    }
    fputc(']', out);
}
static bool press(const char *id) {
    for(unsigned i = 0; i < hit_count; ++i) {
        if(!strcmp(hits[i].id, id)) {
            lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
            return true;
        }
    }
    fprintf(stderr, "Missing UI action: %s\n", id);
    return false;
}
static bool label_bounds(lv_obj_t *parent) {
    lv_area_t bounds;
    lv_obj_get_coords(parent, &bounds);
    for(uint32_t i = 0; i < lv_obj_get_child_count(parent); ++i) {
        lv_obj_t *child = lv_obj_get_child(parent, i);
        if(lv_obj_check_type(child, &lv_label_class) && lv_label_get_text(child)[0]) {
            lv_area_t a;
            lv_obj_get_coords(child, &a);
            if(a.x1 < bounds.x1 || a.x2 > bounds.x2 ||
               (!lv_obj_has_flag(parent, LV_OBJ_FLAG_SCROLLABLE) && (a.y1 < bounds.y1 || a.y2 > bounds.y2))) {
                fprintf(stderr, "Text outside parent: %s\n", lv_label_get_text(child));
                return false;
            }
        }
        if(!label_bounds(child)) return false;
    }
    return true;
}
bool scb_ui_smoke_test(void) {
    /* The host supplies an isolated temporary database for this test. */
    if(!data_ok || player_count || selected.id) return false;
    if(!press("diagnostics") || current != UI_BOARD_TEST || !press("sensor-test") || current != UI_DIAGNOSTICS || config.diagnostic_rotation != 3) return false;
    const int corners[4][4] = {{56,63,0,7}, {56,63,0,7}, {56,63,0,7}, {56,63,0,7}};
    for(int turn = 0; turn < 4; ++turn) {
        int rotation = config.diagnostic_rotation;
        bool seen[64] = {false};
        for(int row = 0; row < 8; ++row) for(int col = 0; col < 8; ++col) {
            int square = diagnostic_square(row, col, rotation);
            if(square < 0 || square >= 64 || seen[square]) return false;
            seen[square] = true;
            if(lv_obj_get_x(sensor_tiles[square]) != 112+col*62 ||
               lv_obj_get_y(sensor_tiles[square]) != 400+row*62) return false;
        }
        if(diagnostic_square(0,0,rotation) != corners[rotation][0] ||
           diagnostic_square(0,7,rotation) != corners[rotation][1] ||
           diagnostic_square(7,0,rotation) != corners[rotation][2] ||
           diagnostic_square(7,7,rotation) != corners[rotation][3]) return false;
        /* 点击旋转后的左上格，仍须选中其真正逻辑坐标。 */
        lv_obj_send_event(sensor_tiles[corners[rotation][0]], LV_EVENT_CLICKED, NULL);
        if(config.selected_square != corners[rotation][0] || !label_bounds(root())) return false;
        if(!press("rotate-board")) return false;
    }
    if(config.diagnostic_rotation != 3 || !press("back") || current != UI_BOARD_TEST || !press("back") || current != UI_HOME) return false;
    if(!press("new-game") || current != UI_SETUP) return false;
    if(!press("mode-computer") || config.mode != 1) return false;
    unsigned guidance_count = 0;
    for(unsigned i = 0; i < hit_count; ++i) if(hits[i].action == A_GUIDANCE) {
        if(hits[i].value != 2) return false;
        ++guidance_count;
    }
    if(guidance_count != 1 || config.human_guidance || config.automated_movement) return false;
    if(!press("setup-automated-movement") || !config.automated_movement || config.human_guidance) return false;
    if(!press("setup-guidance-human") || !config.human_guidance || !press("side-black") || !config.human_guidance) return false;
    lv_refr_now(NULL);
    if(!config.automated_movement || !label_bounds(root()) || !press("side-white") || !press("setup-guidance-human") || config.human_guidance) return false;
    if(!press("setup-automated-movement") || config.automated_movement) return false;
    if(!press("mode-pvp") || config.guidance[0] || config.guidance[1]) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action == A_AUTOMATED_MOVEMENT) return false;
    if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
    if(!press("setup-guidance-black") || !config.guidance[0] || !config.guidance[1]) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("setup-guidance") || config.guidance[0] || !config.guidance[1]) return false;
    if(!press("setup-guidance-black") || config.guidance[0] || config.guidance[1] || !press("mode-computer")) return false;
    if(!press("clock-five") || config.minutes != 5) return false;
    if(!press("choose-white") || current != UI_PROFILES) return false;
    if(!press("create-player") || !name_input) return false;
    lv_textarea_set_text(name_input, "   ");
    if(!press("save-player") || current != UI_PLAYER_EDITOR || !lv_label_get_text(form_error)[0]) return false;
    lv_textarea_set_text(name_input, "UI test player");
    if(!press("save-player") || current != UI_PROFILES || strcmp(selected.name, "UI test player")) return false;
    int64_t id = selected.id;
    if(!press("rename-player") || !name_input) return false;
    lv_textarea_set_text(name_input, "Renamed test player");
    if(!press("save-player") || strcmp(selected.name, "Renamed test player")) return false;
    char path[sizeof(database_path)];
    snprintf(path, sizeof(path), "%s", database_path);
    scb_ui_shutdown();
    scb_ui_init(path);
    if(selected.id != id || strcmp(selected.name, "Renamed test player")) return false;
    if(!press("players") || !press("delete-player") || !press("cancel-delete") || player_count != 1) return false;
    if(!press("delete-player") || !press("confirm-delete") || selected.id || player_count) return false;
    for(int i = 0; i < 6; ++i) {
        char name[25];
        snprintf(name, sizeof(name), "Long player name %07d", i);
        if(!player_store_create(&store, name)) return false;
    }
    scb_ui_show(UI_PROFILES);
    if(row_count != 4 || !press("next-players") || page_offset != 4 || row_count != 2) return false;
    if(!press("select-player") || selected.id != rows[0].id) return false;
    if(!press("previous-players") || page_offset) return false;
    if(!press("delete-player")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("cancel-delete")) return false;
    for(int i = 0; i < UI_SCREEN_COUNT; ++i) {
        scb_ui_show((UiScreen)i);
        lv_refr_now(NULL);
        if(!label_bounds(root())) return false;
        for(unsigned j = 0; j < hit_count; ++j) {
            lv_area_t a;
            lv_obj_get_coords(hits[j].obj, &a);
            if(a.x1 < 0 || a.y1 < 0 || a.x2 >= 720 || a.y2 >= 1280) return false;
        }
        if(scb_ui_quit_requested() || !press("quit-game") || !scb_ui_quit_requested()) return false;
        quit_requested = false;
    }
    scb_ui_show(UI_SETUP);
    if(!press("mode-coach") || config.coach[0] != -1 || config.coach[1] != -1) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action == A_AUTOMATED_MOVEMENT) return false;
    if(!press("prepare") || current != UI_SETUP || !strstr(lv_label_get_text(status_label), "each choose")) return false;
    if(!press("coach-white-on") || !press("coach-black-off") || config.coach[0] != 1 || config.coach[1] != 0) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 仅在隔离测试里注入长名字、长说明和占用，检查有数据时的版式。 */
    bridge.connected = true;
    bridge.last_state = lv_tick_get();
    snprintf(bridge.state, sizeof(bridge.state), "{\"active\":true,\"board_connected\":true,\"board_known\":true,\"board\":\"FFFF00000000FFFF\",\"expected_board\":\"FFFF00000000FFFF\",\"guidance\":true,\"white\":\"Long player name 12345678\",\"black\":\"Another long player name\",\"fen\":\"8/8/8/8/8/8/8/8 w - - 0 1\",\"computer_move\":\"b7a8q\",\"computer_action\":{\"move\":\"b7a8q\",\"replacement\":\"queen\",\"steps\":[\"Remove the opponent's piece from a8.\",\"Move your piece from b7 to a8.\",\"Replace the pawn on a8 with a queen of the same color.\",\"Confirm the replacement below after placing it.\"]}}");
    const UiScreen populated[] = {UI_GAME, UI_DIAGNOSTICS, UI_INSTRUCTIONS};
    for(unsigned i = 0; i < sizeof(populated)/sizeof(populated[0]); ++i) {
        scb_ui_show(populated[i]);
        lv_refr_now(NULL);
        if(!label_bounds(root())) return false;
    }
    /* 对局恢复指引必须保留坐标；长列表在状态卡片内滚动，不能被截成省略号。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"restore\":true,\"board_connected\":true,\"board_known\":true,\"message\":\"Illegal move. Restore the last accepted position.\",\"board_correction\":{\"text\":\"b7: missing piece - place a piece on b7.\\nc6: unexpected piece - remove the piece from c6.\"}}");
    bridge.last_state=lv_tick_get();
    scb_ui_show(UI_GAME);
    lv_refr_now(NULL);
    if(!strstr(lv_label_get_text(status_label),"b7: missing piece") ||
       !strstr(lv_label_get_text(status_label),"c6: unexpected piece") ||
       lv_label_get_long_mode(status_label)!=LV_LABEL_LONG_WRAP ||
       !lv_obj_has_flag(lv_obj_get_parent(status_label),LV_OBJ_FLAG_SCROLLABLE) || !label_bounds(root())) return false;
    /* Diagnostic page guards and logical board corners, software fixture only. */
    scb_ui_show(UI_LED_TEST);
    for(int i=0; i<3; ++i) if(!lv_obj_has_state(led_entry[i], LV_STATE_DISABLED)) return false;
    snprintf(bridge.state, sizeof(bridge.state), "{\"board_connected\":true,\"led_diagnostics\":{\"owned\":false}}");
    bridge.last_state = lv_tick_get();
    scb_ui_show(UI_LED_MANUAL);
    for(int row=0; row<8; ++row) for(int col=0; col<8; ++col) {
        int index=diagnostic_square(row,col,config.diagnostic_rotation);
        if(lv_obj_get_x(led_tiles[index]) != 112+col*62 || lv_obj_get_y(led_tiles[index]) != 400+row*62) return false;
        char square[3]={(char)('a'+col),(char)('8'-row),0};
        if(strcmp(lv_label_get_text(lv_obj_get_child(led_tiles[index],0)), square)) return false;
    }
    scb_ui_show(UI_LED_TEST);
    for(int i=0; i<3; ++i) if(lv_obj_has_state(led_entry[i], LV_STATE_DISABLED)) return false;
    if(!press("back") || current != UI_BOARD_TEST || !press("back") || current != UI_HOME) return false;
    /* Custom editor and sensing must share all 64 screen positions and click mappings. */
    position_load("8/8/8/8/8/8/8/8 w - - 0 1");
    scb_ui_show(UI_CUSTOM_EDITOR);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(custom_tiles[q])!=128+col*58 || lv_obj_get_y(custom_tiles[q])!=396+row*58) return false;
        position.piece=5;
        lv_obj_send_event(custom_tiles[q],LV_EVENT_CLICKED,NULL);
        if(position.cells[index]!='P') return false;
        if(lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=128+col*58 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=396+row*58) return false;
        position.piece=12;
        lv_obj_send_event(custom_tiles[q],LV_EVENT_CLICKED,NULL);
        if(position.cells[index]!='.') return false;
    }
    /* Draft e2 expected, but sensed a1: both missing and unexpected squares get borders. */
    position.cells[52]='P'; position_build();
    bridge.connected=true; bridge.last_state=lv_tick_get();
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\",\"expected_board\":\"0000000000000001\"}");
    scb_ui_show(UI_CUSTOM_EDITOR);
    for(int q=0;q<64;++q)
        if(lv_obj_get_style_border_width(custom_tiles[q],0)!=((q==0 || q==12) ? 3:0)) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000001000\"}");
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    if(!strstr(lv_label_get_text(status_label),"matches the target")) return false;
    const char *unavailable[]={
        "{\"board_connected\":false,\"board_known\":true,\"board\":\"0000000000000000\"}",
        "{\"board_connected\":true,\"board_known\":false,\"board\":\"0000000000000000\"}",
        "{\"board_connected\":true,\"board_known\":true,\"board\":\"invalid\"}"};
    for(unsigned i=0;i<sizeof(unavailable)/sizeof(unavailable[0]);++i) {
        snprintf(bridge.state,sizeof(bridge.state),"%s",unavailable[i]); refresh_live();
        if(!strstr(lv_label_get_text(status_label),"unavailable")) return false;
        for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    }
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000000\"}");
    refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[12],0)!=3) return false;
    bridge.last_state=lv_tick_get()-3000; refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[12],0) || !strstr(lv_label_get_text(status_label),"unavailable")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 后续摆棋页也必须复用同一映射和红框，而不只是编辑页。 */
    position.custom=true;
    bridge.last_state=lv_tick_get();
    scb_ui_show(UI_BOARD_SETUP);
    if(setup_expected!=(UINT64_C(1)<<12)) return false;
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(setup_tiles[q])!=144+col*54 || lv_obj_get_y(setup_tiles[q])!=390+row*54 ||
           lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=144+col*54 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=390+row*54) return false;
        if(lv_obj_get_style_border_width(setup_tiles[q],0)!=(q==12 ? 3:0)) return false;
    }
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\"}");
    refresh_live();
    for(int q=0;q<64;++q)
        if(lv_obj_get_style_border_width(setup_tiles[q],0)!=((q==0 || q==12) ? 3:0)) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000001000\"}");
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    /* 断线和过期的旧占用均不得继续显示红框。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":false,\"board_known\":false}"); refresh_live();
    if(!strstr(lv_label_get_text(status_label),"unavailable")) return false;
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    /* 重连时比较最后接受的局面，不误用仍在编辑的草稿。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\",\"fen\":\"8/8/8/8/8/8/8/K7 w - - 0 1\"}");
    scb_ui_show(UI_BOARD_SETUP);
    if(setup_expected!=1 || !config.reconnecting) return false;
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 历史回放也使用传感器页映射，但绝不操作实物或修改历史。 */
    scb_ui_show(UI_REVIEW);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=64+col*74 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=330+row*74) return false;
    }
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    puts("PASS: custom editor/sensor alignment, all 64 clicks, live draft mismatch borders and unavailable data.");
    puts("PASS: SQLite player creation, validation, rename, reopen, selection, delete confirmation and page bounds.");
    return true;
}

/* Full native-widget exercise against a separately started, isolated test service. */
static bool wait_json(const char *document, const char *path, const char *expected) {
    uint32_t started = lv_tick_get();
    while((uint32_t)(lv_tick_get() - started) < 8000) {
        scb_ui_tick();
        lv_timer_handler();
        char value[128];
        if(ui_json_text(&bridge, document, path, value, sizeof(value)) && !strcmp(value, expected)) return true;
        struct timespec delay = {0, 5000000};
        nanosleep(&delay, NULL);
    }
    fprintf(stderr, "Service UI test timed out: %s=%s. Reply: %s\nState: %s\n", path, expected, document, bridge.state);
    return false;
}
bool scb_ui_service_test(void) {
    if(!wait_json(bridge.state, "$.type", "state")) return false;
    if(!press("players") || !press("create-player")) return false;
    lv_textarea_set_text(name_input, "Alpha integration");
    if(!press("save-player") || !press("create-player")) return false;
    lv_textarea_set_text(name_input, "Beta integration");
    if(!press("save-player") || !press("use-player")) return false;
    if(!press("choose-black") || !press("select-player") || !press("use-player")) return false;
    if(!press("clock-none") || !press("prepare") || current != UI_BOARD_SETUP) return false;
    if(!wait_json(bridge.state, "$.ports[0].description", "Configured board port")) return false;
    if(!press("connect-board") || !wait_json(bridge.state, "$.board_known", "1")) return false;
    /* A periodic scan may still be completing, so wait before requesting the check. */
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position")) return false;
    if(!wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game")) return false;
    if(!wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
    if(!wait_json(bridge.state, "$.last_move", "e2e4")) return false;
    char accepted_fen[128];
    if(!ui_json_text(&bridge, bridge.state, "$.fen", accepted_fen, sizeof(accepted_fen))) return false;
    if(!press("view-position") || !wait_json(bridge.review, "$.move", "e2e4")) return false;
    if(!press("back") || current != UI_GAME) return false;
    if(!press("pause") || !wait_json(bridge.state, "$.paused", "1")) return false;
    /* 棋盘测试复用串口；进入、扫描和返回不更改已接受的对局。 */
    if(!press("back") || !press("diagnostics") || !press("sensor-test") || current != UI_DIAGNOSTICS) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("scan-board")) return false;
    if(!wait_json(bridge.state, "$.scan_timing.frame_us", "10000")) return false;
    if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[28], 0)), "O")) return false;
    if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[12], 0)), "")) return false;
    for(int i = 0; i < 4; ++i) {
        if(!press("rotate-board") || !state_flag("$.active") || !state_flag("$.paused")) return false;
        if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[28], 0)), "O") ||
           strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[12], 0)), "")) return false;
    }
    if(config.diagnostic_rotation != 3) return false;
    if(!press("back") || !press("back") || !press("continue-game") || current != UI_GAME || !state_flag("$.paused")) return false;
    /* Black is now to move. White's independent preference must not affect it. */
    if(!press("game-guidance") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance")) return false;
    if(!press("game-guidance") || !wait_json(bridge.state, "$.guidance_white", "0")) return false;
    if(!press("game-guidance-black") || !wait_json(bridge.state, "$.guidance", "1")) return false;
    if(!state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
    if(!press("game-guidance-black") || !wait_json(bridge.state, "$.guidance", "0")) return false;
    /* 已开始的对局仍可通过连接入口断开并重新连接，不重置时钟。 */
    if(!press("game-connection") || current != UI_BOARD_SETUP || !config.reconnecting) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("connect-board")) return false;
    if(!wait_json(bridge.state, "$.board_connected", "0") || !wait_json(bridge.state, "$.usb_busy", "0")) return false;
    if(!press("connect-board") || !wait_json(bridge.state, "$.board_known", "1")) return false;
    if(!press("return-game") || current != UI_GAME || !state_flag("$.paused")) return false;
    /* Reconnection is not fault recovery: reset must be explicitly verified. */
    if(!press("back") || !press("diagnostics") || !press("sensor-test")) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("reset-fault")) return false;
    if(!wait_json(bridge.state, "$.fault", "") || !state_flag("$.paused")) return false;
    if(!press("sensor-game") || current != UI_GAME) return false;
    if(!press("pause") || !wait_json(bridge.state, "$.paused", "0")) return false;
    if(!press("end") || !press("cancel-end") || !state_flag("$.active")) return false;
    if(!press("end") || !press("confirm-end")) return false;
    if(!wait_json(bridge.history, "$.total", "1") || current != UI_HISTORY) return false;
    if(!press("review-game") || !wait_json(bridge.review, "$.total", "1")) return false;
    if(!press("next-move") || !wait_json(bridge.review, "$.move", "e2e4")) return false;
    if(!press("previous-move") || !wait_json(bridge.review, "$.ply", "0")) return false;
    if(!press("back") || current != UI_HISTORY || !press("back") || current != UI_HOME) return false;
    /* Exercise the real diagnostic socket path after ending the test game. */
    if(!press("diagnostics") || !press("led-test") || current != UI_LED_TEST) return false;
    if(!press("led-manual") || !wait_json(bridge.state, "$.led_diagnostics.known", "1") || current != UI_LED_MANUAL) return false;
    for(unsigned i=0; i<hit_count; ++i) if(hits[i].action == A_LED_COLOR && hits[i].value == 1)
        lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
    if(led_color_choice != 1) return false;
    lv_obj_send_event(led_tiles[28], LV_EVENT_CLICKED, NULL);
    if(!wait_json(bridge.state, "$.led_diagnostics.active_leds", "1")) return false;
    char pixels[80];
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.pixels", pixels, sizeof(pixels));
    if(strlen(pixels)!=64 || pixels[28]!='G') return false;
    if(!press("led-clear") || !wait_json(bridge.state, "$.led_diagnostics.active_leds", "0")) return false;
    if(!press("back") || !wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST || !press("led-auto")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle") || !press("led-start")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.running", "1") || !press("led-pause")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.paused", "1") || !press("led-resume")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.paused", "0") || !press("led-stop")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle") || !press("back")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST || !press("led-current")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle")) return false;
    for(unsigned i=0; i<hit_count; ++i) if(hits[i].action == A_LED_PATTERN && hits[i].value == 0)
        lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
    if(!wait_json(bridge.state, "$.led_diagnostics.active_leds", "64")) return false;
    if(!press("led-stop") || !wait_json(bridge.state, "$.led_diagnostics.phase", "idle")) return false;
    if(!press("back") || !wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST) return false;
    /* Verify PvC setup serialization for both selected human colors, without
     * starting another game or asking the emulator to impersonate gameplay. */
    if(!press("back") || !press("back") || !press("new-game") || !press("mode-computer")) return false;
    if(!press("setup-automated-movement") || !config.automated_movement) return false;
    if(!press("setup-guidance-human") || !press("side-black") || !config.human_guidance || !press("prepare")) return false;
    if(!wait_json(bridge.state, "$.mode", "pvc") || !wait_json(bridge.state, "$.human", "b") ||
       !wait_json(bridge.state, "$.guidance_human", "1") || state_flag("$.guidance_white")) return false;
    if(!state_flag("$.automated_movement") || state_flag("$.automated_movement_ready")) return false;
    if(!press("back") || !press("side-white") || !config.human_guidance || !press("prepare")) return false;
    if(!wait_json(bridge.state, "$.human", "w") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance_black")) return false;
    if(!press("back") || !press("setup-guidance-human") || !press("prepare") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
    /* The PTY still reports the accepted e2e4 board. Reuse that actual saved
     * position as a Custom game, with Black human to move, to exercise the
     * real Human Guidance runtime control without a computer search. */
    if(!press("back") || !press("side-black") || !press("position-custom") || !press("custom-fen")) return false;
    lv_textarea_set_text(name_input, accepted_fen);
    if(!press("fen-apply") || !wait_json(bridge.position, "$.valid", "1") ||
       current != UI_CUSTOM_EDITOR || !press("custom-continue")) return false;
    uint32_t settings_started = lv_tick_get();
    while(current != UI_SETUP && lv_tick_get() - settings_started < 3000) {
        scb_ui_tick(); struct timespec delay = {0, 5000000}; nanosleep(&delay, NULL);
    }
    if(current != UI_SETUP || !press("prepare") || !wait_json(bridge.state, "$.human", "b") ||
       !wait_json(bridge.state, "$.initial_fen", accepted_fen)) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position") ||
       !wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game") ||
       !wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
    if(!state_flag("$.automated_movement") || state_flag("$.automated_movement_ready") || !automation_setting ||
       !strstr(lv_label_get_text(automation_notice), "Not ready")) return false;
    if(!press("game-automated-movement") || !wait_json(bridge.state, "$.automated_movement", "0") ||
       state_flag("$.guidance_human")) return false;
    if(!press("game-automated-movement") || !wait_json(bridge.state, "$.automated_movement", "1") ||
       state_flag("$.guidance_human") || state_flag("$.automated_movement_ready")) return false;
    if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "1") ||
       !state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
    if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("end") || !press("confirm-end") ||
       !wait_json(bridge.history, "$.total", "2")) return false;
    puts("PASS: per-player PvP runtime controls and PvC human-side setup settings synchronize with the real backend.");
    puts("PASS: native LED navigation, manual selection, auto controls, capped full load and acknowledged exit (emulated MCU only).");
    puts("PASS: native UI -> Unix socket -> real rules/SQLite -> emulated serial -> accepted move -> saved replay.");
    return true;
}

/* Full native custom-position workflow, only launched with an explicit temporary
 * database/socket and a PTY emulator by custom_position_ui_tests.py. */
static bool press_action(Action action, int64_t value) {
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==action && hits[i].value==value) {
        lv_obj_send_event(hits[i].obj,LV_EVENT_CLICKED,NULL);
        return true;
    }
    return false;
}
static bool feedback_test_stage(const char *value) {
    const char *path=getenv("SCB_UI_FEEDBACK_MARKER");
    if(!path) return false;
    FILE *file=fopen(path,"w");
    if(!file) return false;
    fputs(value,file);
    return fclose(file)==0;
}
static bool wait_preset_ui(int dialog, bool library) {
    uint32_t began=lv_tick_get();
    while(lv_tick_get()-began<5000) {
        scb_ui_tick();lv_timer_handler();
        if(position.preset_dialog==dialog && !position.preset_pending &&
           (!library || (current==UI_POSITION_PRESETS && !position.preset_loading &&
             ui_json_int(&bridge,bridge.presets,"$.request_id",-1)==(int64_t)position.preset_request_id &&
             ui_json_int(&bridge,bridge.presets,"$.success",0)))) {
            lv_refr_now(NULL);
            return label_bounds(root());
        }
        struct timespec delay={0,5000000};nanosleep(&delay,NULL);
    }
    fprintf(stderr,"Preset UI timeout: dialog=%d state=%s\n",position.preset_dialog,bridge.presets);
    return false;
}
bool scb_ui_custom_service_test(void) {
    if(!wait_json(bridge.state,"$.type","state") || position.custom || !press("new-game")) return false;
    if(!press("position-custom") || current!=UI_CUSTOM_EDITOR || !press("custom-presets")) return false;
    if(!wait_json(bridge.presets,"$.section","builtin") || !press_action(A_PRESET_LOAD,1) || current!=UI_CUSTOM_EDITOR) return false;
    const char *knight="K6k/8/8/8/8/8/P7/6N1 w - - 0 1";
    if(strcmp(position.fen,knight)) return false;
    // Save before connecting the PTY board: neither occupancy nor a game is needed.
    if(state_flag("$.board_connected") || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Saved Knight");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || current!=UI_CUSTOM_EDITOR ||
       !strstr(position.message,"Preset saved") || state_flag("$.board_connected")) return false;
    if(!press("custom-presets") || !wait_preset_ui(0,true)) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_PRESET_RENAME || hits[i].action==A_PRESET_DELETE) return false;
    if(!press("presets-user") || !wait_preset_ui(0,true) || ui_json_int(&bridge,bridge.presets,"$.total",0)!=1) return false;
    if(!press_action(A_PRESET_RENAME,0) || !wait_preset_ui(2,false)) return false;
    lv_textarea_set_text(name_input,"Renamed Knight");
    if(!press("preset-submit") || !wait_preset_ui(0,true)) return false;
    if(!press_action(A_PRESET_DELETE,0) || !wait_preset_ui(3,false) || !press("preset-cancel")) return false;
    if(!press_action(A_PRESET_LOAD,0) || strcmp(position.fen,knight)) return false;
    // Editing a loaded preset and Save as Preset always creates a new entry.
    if(!press("custom-black") || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Black Practice");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || !press("custom-presets") || !wait_preset_ui(0,true)) return false;
    if(ui_json_int(&bridge,bridge.presets,"$.total",0)!=2 || !press_action(A_PRESET_DELETE,1) || !wait_preset_ui(3,false)) return false;
    if(!press("preset-submit") || !wait_preset_ui(0,true) || ui_json_int(&bridge,bridge.presets,"$.total",0)!=1) return false;
    if(!press_action(A_PRESET_LOAD,0) || strcmp(position.fen,knight)) return false;
    char port[512];
    if(!getenv("SCB_SERIAL_PORT") || !ui_json_quote(&bridge,getenv("SCB_SERIAL_PORT"),port,sizeof(port)) ||
       !command("{\"cmd\":\"connect\",\"port\":%s}",port) || !wait_json(bridge.state,"$.board_known","1") ||
       !wait_json(bridge.state,"$.usb_busy","0")) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    /* 从 PTY MCU 经后台/socket 注入变化，验证真实刷新会点亮和清除红框。 */
    char baseline[20], mismatch[20];
    if(!ui_json_text(&bridge,bridge.state,"$.board",baseline,sizeof(baseline))) return false;
    snprintf(mismatch,sizeof(mismatch),"%016" PRIX64,(uint64_t)(strtoull(baseline,NULL,16)^UINT64_C(1)));
    if(!feedback_test_stage("mismatch") || !wait_json(bridge.state,"$.board",mismatch)) return false;
    refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[0],0)!=3) return false;
    if(!feedback_test_stage("restore") || !wait_json(bridge.state,"$.board",baseline)) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    if(!press_action(A_CUSTOM_PIECE,1) || !press_action(A_CUSTOM_SQUARE,56) ||
       lv_obj_get_style_border_width(custom_tiles[0],0)!=3) return false;
    if(!press_action(A_CUSTOM_PIECE,12) || !press_action(A_CUSTOM_SQUARE,56) ||
       lv_obj_get_style_border_width(custom_tiles[0],0) || strcmp(position.fen,knight)) return false;
    // Clear, place, replace, erase and restore through actual native widgets.
    if(!press("custom-clear")) return false;
    const int cells[]={0,48,62,7}, choices[]={0,5,4,6};
    for(int i=0;i<4;++i)
        if(!press_action(A_CUSTOM_PIECE,choices[i]) || !press_action(A_CUSTOM_SQUARE,cells[i])) return false;
    if(strcmp(position.fen,knight)) return false;
    if(!press_action(A_CUSTOM_PIECE,1) || !press_action(A_CUSTOM_SQUARE,62) || position.cells[62]!='Q') return false;
    if(!press_action(A_CUSTOM_PIECE,12) || !press_action(A_CUSTOM_SQUARE,62) || position.cells[62]!='.') return false;
    if(!press_action(A_CUSTOM_PIECE,4) || !press_action(A_CUSTOM_SQUARE,62) || strcmp(position.fen,knight)) return false;
    if(!press("custom-black") || position.side!='b' || !press("custom-white")) return false;
    if(!press("custom-advanced") || !press("advanced-apply") || strcmp(position.fen,knight)) return false;
    if(!press("custom-fen")) return false;
    lv_textarea_set_text(name_input,"invalid FEN");
    if(!press("fen-apply") || !wait_json(bridge.position,"$.valid","0") || current!=UI_FEN_IMPORT || strcmp(position.fen,knight)) return false;
    lv_textarea_set_text(name_input,knight);
    if(!press("fen-apply") || !wait_json(bridge.position,"$.valid","1")) return false;
    scb_ui_tick();
    if(current!=UI_CUSTOM_EDITOR || !position.valid || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Imported Practice");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Renamed Knight");
    if(!press("preset-submit") || !wait_json(bridge.presets,"$.success","0") || position.preset_dialog!=1) return false;
    if(!strstr(lv_label_get_text(position.preset_error),"already exists") || !press("preset-cancel")) return false;
    if(!press("custom-continue")) return false;
    // wait_json may find the previous valid reply; wait for the actual route.
    uint32_t began=lv_tick_get();
    while(current!=UI_SETUP && lv_tick_get()-began<3000) { scb_ui_tick(); struct timespec d={0,5000000}; nanosleep(&d,NULL); }
    if(current!=UI_SETUP || !press("choose-white") || !press_action(A_SELECT,1) || !press("use-player")) return false;
    if(!press("choose-black") || !press_action(A_SELECT,2) || !press("use-player") || !press("clock-five")) return false;
    if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
    if(!press("prepare") || current!=UI_BOARD_SETUP || !wait_json(bridge.state,"$.starting_position","custom")) return false;
    if(!wait_json(bridge.state,"$.guidance_white","1") || state_flag("$.guidance_black")) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    if(!press("required-pieces") || current!=UI_REQUIRED_PIECES || !press("pieces-next") || !press("back")) return false;
    if(!wait_json(bridge.state,"$.board_known","1") || !wait_json(bridge.state,"$.usb_busy","0")) return false;
    if(!press("check-position") || !wait_json(bridge.state,"$.ready","1") || !press("verify-pieces") || !press("start-game")) return false;
    if(!wait_json(bridge.state,"$.last_move","g1f3") || current!=UI_GAME) return false;
    if(!press("end") || !press("confirm-end") || !wait_json(bridge.history,"$.total","1")) return false;
    if(!press("review-game") || !wait_json(bridge.review,"$.fen",knight)) return false;
    if(!press("next-move") || !wait_json(bridge.review,"$.move","g1f3")) return false;
    puts("PASS: native Custom Mode preset/edit/FEN/advanced -> physical occupancy fixture -> real rules/SQLite -> saved custom replay (PTY only).");
    return true;
}
````

## S55 — pi5/ui/src/scb_ui.h

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–31**. SHA-256: `d54bf0188d03688dce1a1365dd430540cd032c5d8357184c5668853d852f9335`.

````c
#ifndef SCB_TOUCH_UI_H
#define SCB_TOUCH_UI_H
#include "lvgl.h"
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#define SCB_UI_WIDTH 720
#define SCB_UI_HEIGHT 1280
typedef enum {
    UI_HOME, UI_SETUP, UI_PROFILES, UI_HISTORY,
    UI_PLAYER_EDITOR, UI_BOARD_SETUP, UI_GAME, UI_REVIEW, UI_MOVE_EDITOR, UI_DIAGNOSTICS, UI_INSTRUCTIONS, UI_COACHING,
    UI_BOARD_TEST, UI_LED_TEST, UI_LED_AUTO, UI_LED_MANUAL, UI_LED_CURRENT, UI_CUSTOM_EDITOR, UI_POSITION_PRESETS, UI_FEN_IMPORT, UI_POSITION_ADVANCED, UI_REQUIRED_PIECES, UI_SCREEN_COUNT
} UiScreen;

void scb_ui_init(const char *database_path);
void scb_ui_shutdown(void);
bool scb_ui_quit_requested(void);
void scb_ui_show(UiScreen screen);
void scb_ui_text_input(const char *value);
void scb_ui_backspace(void);
void scb_ui_submit(void);
void scb_ui_tick(void);
void scb_ui_write_hotspots(FILE *output);
bool scb_ui_smoke_test(void);
bool scb_ui_service_test(void);
bool scb_ui_custom_service_test(void);
const char *scb_ui_screen_name(UiScreen screen);
void scb_ui_preview_setup(int mode);
void scb_ui_preview_feedback(UiScreen screen, int state);
#endif
````

## S56 — pi5/ui/src/main.c

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–294**. SHA-256: `515bfffee53cc27b16d87c0f9134d6116744f788e60200398af34d6f69112877`.

Definitions (original line numbers): `cleanup` L21; `tick_ms` L33; `flush_pixels` L38; `save_ppm` L47; `read_pointer` L63; `handle_pointer_event` L68; `has_label` L90; `test_pointer_click` L97; `test_window_input` L131; `run_window` L155; `main` L218.

````c
/* Pi 5 display host: native LVGL rendering, persistent players and SDL input. */
#include "scb_ui.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
#ifndef SCB_UI_HEADLESS
#define SDL_MAIN_HANDLED
#include <SDL.h>
#endif

static uint32_t framebuffer[SCB_UI_WIDTH * SCB_UI_HEIGHT];
static uint32_t draw_buffer[SCB_UI_WIDTH * SCB_UI_HEIGHT];
static lv_display_t *display;
static bool pixels_dirty;
static char temporary_directory[] = "/tmp/scb-ui-XXXXXX";
static bool temporary_database;
static void cleanup(void) {
    scb_ui_shutdown();
    if(temporary_database) {
        const char *files[] = {"players.sqlite3", "players.sqlite3-journal", "players.sqlite3-wal", "players.sqlite3-shm"};
        for(unsigned i = 0; i < sizeof(files) / sizeof(files[0]); ++i) {
            char path[4096];
            snprintf(path, sizeof(path), "%s/%s", temporary_directory, files[i]);
            unlink(path);
        }
        rmdir(temporary_directory);
    }
}
static uint32_t tick_ms(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (uint32_t)((uint64_t)now.tv_sec * 1000 + now.tv_nsec / 1000000);
}
static void flush_pixels(lv_display_t *d, const lv_area_t *area, uint8_t *pixels) {
    /* LVGL 画好后复制到像素画布，稍后由 SDL 显示到窗口。 */
    int width = area->x2 - area->x1 + 1;
    for(int y = area->y1; y <= area->y2; ++y)
        memcpy(framebuffer + y * SCB_UI_WIDTH + area->x1,
               pixels + (y - area->y1) * width * 4, (size_t)width * 4);
    pixels_dirty = true;
    lv_display_flush_ready(d);
}
static bool save_ppm(const char *path) {
    lv_refr_now(display);
    FILE *f = fopen(path, "wb");
    if(!f) { perror(path); return false; }
    fprintf(f, "P6\n%d %d\n255\n", SCB_UI_WIDTH, SCB_UI_HEIGHT);
    for(size_t i = 0; i < SCB_UI_WIDTH * SCB_UI_HEIGHT; ++i) {
        uint32_t p = framebuffer[i];
        const unsigned char rgb[] = {(p >> 16) & 255, (p >> 8) & 255, p & 255};
        if(fwrite(rgb, 1, 3, f) != 3) { fclose(f); return false; }
    }
    return fclose(f) == 0;
}

#ifndef SCB_UI_HEADLESS
static bool pressed;
static int pointer_x, pointer_y;
static void read_pointer(lv_indev_t *input, lv_indev_data_t *data) {
    (void)input;
    data->point.x = pointer_x; data->point.y = pointer_y;
    data->state = pressed ? LV_INDEV_STATE_PRESSED : LV_INDEV_STATE_RELEASED;
}
static void handle_pointer_event(lv_indev_t *input, const SDL_Event *event) {
    /* 把鼠标或触摸转换成 LVGL 的坐标、按下和松开状态。 */
    if(event->type == SDL_MOUSEMOTION) {
        /* SDL_RenderSetLogicalSize already maps mouse events to UI coordinates. */
        pointer_x = event->motion.x;
        pointer_y = event->motion.y;
    } else if(event->type == SDL_MOUSEBUTTONDOWN || event->type == SDL_MOUSEBUTTONUP) {
        if(event->button.button != SDL_BUTTON_LEFT) return;
        pointer_x = event->button.x;
        pointer_y = event->button.y;
        pressed = event->type == SDL_MOUSEBUTTONDOWN;
    } else if(event->type == SDL_FINGERDOWN || event->type == SDL_FINGERMOTION || event->type == SDL_FINGERUP) {
        /* Touch events are already normalized to the logical viewport by SDL. */
        pointer_x = (int)(event->tfinger.x * (SCB_UI_WIDTH - 1));
        pointer_y = (int)(event->tfinger.y * (SCB_UI_HEIGHT - 1));
        pressed = event->type != SDL_FINGERUP;
    } else {
        return;
    }
    /* Deliver every transition, including down/up received in the same poll batch. */
    lv_indev_read(input);
}
static bool has_label(lv_obj_t *parent, const char *value) {
    if(lv_obj_check_type(parent, &lv_label_class) && !strcmp(lv_label_get_text(parent), value)) return true;
    for(uint32_t i = 0; i < lv_obj_get_child_count(parent); ++i) {
        if(has_label(lv_obj_get_child(parent, i), value)) return true;
    }
    return false;
}
static bool test_pointer_click(SDL_Window *window, SDL_Renderer *renderer, lv_indev_t *input,
                               int x, int y, bool touch, const char *expected) {
    int wx, wy, w, h;
    SDL_RenderLogicalToWindow(renderer, (float)x, (float)y, &wx, &wy);
    SDL_GetWindowSize(window, &w, &h);
    /* Queue a complete quick click before polling, as can happen over Connect. */
    for(int i = 0; i < 2; ++i) {
        SDL_Event event;
        memset(&event, 0, sizeof(event));
        if(touch) {
            event.type = i ? SDL_FINGERUP : SDL_FINGERDOWN;
            event.tfinger.windowID = SDL_GetWindowID(window);
            event.tfinger.touchId = 1;
            event.tfinger.fingerId = 1;
            event.tfinger.x = (float)wx / w;
            event.tfinger.y = (float)wy / h;
        } else {
            event.type = i ? SDL_MOUSEBUTTONUP : SDL_MOUSEBUTTONDOWN;
            event.button.windowID = SDL_GetWindowID(window);
            event.button.button = SDL_BUTTON_LEFT;
            event.button.state = i ? SDL_RELEASED : SDL_PRESSED;
            event.button.x = wx;
            event.button.y = wy;
        }
        if(SDL_PushEvent(&event) != 1) return false;
    }
    SDL_Event event;
    while(SDL_PollEvent(&event)) handle_pointer_event(input, &event);
    if(!has_label(lv_screen_active(), expected)) {
        fprintf(stderr, "Pointer test failed (%s): expected %s\n", touch ? "touch" : "mouse", expected);
        return false;
    }
    return true;
}
static bool test_window_input(SDL_Window *window, SDL_Renderer *renderer, lv_indev_t *input) {
    const int sizes[][2] = {{1440, 900}, {432, 768}, {720, 1280}};
    for(unsigned s = 0; s < sizeof(sizes) / sizeof(sizes[0]); ++s) {
        SDL_SetWindowSize(window, sizes[s][0], sizes[s][1]);
        SDL_PumpEvents();
        SDL_FlushEvents(SDL_FIRSTEVENT, SDL_LASTEVENT);
        if(SDL_RenderSetLogicalSize(renderer, SCB_UI_WIDTH, SCB_UI_HEIGHT) != 0) return false;
        for(int touch = 0; touch < 2; ++touch) {
            scb_ui_show(UI_HOME);
            lv_refr_now(display);
            if(!test_pointer_click(window, renderer, input, 528, 400, touch != 0, "No players yet") ||
               !test_pointer_click(window, renderer, input, 360, 934, touch != 0, "PLAYER NAME") ||
               !test_pointer_click(window, renderer, input, 110, 735, touch != 0, "q") ||
               !test_pointer_click(window, renderer, input, 528, 1184, touch != 0, "No players yet") ||
               !test_pointer_click(window, renderer, input, 72, 128, touch != 0, "Smart Chess Board") ||
               !test_pointer_click(window, renderer, input, 192, 666, touch != 0, "History is not loaded") ||
               !test_pointer_click(window, renderer, input, 72, 128, touch != 0, "Smart Chess Board") ||
               !test_pointer_click(window, renderer, input, 528, 666, touch != 0, "Board Test") ||
               !test_pointer_click(window, renderer, input, 72, 128, touch != 0, "Smart Chess Board")) return false;
        }
    }
    puts("PASS: SDL mouse/touch quick clicks, player forms and back navigation at three window sizes.");
    return true;
}
static int run_window(bool fullscreen, bool input_test) {
    if(SDL_Init(SDL_INIT_VIDEO | SDL_INIT_TIMER) != 0) {
        fprintf(stderr, "SDL could not open a display: %s\nRun from the Pi desktop session.\n", SDL_GetError());
        return 1;
    }
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS, "0");
    SDL_SetHint(SDL_HINT_MOUSE_TOUCH_EVENTS, "0");
    Uint32 flags = SDL_WINDOW_SHOWN | SDL_WINDOW_ALLOW_HIGHDPI;
    if(fullscreen) flags |= SDL_WINDOW_FULLSCREEN_DESKTOP;
    SDL_Window *window = SDL_CreateWindow("Smart Chess Board", SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED, fullscreen ? SCB_UI_WIDTH : 432, fullscreen ? SCB_UI_HEIGHT : 768, flags);
    if(!window) { fprintf(stderr, "%s\n", SDL_GetError()); SDL_Quit(); return 1; }
    SDL_Renderer *renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    if(!renderer) { SDL_DestroyWindow(window); SDL_Quit(); return 1; }
    /* 按 720×1280 逻辑画布缩放显示，并让输入坐标使用同一套尺度。 */
    SDL_RenderSetLogicalSize(renderer, SCB_UI_WIDTH, SCB_UI_HEIGHT);
    SDL_Texture *texture = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_ARGB8888,
        SDL_TEXTUREACCESS_STREAMING, SCB_UI_WIDTH, SCB_UI_HEIGHT);
    if(!texture) { SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit(); return 1; }
    lv_indev_t *input = lv_indev_create();
    lv_indev_set_type(input, LV_INDEV_TYPE_POINTER);
    lv_indev_set_read_cb(input, read_pointer);
    if(input_test) {
        bool ok = test_window_input(window, renderer, input);
        SDL_DestroyTexture(texture); SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit();
        return ok ? 0 : 1;
    }
    SDL_StartTextInput();
    bool running = true;
    while(running) {
        /* 一轮依次处理输入、后台消息和绘图，不在这里等待 Stockfish。 */
        SDL_Event event;
        while(SDL_PollEvent(&event)) {
            if(event.type == SDL_WINDOWEVENT) pixels_dirty = true;
            if(event.type == SDL_QUIT || (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE))
                running = false;
            if(event.type == SDL_TEXTINPUT) scb_ui_text_input(event.text.text);
            if(event.type == SDL_KEYDOWN) {
                if(event.key.keysym.sym == SDLK_BACKSPACE) scb_ui_backspace();
                else if(event.key.keysym.sym == SDLK_RETURN) scb_ui_submit();
                else if(event.key.keysym.sym == SDLK_v && (event.key.keysym.mod & (KMOD_CTRL | KMOD_GUI))) {
                    char *value = SDL_GetClipboardText();
                    if(value) { scb_ui_text_input(value); SDL_free(value); }
                }
            }
            handle_pointer_event(input, &event);
        }
        scb_ui_tick();
        lv_timer_handler();
        if(scb_ui_quit_requested()) running = false;
        if(pixels_dirty) {
            SDL_UpdateTexture(texture, NULL, framebuffer, SCB_UI_WIDTH * 4);
            SDL_RenderClear(renderer); SDL_RenderCopy(renderer, texture, NULL, NULL); SDL_RenderPresent(renderer);
            pixels_dirty = false;
        }
        SDL_Delay(5);
    }
    SDL_StopTextInput();
    SDL_DestroyTexture(texture); SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit();
    return 0;
}
#endif

int main(int argc, char **argv) {
    const char *snapshots = NULL;
    const char *database = NULL;
    bool smoke = false, fullscreen = false, input_test = false, service_test = false, custom_service_test = false;
    for(int i = 1; i < argc; ++i) {
        if(!strcmp(argv[i], "--snapshots") && i + 1 < argc) snapshots = argv[++i];
        else if(!strcmp(argv[i], "--smoke-test")) smoke = true;
        else if(!strcmp(argv[i], "--input-test")) input_test = true;
        else if(!strcmp(argv[i], "--service-test")) service_test = true;
        else if(!strcmp(argv[i], "--custom-service-test")) custom_service_test = true;
        else if(!strcmp(argv[i], "--database") && i + 1 < argc) database = argv[++i];
        else if(!strcmp(argv[i], "--fullscreen")) fullscreen = true;
        else { fprintf(stderr, "Usage: %s [--database PATH] [--fullscreen] [--snapshots DIR] [--smoke-test] [--input-test]\n", argv[0]); return 2; }
    }
    if((service_test || custom_service_test) && (!database || !getenv("SCB_UI_SOCKET"))) {
        fputs("Service tests require an explicit temporary database and socket.\n", stderr); return 2;
    }
    char test_path[4096];
    if(smoke || input_test || snapshots) {
        /* Verification must never insert fixtures into the user's real player database. */
        if(!mkdtemp(temporary_directory)) { perror("Temporary player database"); return 1; }
        temporary_database = true;
        setenv("SCB_UI_TEST_MODE", "1", 1);
        snprintf(test_path, sizeof(test_path), "%s/players.sqlite3", temporary_directory);
        database = test_path;
    }
    atexit(cleanup);
    /* 初始化绘图库、时间基准、显示尺寸和绘图内存。 */
    lv_init(); lv_tick_set_cb(tick_ms);
    display = lv_display_create(SCB_UI_WIDTH, SCB_UI_HEIGHT);
    lv_display_set_color_format(display, LV_COLOR_FORMAT_XRGB8888);
    lv_display_set_buffers(display, draw_buffer, NULL, sizeof(draw_buffer), LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(display, flush_pixels);
    scb_ui_init(database);
    if(smoke) return scb_ui_smoke_test() ? 0 : 1;
    if(service_test) return scb_ui_service_test() ? 0 : 1;
    if(custom_service_test) return scb_ui_custom_service_test() ? 0 : 1;
    if(snapshots) {
        if(mkdir(snapshots, 0755) != 0 && errno != EEXIST) { perror(snapshots); return 1; }
        char path[2048]; snprintf(path, sizeof(path), "%s/hotspots.json", snapshots);
        FILE *map = fopen(path, "w"); if(!map) return 1;
        fputs("{\"width\":720,\"height\":1280,\"screens\":{", map);
        for(int i = 0; i < UI_SCREEN_COUNT; ++i) {
            scb_ui_show((UiScreen)i);
            snprintf(path, sizeof(path), "%s/%s.ppm", snapshots, scb_ui_screen_name((UiScreen)i));
            if(!save_ppm(path)) { fclose(map); return 1; }
            if(i) fputc(',', map);
            fprintf(map, "\"%s\":", scb_ui_screen_name((UiScreen)i)); scb_ui_write_hotspots(map);
        }
        const char *variants[] = {"setup-computer", "setup-coach"};
        for(int i = 0; i < 2; ++i) {
            scb_ui_preview_setup(i+1);
            snprintf(path, sizeof(path), "%s/%s.ppm", snapshots, variants[i]);
            if(!save_ppm(path)) { fclose(map); return 1; }
            fprintf(map, ",\"%s\":", variants[i]);
            scb_ui_write_hotspots(map);
        }
        const char *feedback_names[]={"custom-mismatch","custom-matched","custom-unavailable","setup-mismatch"};
        const int feedback_states[]={2,1,0,2};
        for(int i=0;i<4;++i) {
            scb_ui_preview_feedback(i==3 ? UI_BOARD_SETUP:UI_CUSTOM_EDITOR,feedback_states[i]);
            snprintf(path,sizeof(path),"%s/%s.ppm",snapshots,feedback_names[i]);
            if(!save_ppm(path)) { fclose(map); return 1; }
            fprintf(map,",\"%s\":",feedback_names[i]); scb_ui_write_hotspots(map);
        }
        fputs("}}\n", map); fclose(map);
        puts("Rendered all portrait screens using the native LVGL UI."); return 0;
    }
#ifdef SCB_UI_HEADLESS
    (void)fullscreen;
    (void)input_test;
    fputs("Headless build: use --snapshots DIR or --smoke-test. Build with SDL2 for touch interaction.\n", stderr);
    return 2;
#else
    return run_window(fullscreen, input_test);
#endif
}
````

## S57 — pi5/ui/src/ui_bridge.c

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–204**. SHA-256: `00e95003cff90fb69c73b49816998769c8f296f9414ba419a6d9638702e43d3f`.

Definitions (original line numbers): `disconnect` L15; `extract` L21; `ui_json_text` L30; `ui_json_int` L39; `ui_json_quote` L43; `ui_bridge_init` L56; `ui_bridge_close` L84; `ui_bridge_send` L91; `accept_line` L111; `ui_bridge_poll` L136.

````c
/* Nonblocking local IPC. JSON is decoded by the existing SQLite JSON extension. */
#include "ui_bridge.h"
#include <sqlite3.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

static void disconnect(UiBridge *b) {
    if(b->fd >= 0) close(b->fd);
    b->fd = -1;
    b->connected = b->connecting = false;
    b->incoming_size = b->outgoing_size = 0;
}
static bool extract(UiBridge *b, const char *document, const char *path) {
    /* 借用 SQLite 的 JSON 函数取字段；这里不读写玩家数据表。 */
    if(!b->extract || !document || !*document) return false;
    sqlite3_reset(b->extract);
    sqlite3_clear_bindings(b->extract);
    sqlite3_bind_text(b->extract, 1, document, -1, SQLITE_TRANSIENT);
    sqlite3_bind_text(b->extract, 2, path, -1, SQLITE_TRANSIENT);
    return sqlite3_step(b->extract) == SQLITE_ROW && sqlite3_column_type(b->extract, 0) != SQLITE_NULL;
}
bool ui_json_text(UiBridge *b, const char *document, const char *path, char *out, size_t capacity) {
    if(!capacity) return false;
    out[0] = '\0';
    if(!extract(b, document, path)) return false;
    const unsigned char *value = sqlite3_column_text(b->extract, 0);
    if(!value || strlen((const char *)value) >= capacity) return false;
    snprintf(out, capacity, "%s", (const char *)value);
    return true;
}
int64_t ui_json_int(UiBridge *b, const char *document, const char *path, int64_t fallback) {
    if(!extract(b, document, path)) return fallback;
    return sqlite3_column_int64(b->extract, 0);
}
bool ui_json_quote(UiBridge *b, const char *value, char *out, size_t capacity) {
    sqlite3_stmt *stmt = NULL;
    if(!b->json || sqlite3_prepare_v2(b->json, "SELECT json_quote(?)", -1, &stmt, NULL) != SQLITE_OK) return false;
    sqlite3_bind_text(stmt, 1, value, -1, SQLITE_TRANSIENT);
    bool ok = sqlite3_step(stmt) == SQLITE_ROW;
    if(ok) {
        const char *quoted = (const char *)sqlite3_column_text(stmt, 0);
        ok = quoted && strlen(quoted) < capacity;
        if(ok) snprintf(out, capacity, "%s", quoted);
    }
    sqlite3_finalize(stmt);
    return ok;
}
bool ui_bridge_init(UiBridge *b, bool disabled) {
    /* 内存数据库只解析 JSON；socket 才是连接 Python 后台的通道。 */
    memset(b, 0, sizeof(*b));
    b->fd = -1;
    b->disabled = disabled;
    if(sqlite3_open(":memory:", &b->json) != SQLITE_OK ||
       sqlite3_prepare_v2(b->json, "SELECT json_extract(?1,?2)", -1, &b->extract, NULL) != SQLITE_OK) {
        snprintf(b->error, sizeof(b->error), "SQLite JSON support is required.");
        return false;
    }
    const char *path = getenv("SCB_UI_SOCKET");
    char fallback[4096];
    if(!path || !*path) {
        const char *runtime = getenv("XDG_RUNTIME_DIR");
        const char *home = getenv("HOME");
        if(runtime && *runtime) snprintf(fallback, sizeof(fallback), "%s/scb-ui.sock", runtime);
        else if(home && *home) snprintf(fallback, sizeof(fallback), "%s/.local/share/scb/scb-ui.sock", home);
        else snprintf(fallback, sizeof(fallback), "/tmp/scb-no-service.sock");
        path = fallback;
    }
    if(strlen(path) >= sizeof(b->path)) {
        snprintf(b->error, sizeof(b->error), "Local service socket path is too long.");
        return false;
    }
    snprintf(b->path, sizeof(b->path), "%s", path);
    b->last_attempt = (uint32_t)-1000;
    return true;
}
void ui_bridge_close(UiBridge *b) {
    disconnect(b);
    if(b->extract) sqlite3_finalize(b->extract);
    if(b->json) sqlite3_close(b->json);
    b->extract = NULL;
    b->json = NULL;
}
bool ui_bridge_send(UiBridge *b, const char *format, ...) {
    /* 每条 JSON 以换行结束，先排队，实际发送由 poll() 完成。 */
    if(!b->connected) {
        snprintf(b->error, sizeof(b->error), "Game service unavailable. Start the UI with pi5/start.sh ui.");
        return false;
    }
    char message[1024];
    va_list arguments;
    va_start(arguments, format);
    int n = vsnprintf(message, sizeof(message), format, arguments);
    va_end(arguments);
    if(n < 0 || (size_t)n >= sizeof(message) || b->outgoing_size + (size_t)n + 1 > sizeof(b->outgoing)) {
        snprintf(b->error, sizeof(b->error), "UI command queue is full. Please try again.");
        return false;
    }
    memcpy(b->outgoing + b->outgoing_size, message, (size_t)n);
    b->outgoing_size += (size_t)n;
    b->outgoing[b->outgoing_size++] = '\n';
    return true;
}
static unsigned accept_line(UiBridge *b, char *line, uint32_t now) {
    /* 按消息类型分别缓存实时状态、历史列表和回放局面。 */
    char kind[32];
    if(!ui_json_text(b, line, "$.type", kind, sizeof(kind))) return 0;
    char *destination = NULL;
    size_t capacity = 0;
    unsigned change = 0;
    if(!strcmp(kind, "state")) {
        destination = b->state; capacity = sizeof(b->state); change = SCB_BRIDGE_STATE;
        b->last_state = now;
    } else if(!strcmp(kind, "history")) {
        destination = b->history; capacity = sizeof(b->history); change = SCB_BRIDGE_HISTORY;
    } else if(!strcmp(kind, "review")) {
        destination = b->review; capacity = sizeof(b->review); change = SCB_BRIDGE_REVIEW;
    }
    if(!strcmp(kind, "position")) {
        destination = b->position; capacity = sizeof(b->position); change = SCB_BRIDGE_POSITION;
    }
    if(!strcmp(kind, "presets")) {
        destination = b->presets; capacity = sizeof(b->presets); change = SCB_BRIDGE_PRESETS;
    }
    if(!destination || strlen(line) >= capacity) return 0;
    snprintf(destination, capacity, "%s", line);
    return change;
}
unsigned ui_bridge_poll(UiBridge *b, uint32_t now) {
    /* 非阻塞收发：没数据就返回，让触摸和绘图继续运行。 */
    if(b->disabled || !b->extract) return 0;
    unsigned changes = 0;
    if(b->fd < 0 && (uint32_t)(now - b->last_attempt) >= 1000) {
        b->last_attempt = now;
        b->fd = socket(AF_UNIX, SOCK_STREAM, 0);
        if(b->fd < 0) return 0;
        if(fcntl(b->fd, F_SETFL, O_NONBLOCK) < 0) { disconnect(b); return 0; }
#ifdef SO_NOSIGPIPE
        int yes = 1;
        setsockopt(b->fd, SOL_SOCKET, SO_NOSIGPIPE, &yes, sizeof(yes));
#endif
        struct sockaddr_un address;
        memset(&address, 0, sizeof(address));
        address.sun_family = AF_UNIX;
        snprintf(address.sun_path, sizeof(address.sun_path), "%s", b->path);
        if(connect(b->fd, (struct sockaddr *)&address, sizeof(address)) == 0) {
            b->connected = true;
            changes |= SCB_BRIDGE_CONNECTION;
            b->error[0] = '\0';
        } else if(errno == EINPROGRESS) b->connecting = true;
        else disconnect(b);
    }
    if(b->connecting) {
        struct pollfd p = {b->fd, POLLOUT, 0};
        if(poll(&p, 1, 0) > 0) {
            int error = 0;
            socklen_t size = sizeof(error);
            if(getsockopt(b->fd, SOL_SOCKET, SO_ERROR, &error, &size) != 0 || error) disconnect(b);
            else { b->connected = true; b->connecting = false; changes |= SCB_BRIDGE_CONNECTION; }
        }
    }
    if(!b->connected) return changes;
    if(b->outgoing_size) {
#ifdef MSG_NOSIGNAL
        ssize_t n = send(b->fd, b->outgoing, b->outgoing_size, MSG_NOSIGNAL);
#else
        ssize_t n = send(b->fd, b->outgoing, b->outgoing_size, 0);
#endif
        if(n > 0) {
            b->outgoing_size -= (size_t)n;
            memmove(b->outgoing, b->outgoing + n, b->outgoing_size);
        } else if(n < 0 && errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR) {
            disconnect(b); return changes | SCB_BRIDGE_CONNECTION;
        }
    }
    for(;;) {
        if(b->incoming_size + 1 >= sizeof(b->incoming)) { disconnect(b); return changes | SCB_BRIDGE_CONNECTION; }
        ssize_t n = recv(b->fd, b->incoming + b->incoming_size, sizeof(b->incoming) - b->incoming_size - 1, 0);
        if(n == 0) { disconnect(b); return changes | SCB_BRIDGE_CONNECTION; }
        if(n < 0) {
            if(errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) break;
            disconnect(b); return changes | SCB_BRIDGE_CONNECTION;
        }
        b->incoming_size += (size_t)n;
        b->incoming[b->incoming_size] = '\0';
        char *newline;
        while((newline = memchr(b->incoming, '\n', b->incoming_size)) != NULL) {
            size_t length = (size_t)(newline - b->incoming);
            *newline = '\0';
            changes |= accept_line(b, b->incoming, now);
            b->incoming_size -= length + 1;
            memmove(b->incoming, newline + 1, b->incoming_size);
            b->incoming[b->incoming_size] = '\0';
        }
    }
    return changes;
}
````

## S58 — pi5/ui/src/ui_bridge.h

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–34**. SHA-256: `afc0ab8fd511a79368f918598d60f659a5a617863a32780e00f975752d270580`.

````c
#ifndef SCB_UI_BRIDGE_H
#define SCB_UI_BRIDGE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct sqlite3;
struct sqlite3_stmt;
#define SCB_BRIDGE_STATE 1U
#define SCB_BRIDGE_HISTORY 2U
#define SCB_BRIDGE_REVIEW 4U
#define SCB_BRIDGE_CONNECTION 8U
#define SCB_BRIDGE_POSITION 16U
#define SCB_BRIDGE_PRESETS 32U

typedef struct {
    int fd;
    bool disabled, connecting, connected;
    uint32_t last_attempt, last_state;
    char path[104], error[192];
    char incoming[32768], outgoing[8192];
    size_t incoming_size, outgoing_size;
    char state[16384], history[8192], review[4096], position[2048], presets[8192];
    struct sqlite3 *json;
    struct sqlite3_stmt *extract;
} UiBridge;

bool ui_bridge_init(UiBridge *bridge, bool disabled);
void ui_bridge_close(UiBridge *bridge);
unsigned ui_bridge_poll(UiBridge *bridge, uint32_t now);
bool ui_bridge_send(UiBridge *bridge, const char *format, ...);
bool ui_json_text(UiBridge *bridge, const char *document, const char *path, char *out, size_t capacity);
int64_t ui_json_int(UiBridge *bridge, const char *document, const char *path, int64_t fallback);
bool ui_json_quote(UiBridge *bridge, const char *value, char *out, size_t capacity);
#endif
````

## S59 — pi5/ui/src/custom_position_ui.inc

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–269**. SHA-256: `03b53264ff1d3209a11083e19fe1386443d60769d044fa4f2bb9f36a61113d94`.

Definitions (original line numbers): `position_load` L5; `position_reset` L17; `position_build` L21; `position_dirty` L36; `position_validate` L45; `position_reply` L54; `occupancy_borders` L76; `custom_sensor_refresh` L97; `custom_editor` L103; `input_focus` L138; `position_input` L142; `position_keyboard` L150; `fen_import` L158; `position_advanced` L167; `required_pieces` L188; `position_action` L219.

````c
/* Product custom-position pages; chess validity and gameplay stay in the service.
 * Local edits are drafts. Validation replies carry a revision to discard old work. */
static const char *standard_position = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
static const char *piece_symbols = "KQRBNPkqrbnp.";
static void position_load(const char *fen) {
    memset(position.cells, '.', sizeof(position.cells));
    unsigned index=0;
    for(const char *p=fen; *p && *p!=' ' && index<64; ++p) {
        if(*p>='1' && *p<='8') index+=(unsigned)(*p-'0');
        else if(*p!='/') position.cells[index++]=*p;
    }
    char side[4];
    if(sscanf(fen, "%*s %3s %7s %3s %15s %15s", side,position.rights,position.ep,position.half,position.full)==5)
        position.side=side[0];
    snprintf(position.fen,sizeof(position.fen),"%s",fen);
}
static void position_reset(void) {
    memset(&position,0,sizeof(position));
    position_load("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1");
}
static void position_build(void) {
    char board[80]; int n=0;
    for(int row=0;row<8;++row) {
        int empty=0;
        for(int col=0;col<8;++col) {
            char p=position.cells[row*8+col];
            if(p=='.') ++empty;
            else { if(empty) board[n++]=(char)('0'+empty); empty=0; board[n++]=p; }
        }
        if(empty) board[n++]=(char)('0'+empty);
        if(row!=7) board[n++]='/';
    }
    board[n]=0;
    snprintf(position.fen,sizeof(position.fen),"%s %c %s %s %s %s",board,position.side,position.rights,position.ep,position.half,position.full);
}
static void position_dirty(void) {
    ++position.revision;
    position.valid=false;
    position.save_after_validate=false;
    position.continue_after_validate=false;
    config.verified=false;
    snprintf(position.message,sizeof(position.message),"Position changed. Validate before continuing.");
    if(service_online()) command("{\"cmd\":\"position_edit\"}");
}
static void position_validate(bool proceed) {
    char quoted[450];
    position.continue_after_validate=proceed;
    if(ui_json_quote(&bridge,position.fen,quoted,sizeof(quoted)) &&
       command("{\"cmd\":\"position_validate\",\"revision\":%u,\"fen\":%s}",position.revision,quoted))
        snprintf(position.message,sizeof(position.message),"Validating with the native chess rules engine...");
    else snprintf(position.message,sizeof(position.message),"Game service unavailable. Validation requires the native backend.");
    if(status_label) label_value(status_label,position.message);
}
static void position_reply(void) {
    char requested[201],fen[201],status[256];
    ui_json_text(&bridge,bridge.position,"$.requested_fen",requested,sizeof(requested));
    if(ui_json_int(&bridge,bridge.position,"$.revision",-1)!=(int64_t)position.revision || strcmp(requested,current==UI_FEN_IMPORT ? position.import_fen:position.fen)) return;
    position.valid=ui_json_int(&bridge,bridge.position,"$.valid",0)!=0;
    if(position.valid) {
        ui_json_text(&bridge,bridge.position,"$.fen",fen,sizeof(fen));
        ui_json_text(&bridge,bridge.position,"$.status",status,sizeof(status));
        position_load(fen);
        if(current==UI_FEN_IMPORT) { config.verified=false; if(service_online()) command("{\"cmd\":\"position_edit\"}"); }
        snprintf(position.message,sizeof(position.message),"Valid position.%s%.220s",status[0] ? " " : "",status);
        if(position.save_after_validate && current==UI_CUSTOM_EDITOR) {
            position.save_after_validate=false;
            preset_dialog(false,-1);
            return;
        }
        if(position.continue_after_validate) { position.continue_after_validate=false; scb_ui_show(UI_SETUP); return; }
    } else { position.save_after_validate=false; ui_json_text(&bridge,bridge.position,"$.error",position.message,sizeof(position.message)); }
    if(current==UI_CUSTOM_EDITOR) label_value(status_label,position.message);
    if(current==UI_FEN_IMPORT && position.valid) scb_ui_show(UI_CUSTOM_EDITOR);
    else if(current==UI_FEN_IMPORT) label_value(form_error,position.message);
}
static void occupancy_borders(lv_obj_t **tiles, uint64_t expected, char *status, size_t size) {
    char payload[20];
    bool known = service_online() && state_flag("$.board_connected") && state_flag("$.board_known") &&
        ui_json_text(&bridge,bridge.state,"$.board",payload,sizeof(payload)) &&
        strlen(payload)==16 && strspn(payload,"0123456789abcdefABCDEF")==16;
    uint64_t sensed = known ? strtoull(payload,NULL,16) : 0;
    int differences = 0;
    for(int square=0;square<64;++square) {
        bool mismatch=known && (((expected^sensed)>>square)&1)!=0;
        if(mismatch) ++differences;
        if(tiles[square]) {
            /* 只比较占用；无新鲜数据时清除红框，不能把它当成空盘。 */
            lv_obj_set_style_border_width(tiles[square],mismatch ? 3:0,0);
            lv_obj_set_style_border_color(tiles[square],lv_color_hex(RED),0);
            lv_obj_set_style_border_opa(tiles[square],LV_OPA_COVER,0);
        }
    }
    if(!known) snprintf(status,size,"Sensor data unavailable / connect in Board Test.");
    else if(differences) snprintf(status,size,"Red border = occupancy mismatch (%d squares).",differences);
    else snprintf(status,size,"Sensor occupancy matches the target.");
}
static void custom_sensor_refresh(char *status, size_t size) {
    uint64_t expected=0;
    for(int square=0;square<64;++square)
        if(position.cells[(7-square/8)*8+square%8]!='.') expected|=UINT64_C(1)<<square;
    occupancy_borders(custom_tiles,expected,status,size);
}
static void custom_editor(void) {
    shell("Custom Position", "Choose a piece, then tap a square to place or erase.");
    /* 可主动请求同一后台串口的新扫描，不创建第二个串口连接。 */
    scan_button=button(root(),"Scan now",480,16,208,56,false,"scan-board",A_SCAN,0,NULL);
    lv_obj_set_style_text_font(scan_button,font(24),0);
    const char *names[]={"W K","W Q","W R","W B","W N","W P","B K","B Q","B R","B B","B N","B P","Erase"};
    for(int i=0;i<13;++i) {
        int row=i<6 ? 0:1, col=i<6 ? i:i-6;
        lv_obj_t *b=button(root(),names[i],32+col*94,252+row*66,90,56,position.piece==i,"custom-piece",A_CUSTOM_PIECE,i,NULL);
        lv_obj_set_style_text_font(b,font(20),0);
    }
    draw_position(128,396,464,position.fen);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int square=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-square/8)*8+square%8;
        lv_obj_t *b=button(root(),"",128+col*58,396+row*58,58,58,false,"custom-square",A_CUSTOM_SQUARE,index,NULL);
        custom_tiles[square]=b;
        lv_obj_set_style_bg_opa(b,LV_OPA_TRANSP,0);
        lv_obj_set_style_radius(b,0,0);
    }
    button(root(),"White to move",32,912,320,56,position.side=='w',"custom-white",A_CUSTOM_TURN,'w',NULL);
    button(root(),"Black to move",368,912,320,56,position.side=='b',"custom-black",A_CUSTOM_TURN,'b',NULL);
    button(root(),"Clear Board",32,986,208,60,false,"custom-clear",A_CUSTOM_CLEAR,0,NULL);
    button(root(),"Standard",256,986,208,60,false,"custom-standard",A_CUSTOM_STANDARD,0,NULL);
    button(root(),"Advanced",480,986,208,60,false,"custom-advanced",A_NAV,UI_POSITION_ADVANCED,"position-advanced");
    lv_obj_t *presets=button(root(),"Presets",32,1060,152,60,false,"custom-presets",A_NAV,UI_POSITION_PRESETS,"position-presets");
    lv_obj_t *import=button(root(),"Import FEN",200,1060,152,60,false,"custom-fen",A_NAV,UI_FEN_IMPORT,"fen-import");
    lv_obj_t *validate=button(root(),"Validate",368,1060,152,60,false,"custom-validate",A_CUSTOM_VALIDATE,0,NULL);
    lv_obj_t *save=button(root(),"Save as Preset",536,1060,152,60,false,"custom-save-preset",A_PRESET_SAVE,0,NULL);
    lv_obj_t *controls[]={presets,import,validate,save};
    for(int i=0;i<4;++i) lv_obj_set_style_text_font(controls[i],font(20),0);
    button(root(),"Continue to game settings",32,1136,656,64,true,"custom-continue",A_CUSTOM_VALIDATE,1,"setup");
    status_label=text(root(),position.message[0] ? position.message : "White/Black pieces shown above. Physical pieces are verified next.",32,1212,656,20,MUTED);
    lv_obj_set_height(status_label,54); lv_label_set_long_mode(status_label,LV_LABEL_LONG_DOT);
}
static void input_focus(lv_event_t *event) {
    name_input=lv_event_get_target(event);
    lv_keyboard_set_textarea(position.keyboard,name_input);
}
static lv_obj_t *position_input(const char *value,int x,int y,int w,int max) {
    lv_obj_t *input=lv_textarea_create(root());
    lv_obj_set_pos(input,x,y); lv_obj_set_size(input,w,84);
    lv_obj_set_style_text_font(input,font(24),0);
    lv_textarea_set_one_line(input,true); lv_textarea_set_max_length(input,max);
    lv_textarea_set_text(input,value);
    return input;
}
static void position_keyboard(lv_obj_t *input) {
    position.keyboard=lv_keyboard_create(root());
    lv_obj_set_align(position.keyboard,LV_ALIGN_TOP_LEFT);
    lv_obj_set_pos(position.keyboard,16,694); lv_obj_set_size(position.keyboard,688,410);
    lv_obj_set_style_text_font(position.keyboard,font(24),0);
    lv_keyboard_set_textarea(position.keyboard,input);
    name_input=input;
}
static void fen_import(void) {
    shell("Import FEN", "Enter all six fields. Import validates before replacing the draft.");
    name_input=position_input(position.fen,32,296,656,200);
    lv_textarea_set_one_line(name_input,false); lv_obj_set_height(name_input,160);
    text(root(),"Placement / turn / castling / en passant / halfmove / fullmove",32,488,656,24,MUTED);
    form_error=text(root(),"",32,560,656,24,RED); lv_obj_set_height(form_error,110); lv_label_set_long_mode(form_error,LV_LABEL_LONG_DOT);
    position_keyboard(name_input);
    button(root(),"Import and validate",32,1140,656,88,true,"fen-apply",A_FEN_APPLY,0,NULL);
}
static void position_advanced(void) {
    shell("Advanced Settings", "Rights describe actual history; placement never grants them.");
    position.castle_bits=0;
    for(int i=0;i<4;++i) if(strchr(position.rights,"KQkq"[i])) position.castle_bits|=1<<i;
    const char *names[]={"White O-O","White O-O-O","Black O-O","Black O-O-O"};
    for(int i=0;i<4;++i) {
        lv_obj_t *b=button(root(),names[i],32+(i%2)*336,266+(i/2)*80,320,64,position.castle_bits&(1<<i),"custom-castle",A_CUSTOM_CASTLE,i,NULL);
        lv_obj_set_style_text_font(b,font(24),0);
    }
    text(root(),"EN PASSANT (- or square)",32,438,656,20,MUTED);
    position.ep_input=position_input(position.ep,32,472,656,2);
    text(root(),"HALFMOVE",32,578,320,20,MUTED); text(root(),"FULLMOVE",368,578,320,20,MUTED);
    position.half_input=position_input(position.half,32,608,320,7);
    position.full_input=position_input(position.full,368,608,320,7);
    position_keyboard(position.ep_input);
    lv_obj_set_y(position.keyboard,724); lv_obj_set_height(position.keyboard,350);
    lv_obj_add_event_cb(position.ep_input,input_focus,LV_EVENT_FOCUSED,NULL);
    lv_obj_add_event_cb(position.half_input,input_focus,LV_EVENT_FOCUSED,NULL);
    lv_obj_add_event_cb(position.full_input,input_focus,LV_EVENT_FOCUSED,NULL);
    button(root(),"Apply settings",32,1140,656,88,true,"advanced-apply",A_ADVANCED_APPLY,0,NULL);
}
static void required_pieces(void) {
    shell("Required Pieces", "Confirm actual piece types/colors; sensors detect occupancy only.");
    char fen[201],cells[64]; memset(cells,'.',sizeof(cells));
    bool live=config.reconnecting && ui_json_text(&bridge,bridge.state,"$.fen",fen,sizeof(fen));
    const char *target=live ? fen : position.custom ? position.fen : standard_position;
    int n=0;
    for(const char *p=target;*p && *p!=' ' && n<64;++p) {
        if(*p>='1' && *p<='8') n+=*p-'0'; else if(*p!='/') cells[n++]=*p;
    }
    char mask_text[20]; ui_json_text(&bridge,bridge.state,"$.board",mask_text,sizeof(mask_text));
    uint64_t mask=strtoull(mask_text,NULL,16); bool known=state_flag("$.board_known");
    position.displayed_known=known; position.displayed_mask=mask;
    const char *codes="pnbrqk"; const char *names[]={"pawn","knight","bishop","rook","queen","king"};
    for(int i=0;i<8;++i) {
        int sq=position.required_offset+i, index=(7-sq/8)*8+sq%8;
        char p=cells[index],line[150],piece[60];
        if(p=='.') snprintf(piece,sizeof(piece),"empty");
        else {
            bool white=p>='A' && p<='Z'; char lower=white ? (char)(p+32):p;
            const char *found=strchr(codes,lower);
            snprintf(piece,sizeof(piece),"%s %s",white ? "White":"Black",found ? names[found-codes]:"piece");
        }
        bool sensed=(mask>>sq)&1;
        const char *difference=!known ? "sensor unavailable" : p!='.' && !sensed ? "MISSING" : p=='.' && sensed ? "UNEXPECTED" : "occupancy matches";
        snprintf(line,sizeof(line),"%c%d: %s / %s",'a'+sq%8,sq/8+1,piece,difference);
        text(root(),line,32,302+i*80,656,24,INK);
    }
    text(root(),"Review all 64 squares. Return to Check position, then confirm piece identities on the physical board.",32,1000,656,24,MUTED);
    disable(button(root(),"Previous",32,1136,320,80,false,"pieces-prev",A_CUSTOM_PAGE,-8,NULL),position.required_offset==0);
    disable(button(root(),"Next",368,1136,320,80,false,"pieces-next",A_CUSTOM_PAGE,8,NULL),position.required_offset==56);
}
static void position_action(Hit hit) {
    switch(hit.action) {
        case A_POSITION_KIND:
            position.custom=hit.value!=0; position_dirty();
            scb_ui_show(position.custom ? UI_CUSTOM_EDITOR:UI_SETUP); break;
        case A_CUSTOM_PIECE: position.piece=(int)hit.value; scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_SQUARE: position.cells[hit.value]=piece_symbols[position.piece]; position_build(); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_CLEAR:
            position_load("8/8/8/8/8/8/8/8 w - - 0 1"); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_STANDARD: position_load(standard_position); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_TURN: position.side=(char)hit.value; position_build(); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_VALIDATE: position.save_after_validate=false; position_validate(hit.value!=0); break;
        case A_PRESET_LOAD: {
            char path[80],fen[201]; snprintf(path,sizeof(path),"$.presets[%lld].fen",(long long)hit.value);
            if(!position.preset_loading && ui_json_text(&bridge,bridge.presets,path,fen,sizeof(fen))) { position_load(fen); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); }
            break;
        }
        case A_FEN_APPLY: {
            char quoted[450]; const char *draft=lv_textarea_get_text(name_input);
            // Keep the previous editor board intact on failed import.
            if(ui_json_quote(&bridge,draft,quoted,sizeof(quoted))) {
                ++position.revision; position.continue_after_validate=false;
                command("{\"cmd\":\"position_validate\",\"revision\":%u,\"fen\":%s}",position.revision,quoted);
                snprintf(position.import_fen,sizeof(position.import_fen),"%s",draft);
            }
            break;
        }
        case A_CUSTOM_CASTLE:
            position.castle_bits^=1<<hit.value;
            for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_CUSTOM_CASTLE) {
                bool enabled=(position.castle_bits&(1<<hits[i].value))!=0;
                lv_obj_set_style_bg_color(hits[i].obj,lv_color_hex(enabled ? INK:SOFT),0);
                lv_obj_set_style_text_color(hits[i].obj,lv_color_hex(enabled ? PAPER:INK),0);
            }
            break;
        case A_ADVANCED_APPLY: {
            int n=0; for(int i=0;i<4;++i) if(position.castle_bits&(1<<i)) position.rights[n++]="KQkq"[i];
            if(!n) position.rights[n++]='-';
            position.rights[n]=0;
            snprintf(position.ep,sizeof(position.ep),"%s",lv_textarea_get_text(position.ep_input));
            snprintf(position.half,sizeof(position.half),"%s",lv_textarea_get_text(position.half_input));
            snprintf(position.full,sizeof(position.full),"%s",lv_textarea_get_text(position.full_input));
            position_build(); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        }
        case A_CUSTOM_PAGE:
            if(current==UI_REQUIRED_PIECES) { position.required_offset+=(int)hit.value; scb_ui_show(UI_REQUIRED_PIECES); }
            else { position.preset_offset+=(int)hit.value; preset_request_list(); scb_ui_show(UI_POSITION_PRESETS); }
            break;
        default: break;
    }
}
````

## S60 — pi5/ui/src/user_preset_ui.inc

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–143**. SHA-256: `2fd4a2a3bf3c29ef2502039d34dbaeefb0721be05c885079a7ca0ad70ff03506`.

Definitions (original line numbers): `preset_request_list` L3; `preset_positions` L10; `preset_identity` L44; `preset_dialog` L49; `preset_delete_dialog` L70; `preset_reply` L82; `preset_action` L107.

````c
/* Small persistent-library extension to the existing Custom Position editor.
 * Advanced settings remain on their existing optional page, closed by default. */
static void preset_request_list(void) {
    position.preset_loading=true;
    ++position.preset_request_id;
    if(!command("{\"cmd\":\"preset_list\",\"section\":\"%s\",\"offset\":%d,\"request_id\":%u}",
                position.preset_section ? "user":"builtin",position.preset_offset,position.preset_request_id))
        position.preset_loading=false;
}
static void preset_positions(void) {
    shell("Preset Positions", "Load a position; manage your own saved presets here.");
    button(root(),"Built-in Presets",32,252,320,64,!position.preset_section,"presets-builtin",A_PRESET_SECTION,0,NULL);
    button(root(),"My Presets",368,252,320,64,position.preset_section!=0,"presets-user",A_PRESET_SECTION,1,NULL);
    bool ready=!position.preset_loading && ui_json_int(&bridge,bridge.presets,"$.success",0) &&
        ui_json_int(&bridge,bridge.presets,"$.request_id",-1)==(int64_t)position.preset_request_id;
    int count=ready ? (int)ui_json_int(&bridge,bridge.presets,"$.total",0):0;
    for(int i=0;i<4 && ready;++i) {
        char path[80],name[100],side[8],title[180];
        snprintf(path,sizeof(path),"$.presets[%d].name",i);
        if(!ui_json_text(&bridge,bridge.presets,path,name,sizeof(name))) break;
        snprintf(path,sizeof(path),"$.presets[%d].starting_player",i); ui_json_text(&bridge,bridge.presets,path,side,sizeof(side));
        snprintf(path,sizeof(path),"$.presets[%d].piece_count",i); int pieces=(int)ui_json_int(&bridge,bridge.presets,path,0);
        snprintf(title,sizeof(title),"%s\n%d pieces / %s to move",name,pieces,side[0]=='b' ? "Black":"White");
        lv_obj_t *card=box(root(),32,340+i*174,656,160,PAPER,20);
        text(card,title,18,12,620,24,INK);
        int width=position.preset_section ? 192:620;
        lv_obj_t *load=button(card,"Load",18,94,width,52,true,"preset-load",A_PRESET_LOAD,i,NULL);
        lv_obj_set_style_text_font(load,font(20),0);
        if(position.preset_section) {
            lv_obj_t *rename=button(card,"Rename",230,94,192,52,false,"preset-rename",A_PRESET_RENAME,i,NULL);
            lv_obj_t *del=button(card,"Delete",442,94,192,52,false,"preset-delete",A_PRESET_DELETE,i,NULL);
            lv_obj_set_style_text_font(rename,font(20),0); lv_obj_set_style_text_font(del,font(20),0);
        }
    }
    char error[512];
    ui_json_text(&bridge,bridge.presets,"$.storage_error",error,sizeof(error));
    if(!ready) text(root(),position.preset_loading ? "Loading preset library..." : local_notice[0] ? local_notice : "Preset library unavailable.",32,356,656,24,MUTED);
    else if(!count) text(root(),error[0] ? "My Presets could not be loaded." : "No saved presets yet. Use Save as Preset in the editor.",32,356,656,28,MUTED);
    status_label=text(root(),error[0] ? error:position.message,32,1048,656,20,error[0] ? RED:MUTED);
    lv_obj_set_height(status_label,72);lv_label_set_long_mode(status_label,LV_LABEL_LONG_DOT);
    disable(button(root(),"Previous",32,1140,320,72,false,"preset-prev",A_CUSTOM_PAGE,-4,NULL),!ready || position.preset_offset==0);
    disable(button(root(),"Next",368,1140,320,72,false,"preset-next",A_CUSTOM_PAGE,4,NULL),!ready || position.preset_offset+4>=count);
}
static void preset_identity(int index,char *name,size_t capacity) {
    char path[80];
    snprintf(path,sizeof(path),"$.presets[%d].id",index); ui_json_text(&bridge,bridge.presets,path,position.preset_target,sizeof(position.preset_target));
    snprintf(path,sizeof(path),"$.presets[%d].name",index); ui_json_text(&bridge,bridge.presets,path,name,capacity);
}
static void preset_dialog(bool rename,int index) {
    char name[40]="";
    if(rename) preset_identity(index,name,sizeof(name));
    position.preset_dialog=rename ? 2:1;
    position.preset_pending=false;
    lv_obj_t *overlay=box(root(),0,0,720,1280,BG,0);
    text(overlay,rename ? "Rename Preset":"Save as Preset",32,104,656,40,INK);
    text(overlay,"Use a unique name. Saving creates a new preset; it never overwrites another position.",32,196,656,24,MUTED);
    name_input=lv_textarea_create(overlay);
    lv_obj_set_pos(name_input,32,316);lv_obj_set_size(name_input,656,88);
    lv_obj_set_style_text_font(name_input,font(28),0);
    lv_textarea_set_one_line(name_input,true);lv_textarea_set_max_length(name_input,24);lv_textarea_set_text(name_input,name);
    lv_textarea_set_placeholder_text(name_input,"Preset name");
    position.preset_error=text(overlay,"",32,448,656,24,RED);
    lv_obj_set_height(position.preset_error,160);lv_label_set_long_mode(position.preset_error,LV_LABEL_LONG_DOT);
    lv_obj_t *keyboard=lv_keyboard_create(overlay);
    lv_obj_set_align(keyboard,LV_ALIGN_TOP_LEFT);lv_obj_set_pos(keyboard,16,684);lv_obj_set_size(keyboard,688,420);
    lv_obj_set_style_text_font(keyboard,font(24),0);lv_keyboard_set_textarea(keyboard,name_input);
    position.preset_submit=button(overlay,rename ? "Rename":"Save",32,1140,320,88,true,"preset-submit",A_PRESET_SUBMIT,0,NULL);
    position.preset_cancel=button(overlay,"Cancel",368,1140,320,88,false,"preset-cancel",A_PRESET_CANCEL,0,NULL);
}
static void preset_delete_dialog(int index) {
    char name[40],message[240];preset_identity(index,name,sizeof(name));
    position.preset_dialog=3;position.preset_pending=false;
    lv_obj_t *overlay=box(root(),0,0,720,1280,BG,0);
    text(overlay,"Delete Preset?",32,200,656,40,INK);
    snprintf(message,sizeof(message),"Delete \"%s\" from My Presets?\nThis does not delete any saved game records.",name);
    text(overlay,message,32,330,656,28,INK);
    position.preset_error=text(overlay,"",32,550,656,24,RED);
    lv_obj_set_height(position.preset_error,200);lv_label_set_long_mode(position.preset_error,LV_LABEL_LONG_DOT);
    position.preset_submit=button(overlay,"Delete preset",32,900,320,88,true,"preset-submit",A_PRESET_SUBMIT,0,NULL);
    position.preset_cancel=button(overlay,"Cancel",368,900,320,88,false,"preset-cancel",A_PRESET_CANCEL,0,NULL);
}
static void preset_reply(void) {
    if(ui_json_int(&bridge,bridge.presets,"$.request_id",-1)!=(int64_t)position.preset_request_id) return;
    char operation[24];ui_json_text(&bridge,bridge.presets,"$.operation",operation,sizeof(operation));
    bool ok=ui_json_int(&bridge,bridge.presets,"$.success",0)!=0;
    if(!strcmp(operation,"list")) {
        position.preset_loading=false;
        if(!ok) ui_json_text(&bridge,bridge.presets,"$.error",position.message,sizeof(position.message));
        if(current==UI_POSITION_PRESETS && !position.preset_dialog) scb_ui_show(UI_POSITION_PRESETS);
        return;
    }
    position.preset_pending=false;
    if(!position.preset_dialog) return;  // An abandoned dialog never redirects a later page.
    if(!ok) {
        char error[512];ui_json_text(&bridge,bridge.presets,"$.error",error,sizeof(error));
        if(position.preset_dialog) {
            label_value(position.preset_error,error);
            disable(position.preset_submit,false);disable(position.preset_cancel,false);
        }
        return;
    }
    char name[40];ui_json_text(&bridge,bridge.presets,"$.name",name,sizeof(name));
    snprintf(position.message,sizeof(position.message),"Preset %s: %s",!strcmp(operation,"save") ? "saved":!strcmp(operation,"rename") ? "renamed":"deleted",name);
    if(!strcmp(operation,"save")) scb_ui_show(UI_CUSTOM_EDITOR);
    else { preset_request_list();scb_ui_show(UI_POSITION_PRESETS); }
}
static void preset_action(Hit hit) {
    switch(hit.action) {
        case A_PRESET_SAVE:
            position.save_after_validate=true;
            position_validate(false);break;
        case A_PRESET_SECTION:
            position.preset_section=(int)hit.value;position.preset_offset=0;
            preset_request_list();scb_ui_show(UI_POSITION_PRESETS);break;
        case A_PRESET_RENAME:
            if(position.preset_section && !position.preset_loading) preset_dialog(true,(int)hit.value);break;
        case A_PRESET_DELETE:
            if(position.preset_section && !position.preset_loading) preset_delete_dialog((int)hit.value);break;
        case A_PRESET_CANCEL:
            if(!position.preset_pending) scb_ui_show(current);break;
        case A_PRESET_SUBMIT: {
            if(position.preset_pending || !position.preset_dialog) break;
            char name[100],fen[450],ident[100];
            if(!ui_json_quote(&bridge,position.fen,fen,sizeof(fen)) ||
               !ui_json_quote(&bridge,position.preset_target,ident,sizeof(ident))) break;
            ++position.preset_request_id;
            bool sent;
            if(position.preset_dialog==3)
                sent=command("{\"cmd\":\"preset_delete\",\"id\":%s,\"confirmed\":true,\"request_id\":%u}",ident,position.preset_request_id);
            else {
                if(!ui_json_quote(&bridge,lv_textarea_get_text(name_input),name,sizeof(name))) break;
                if(position.preset_dialog==1)
                    sent=command("{\"cmd\":\"preset_save\",\"name\":%s,\"fen\":%s,\"request_id\":%u}",name,fen,position.preset_request_id);
                else sent=command("{\"cmd\":\"preset_rename\",\"id\":%s,\"name\":%s,\"request_id\":%u}",ident,name,position.preset_request_id);
            }
            position.preset_pending=sent;
            disable(position.preset_submit,sent);disable(position.preset_cancel,sent);
            label_value(position.preset_error,sent ? "Saving preset changes...":local_notice);
            break;
        }
        default:break;
    }
}
````

## S61 — pi5/ui/src/led_test_ui.inc

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–135**. SHA-256: `8bb8b29d625473776fe7ad2f1e731fd0ac94fc80506b16f36e9b25c4c15d7b32`.

Definitions (original line numbers): `is_led_page` L4; `led_widgets_reset` L7; `board_test_menu` L13; `led_test_menu` L20; `led_board` L30; `led_test_page` L41; `refresh_led_page` L77.

````c
/* Diagnostic pages share the native shell, buttons, bridge and board orientation.
 * Pixels are acknowledged commands, never measurements of physical illumination. */
static void label_value(lv_obj_t *label, const char *value);
static bool is_led_page(UiScreen screen) {
    return screen == UI_LED_AUTO || screen == UI_LED_MANUAL || screen == UI_LED_CURRENT;
}
static void led_widgets_reset(void) {
    memset(led_tiles, 0, sizeof(led_tiles));
    memset(led_controls, 0, sizeof(led_controls));
    memset(led_entry, 0, sizeof(led_entry));
    led_summary = led_message = NULL;
}
static void board_test_menu(void) {
    shell("Board Test", "Connect the board through Sensor Test before using LEDs.");
    led_widgets_reset();
    button(root(), "Sensor Test", 32, 300, 656, 104, true, "sensor-test", A_NAV, UI_DIAGNOSTICS, "diagnostics");
    button(root(), "LED Test", 32, 440, 656, 104, false, "led-test", A_NAV, UI_LED_TEST, "led-test");
    text(root(), "Sensor Test keeps its existing mapping and live occupancy view.\n\nLED diagnostics require an idle board and no active or paused game.", 32, 600, 656, 28, MUTED);
}
static void led_test_menu(void) {
    shell("LED Test", "Diagnostic commands use the existing board connection.");
    led_widgets_reset();
    const char *titles[] = {"Automatic RGB Test", "Manual LED Test", "Current Limit Test"};
    const char *ids[] = {"led-auto", "led-manual", "led-current"};
    for(int i = 0; i < 3; ++i)
        led_entry[i] = button(root(), titles[i], 32, 300+i*140, 656, 104, i == 0, ids[i], A_LED_OPEN, i, NULL);
    led_message = text(root(), "", 32, 790, 656, 28, MUTED);
    text(root(), "Command acknowledgements do not verify light or current.\n\nAll RGB channels stay within the existing 32/255 limit. No motor commands are issued.", 32, 1000, 656, 24, MUTED);
}
static void led_board(int y, bool interactive) {
    /* 与 Sensor Test 共用显示映射；发送给 MCU 的仍是原始逻辑格子编号。 */
    for(int row = 0; row < 8; ++row) for(int col = 0; col < 8; ++col) {
        int index = diagnostic_square(row,col,config.diagnostic_rotation);
        char square[3] = {(char)('a'+col), (char)('8'-row), 0};
        led_tiles[index] = button(root(), square, 112+col*62, y+row*62, 60, 60, false,
                                 "", interactive ? A_LED_SQUARE : A_NONE, index, NULL);
        lv_obj_set_style_radius(led_tiles[index], 4, 0);
        lv_obj_set_style_text_font(led_tiles[index], font(20), 0);
    }
}
static void led_test_page(void) {
    const char *title = current == UI_LED_AUTO ? "Automatic RGB Test" : current == UI_LED_MANUAL ? "Manual LED Test" : "Current Limit Test";
    shell(title, "Commanded LED states; physical verification is required.");
    led_widgets_reset();
    if(current == UI_LED_AUTO) {
        led_summary = text(root(), "", 32, 260, 656, 24, INK);
        led_board(416, false);
        const char *titles[] = {"Start", "Pause", "Resume", "Stop", "Restart"};
        const char *ids[] = {"led-start", "led-pause", "led-resume", "led-stop", "led-restart"};
        Action actions[] = {A_LED_START, A_LED_PAUSE, A_LED_RESUME, A_LED_STOP, A_LED_RESTART};
        for(int i = 0; i < 5; ++i)
            led_controls[i] = button(root(), titles[i], 32+(i<3 ? i*224 : (i-3)*336), i<3 ? 952 : 1048,
                                     i<3 ? 208 : 320, 80, i==0, ids[i], actions[i], 0, NULL);
        led_message = text(root(), "", 32, 1150, 656, 20, MUTED);
    } else if(current == UI_LED_MANUAL) {
        const char *names[] = {"Red", "Green", "Blue", "White", "Off"};
        for(int i = 0; i < 5; ++i)
            led_controls[i] = button(root(), names[i], 32+i*134, 268, 120, 80, false, "", A_LED_COLOR, i, NULL);
        led_board(400, true);
        led_controls[5] = button(root(), "Clear All LEDs", 32, 940, 656, 80, true, "led-clear", A_LED_CLEAR, 0, NULL);
        led_summary = text(root(), "", 32, 1040, 656, 24, INK);
        led_message = text(root(), "", 32, 1160, 656, 20, MUTED);
    } else {
        text(root(), "Required: average array current <= 2.0 A\nover ANY one-second interval.\nExternal time-resolved measurement required.", 32, 260, 656, 24, RED);
        const char *names[] = {"Max Load", "All Red", "All Green", "All Blue", "All White", "Transitions"};
        for(int i = 0; i < 6; ++i)
            led_controls[i] = button(root(), names[i], 32+(i%3)*224, 416+(i/3)*100, 208, 80, false, "", A_LED_PATTERN, i, NULL);
        led_summary = text(root(), "", 32, 660, 656, 28, INK);
        led_controls[6] = button(root(), "Clear All LEDs", 32, 932, 320, 88, false, "led-clear", A_LED_CLEAR, 0, NULL);
        led_controls[7] = button(root(), "Stop Test", 368, 932, 320, 88, true, "led-stop", A_LED_STOP, 0, NULL);
        led_message = text(root(), "", 32, 1060, 656, 24, MUTED);
    }
    /* Bound long backend error strings without pushing controls off-screen. */
    lv_obj_set_height(led_message, current == UI_LED_CURRENT ? 180 : 110);
    lv_label_set_long_mode(led_message, LV_LABEL_LONG_DOT);
}
static void refresh_led_page(void) {
    bool connected = service_online() && state_flag("$.board_connected");
    bool blocked = !connected || state_flag("$.active") || state_flag("$.paused") || state_flag("$.led_diagnostics.owned");
    char phase[40], message[512], square[8], color[32], pattern[40], pixels[80], value[512], fault[100];
    ui_json_text(&bridge, bridge.state, "$.fault", fault, sizeof(fault));
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.phase", phase, sizeof(phase));
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.message", message, sizeof(message));
    if(current == UI_LED_TEST) {
        for(int i=0; i<3; ++i) disable(led_entry[i], blocked || fault[0]);
        label_value(led_message, !connected ? "Connect the board in Sensor Test first." : blocked ? "Finish the active/paused game or pending LED clear first." : fault[0] ? "Resolve the board fault in Sensor Test first." : "Board connected. Choose a diagnostic page.");
        return;
    }
    if(!is_led_page(current)) return;
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.square", square, sizeof(square));
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.color", color, sizeof(color));
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.pattern", pattern, sizeof(pattern));
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.pixels", pixels, sizeof(pixels));
    bool owned = state_flag("$.led_diagnostics.owned"), closing = state_flag("$.led_diagnostics.closing");
    bool ready = connected && owned && !closing && state_flag("$.led_diagnostics.known") && strcmp(phase, "error");
    int active = (int)ui_json_int(&bridge, bridge.state, "$.led_diagnostics.active_leds", 0);
    if(current == UI_LED_CURRENT) {
        snprintf(value, sizeof(value), "Pattern: %s\nCommanded active LEDs: %d / 64\nRGB: %lld, %lld, %lld (max 32/255)\nElapsed: %.1f s\nCurrent: NOT MEASURED", pattern, active,
                 (long long)ui_json_int(&bridge, bridge.state, "$.led_diagnostics.rgb[0]", 0),
                 (long long)ui_json_int(&bridge, bridge.state, "$.led_diagnostics.rgb[1]", 0),
                 (long long)ui_json_int(&bridge, bridge.state, "$.led_diagnostics.rgb[2]", 0),
                 ui_json_int(&bridge, bridge.state, "$.led_diagnostics.elapsed_ms", 0)/1000.0);
        for(int i=0; i<6; ++i) disable(led_controls[i], !ready);
        for(int i=6; i<8; ++i) disable(led_controls[i], !connected || !owned || closing);
    } else {
        static const char *choices[] = {"red", "green", "blue", "white", "off"};
        snprintf(value, sizeof(value), "Square: %s  Color: %s\nCommanded active LEDs: %d   State: %s\n%s: %lld / 64", square,
                 current == UI_LED_MANUAL ? choices[led_color_choice] : color, active, phase, "Completed squares",
                 (long long)ui_json_int(&bridge, bridge.state, "$.led_diagnostics.progress", 0));
        for(int i=0; i<64; ++i) if(led_tiles[i]) {
            char p = strlen(pixels)==64 ? pixels[i] : '?';
            uint32_t fill = p=='R' ? 0xCC4030 : p=='G' ? 0x34804C : p=='B' ? 0x4068CC : p=='W' ? PAPER : p=='.' ? ((i/8+i%8)%2 ? SOFT : 0xDED9CB) : 0xB6B6B6;
            lv_obj_set_style_bg_color(led_tiles[i], lv_color_hex(fill), 0);
            lv_obj_set_style_text_color(led_tiles[i], lv_color_hex(p=='R'||p=='G'||p=='B' ? PAPER : INK), 0);
            if(current == UI_LED_MANUAL) disable(led_tiles[i], !ready);
        }
        if(current == UI_LED_AUTO) {
            bool running = state_flag("$.led_diagnostics.running"), paused = state_flag("$.led_diagnostics.paused");
            disable(led_controls[0], !ready || running);
            disable(led_controls[1], !ready || !running || paused);
            disable(led_controls[2], !ready || !paused);
            disable(led_controls[3], !connected || !owned || closing);
            disable(led_controls[4], !ready);
        } else {
            for(int i=0; i<5; ++i) {
                disable(led_controls[i], !ready);
                lv_obj_set_style_border_width(led_controls[i], i==led_color_choice ? 3 : 0, 0);
                lv_obj_set_style_border_color(led_controls[i], lv_color_hex(GOLD), 0);
            }
            disable(led_controls[5], !connected || !owned || closing);
        }
    }
    label_value(led_summary, value);
    label_value(led_message, !connected ? "Disconnected. Sequence stopped; physical LED state unknown. Reconnect through Sensor Test to clear." : local_notice[0] ? local_notice : message);
}
````

## S62 — pi5/ui/src/player_store.c

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–231**. SHA-256: `341f4ac3c3a2a79c4f43e905122ff1954528cffe7314c1ea746056a4f38737e3`.

Definitions (original line numbers): `fail` L12; `db_error` L16; `ready` L27; `exec_sql` L30; `prepare` L33; `finish_write` L37; `make_parent` L46; `player_store_open` L63; `player_store_close` L102; `player_store_stats` L106; `player_store_page` L126; `player_store_selected` L148; `player_store_select` L161; `player_store_get` L169; `normalize_name` L183; `player_store_create` L200; `player_store_rename` L215; `player_store_delete` L225.

````c
/* SQLite persistence for the native Pi UI. This module creates no sample data. */
#include "player_store.h"
#include "storage_schema.h"
#include <sqlite3.h>
#include <errno.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/stat.h>

static bool fail(PlayerStore *s, const char *message) {
    snprintf(s->error, sizeof(s->error), "%s", message);
    return false;
}
static bool db_error(PlayerStore *s) {
    int code = sqlite3_errcode(s->db);
    if(code == SQLITE_BUSY || code == SQLITE_LOCKED)
        return fail(s, "Player database is busy. Please try again.");
    if(code == SQLITE_CONSTRAINT) {
        if(sqlite3_extended_errcode(s->db) == SQLITE_CONSTRAINT_UNIQUE)
            return fail(s, "That player name already exists.");
        return fail(s, "Player data changed. Refresh and try again.");
    }
    return fail(s, sqlite3_errmsg(s->db));
}
static bool ready(PlayerStore *s) {
    return s->db != NULL || fail(s, "Player database is unavailable.");
}
static bool exec_sql(PlayerStore *s, const char *sql) {
    return sqlite3_exec(s->db, sql, NULL, NULL, NULL) == SQLITE_OK || db_error(s);
}
static bool prepare(PlayerStore *s, sqlite3_stmt **stmt, const char *sql) {
    /* 先准备 SQL，再绑定参数，避免把玩家名字拼接成 SQL 代码。 */
    return ready(s) && (sqlite3_prepare_v2(s->db, sql, -1, stmt, NULL) == SQLITE_OK || db_error(s));
}
static bool finish_write(PlayerStore *s, sqlite3_stmt *stmt, bool require_row) {
    /* 执行写入并释放语句；需要时确认确实修改了一条玩家记录。 */
    bool ok = sqlite3_step(stmt) == SQLITE_DONE;
    if(!ok) db_error(s);
    else if(require_row && sqlite3_changes(s->db) != 1)
        ok = fail(s, "This player no longer exists. Refresh and try again.");
    sqlite3_finalize(stmt);
    return ok;
}
static bool make_parent(PlayerStore *s) {
    char parent[sizeof(s->path)];
    snprintf(parent, sizeof(parent), "%s", s->path);
    char *last = strrchr(parent, '/');
    if(!last) return true;
    *last = '\0';
    for(char *p = parent + 1; ; ++p) {
        if(*p != '/' && *p != '\0') continue;
        char saved = *p;
        *p = '\0';
        if(parent[0] && mkdir(parent, 0700) != 0 && errno != EEXIST)
            return fail(s, "Cannot create the player database directory.");
        *p = saved;
        if(!saved) break;
    }
    return true;
}
bool player_store_open(PlayerStore *s, const char *path) {
    /* 优先使用指定路径，否则打开用户目录中的持久数据库。 */
    memset(s, 0, sizeof(*s));
    if(!path || !*path) path = getenv("SCB_PLAYER_DB");
    if(path && *path) {
        if(strlen(path) >= sizeof(s->path)) return fail(s, "Player database path is too long.");
        snprintf(s->path, sizeof(s->path), "%s", path);
    } else {
        const char *base = getenv("XDG_DATA_HOME");
        const char *home = getenv("HOME");
        int n;
        if(base && *base) n = snprintf(s->path, sizeof(s->path), "%s/scb/players.sqlite3", base);
        else if(home && *home) n = snprintf(s->path, sizeof(s->path), "%s/.local/share/scb/players.sqlite3", home);
        else return fail(s, "HOME is unset. Set SCB_PLAYER_DB to a writable path.");
        if(n < 0 || (size_t)n >= sizeof(s->path)) return fail(s, "Player database path is too long.");
    }
    if(strcmp(s->path, ":memory:") && !make_parent(s)) return false;
    if(sqlite3_open_v2(s->path, &s->db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE, NULL) != SQLITE_OK) {
        fail(s, s->db ? sqlite3_errmsg(s->db) : "Could not open the player database.");
        player_store_close(s);
        return false;
    }
    /* 其他连接正在写入时短暂等待；仍被占用就返回错误。 */
    sqlite3_busy_timeout(s->db, 250);
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "PRAGMA user_version")) goto error;
    int rc = sqlite3_step(stmt);
    int version = rc == SQLITE_ROW ? sqlite3_column_int(stmt, 0) : -1;
    sqlite3_finalize(stmt);
    if(version < 0) { db_error(s); goto error; }
    if(version > 2) { fail(s, "This player database needs a newer application version."); goto error; }
    /* 使用与 Python 共用的表结构；已有表和已有玩家不会被清空。 */
    if(!exec_sql(s, scb_schema_sql)) goto error;
    return true;
error:
    sqlite3_exec(s->db, "ROLLBACK", NULL, NULL, NULL);
    player_store_close(s);
    return false;
}
void player_store_close(PlayerStore *s) {
    if(s->db) sqlite3_close(s->db);
    s->db = NULL;
}
bool player_store_stats(PlayerStore *s, int64_t id, ScbPlayerStats *stats) {
    /* 统计真实结束的对局；进行中和中断的对局不计入。 */
    memset(stats, 0, sizeof(*stats));
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "SELECT count(*),"
        "coalesce(sum((white_player_id=?1 AND result='1-0') OR (black_player_id=?1 AND result='0-1')),0),"
        "coalesce(sum((white_player_id=?1 AND result='0-1') OR (black_player_id=?1 AND result='1-0')),0),"
        "coalesce(sum(result='1/2-1/2'),0) FROM games "
        "WHERE status='completed' AND (white_player_id=?1 OR black_player_id=?1)")) return false;
    sqlite3_bind_int64(stmt, 1, id);
    int rc = sqlite3_step(stmt);
    if(rc == SQLITE_ROW) {
        stats->completed = sqlite3_column_int(stmt, 0);
        stats->wins = sqlite3_column_int(stmt, 1);
        stats->losses = sqlite3_column_int(stmt, 2);
        stats->draws = sqlite3_column_int(stmt, 3);
    } else db_error(s);
    sqlite3_finalize(stmt);
    return rc == SQLITE_ROW;
}
bool player_store_page(PlayerStore *s, int offset, ScbPlayer *rows, int *count, int *total) {
    /* 先查询总人数，再按名字取一页；offset 是跳过的记录数。 */
    *count = *total = 0;
    sqlite3_stmt *stmt = NULL;
    if(offset < 0 || !prepare(s, &stmt, "SELECT count(*) FROM players")) return false;
    int rc = sqlite3_step(stmt);
    if(rc != SQLITE_ROW) { db_error(s); sqlite3_finalize(stmt); return false; }
    sqlite3_int64 size = sqlite3_column_int64(stmt, 0);
    *total = size > INT_MAX ? INT_MAX : (int)size;
    sqlite3_finalize(stmt);
    if(!prepare(s, &stmt, "SELECT id,name FROM players ORDER BY name COLLATE NOCASE,id LIMIT ? OFFSET ?")) return false;
    sqlite3_bind_int(stmt, 1, SCB_PLAYER_PAGE_SIZE);
    sqlite3_bind_int(stmt, 2, offset);
    while((rc = sqlite3_step(stmt)) == SQLITE_ROW) {
        ScbPlayer *row = &rows[(*count)++];
        row->id = sqlite3_column_int64(stmt, 0);
        snprintf(row->name, sizeof(row->name), "%s", (const char *)sqlite3_column_text(stmt, 1));
    }
    if(rc != SQLITE_DONE) db_error(s);
    sqlite3_finalize(stmt);
    return rc == SQLITE_DONE;
}
bool player_store_selected(PlayerStore *s, ScbPlayer *player) {
    /* 将当前选择与玩家表关联；没有选择时返回空玩家。 */
    memset(player, 0, sizeof(*player));
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "SELECT p.id,p.name FROM ui_state u LEFT JOIN players p ON p.id=u.selected_player_id WHERE u.id=1")) return false;
    int rc = sqlite3_step(stmt);
    if(rc == SQLITE_ROW && sqlite3_column_type(stmt, 0) != SQLITE_NULL) {
        player->id = sqlite3_column_int64(stmt, 0);
        snprintf(player->name, sizeof(player->name), "%s", (const char *)sqlite3_column_text(stmt, 1));
    } else if(rc != SQLITE_ROW) db_error(s);
    sqlite3_finalize(stmt);
    return rc == SQLITE_ROW;
}
bool player_store_select(PlayerStore *s, int64_t id) {
    /* 保存的是玩家 ID；id 为 0 时把选择设为 NULL。 */
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "UPDATE ui_state SET selected_player_id=? WHERE id=1")) return false;
    if(id) sqlite3_bind_int64(stmt, 1, id);
    else sqlite3_bind_null(stmt, 1);
    return finish_write(s, stmt, true);
}
bool player_store_get(PlayerStore *s, int64_t id, ScbPlayer *player) {
    /* 按固定 ID 读取玩家，改名不会改变这个身份编号。 */
    memset(player, 0, sizeof(*player));
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "SELECT id,name FROM players WHERE id=?")) return false;
    sqlite3_bind_int64(stmt, 1, id);
    int rc = sqlite3_step(stmt);
    if(rc == SQLITE_ROW) {
        player->id = sqlite3_column_int64(stmt, 0);
        snprintf(player->name, sizeof(player->name), "%s", (const char *)sqlite3_column_text(stmt, 1));
    }
    sqlite3_finalize(stmt);
    return rc == SQLITE_ROW;
}
static bool normalize_name(PlayerStore *s, const char *name, char normalized[SCB_PLAYER_NAME_MAX + 1]) {
    /* 去掉首尾空格，检查长度和当前字体可显示的字符。 */
    if(!name) return fail(s, "Enter a player name.");
    while(*name == ' ') ++name;
    size_t n = strlen(name);
    while(n && name[n - 1] == ' ') --n;
    if(!n) return fail(s, "Enter a player name.");
    if(n > SCB_PLAYER_NAME_MAX) return fail(s, "Use at most 24 characters.");
    for(size_t i = 0; i < n; ++i) {
        /* The bundled font covers printable ASCII; reject names it cannot display. */
        if((unsigned char)name[i] < 32 || (unsigned char)name[i] > 126)
            return fail(s, "Use English letters, numbers, spaces or punctuation.");
    }
    memcpy(normalized, name, n);
    normalized[n] = '\0';
    return true;
}
bool player_store_create(PlayerStore *s, const char *name) {
    /* 新增玩家并自动选中：两项放在同一事务里，失败就一起撤销。 */
    char normalized[SCB_PLAYER_NAME_MAX + 1];
    if(!ready(s) || !normalize_name(s, name, normalized) || !exec_sql(s, "BEGIN IMMEDIATE")) return false;
    sqlite3_stmt *stmt = NULL;
    bool ok = prepare(s, &stmt, "INSERT INTO players(name) VALUES(?)");
    if(ok) {
        sqlite3_bind_text(stmt, 1, normalized, -1, SQLITE_TRANSIENT);
        ok = finish_write(s, stmt, true);
    }
    if(ok) ok = player_store_select(s, sqlite3_last_insert_rowid(s->db));
    if(ok) ok = exec_sql(s, "COMMIT");
    if(!ok) sqlite3_exec(s->db, "ROLLBACK", NULL, NULL, NULL);
    return ok;
}
bool player_store_rename(PlayerStore *s, int64_t id, const char *name) {
    /* 只修改名字和更新时间，保留玩家 ID。 */
    char normalized[SCB_PLAYER_NAME_MAX + 1];
    if(!ready(s) || !normalize_name(s, name, normalized)) return false;
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "UPDATE players SET name=?,updated_at=CURRENT_TIMESTAMP WHERE id=?")) return false;
    sqlite3_bind_text(stmt, 1, normalized, -1, SQLITE_TRANSIENT);
    sqlite3_bind_int64(stmt, 2, id);
    return finish_write(s, stmt, true);
}
bool player_store_delete(PlayerStore *s, int64_t id) {
    /* 外键负责清空当前选择和对局中的玩家关联，历史名字仍保留。 */
    sqlite3_stmt *stmt = NULL;
    if(!prepare(s, &stmt, "DELETE FROM players WHERE id=?")) return false;
    sqlite3_bind_int64(stmt, 1, id);
    return finish_write(s, stmt, true);
}
````

## S63 — pi5/ui/src/player_store.h

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–33**. SHA-256: `16b8812ba488fabe38d98851c176b5f77960527ef15f7b357d349049bcb03360`.

````c
#ifndef SCB_PLAYER_STORE_H
#define SCB_PLAYER_STORE_H
#include <stdbool.h>
#include <stdint.h>

#define SCB_PLAYER_NAME_MAX 24
#define SCB_PLAYER_PAGE_SIZE 4
struct sqlite3;
typedef struct {
    int64_t id;
    char name[SCB_PLAYER_NAME_MAX + 1];
} ScbPlayer;
typedef struct {
    int completed, wins, losses, draws;
} ScbPlayerStats;
typedef struct {
    struct sqlite3 *db;
    char path[4096];
    char error[192];
} PlayerStore;

/* No seed players: all names and the current selection come from SQLite. */
bool player_store_open(PlayerStore *store, const char *path);
void player_store_close(PlayerStore *store);
bool player_store_page(PlayerStore *store, int offset, ScbPlayer *rows, int *count, int *total);
bool player_store_selected(PlayerStore *store, ScbPlayer *player);
bool player_store_get(PlayerStore *store, int64_t id, ScbPlayer *player);
bool player_store_select(PlayerStore *store, int64_t id);
bool player_store_create(PlayerStore *store, const char *name);
bool player_store_rename(PlayerStore *store, int64_t id, const char *name);
bool player_store_delete(PlayerStore *store, int64_t id);
bool player_store_stats(PlayerStore *store, int64_t id, ScbPlayerStats *stats);
#endif
````

## S64 — pi5/CMakeLists.txt

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–57**. SHA-256: `7d07239c65c3626c3717a05259330e92182c48d1c51eb5bc3a0839a89b89f55a`.

````cmake
cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    project(SCB_Pi5 LANGUAGES C CXX)
    enable_testing()
endif()
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(SCB_PI5_ROOT "${CMAKE_CURRENT_SOURCE_DIR}")
set(SCB_CHESS_SRC "${SCB_PI5_ROOT}/vendor/libchess/src")
add_library(libchess_vendor STATIC
    ${SCB_CHESS_SRC}/attackers.cpp
    ${SCB_CHESS_SRC}/check_evasions.cpp
    ${SCB_CHESS_SRC}/checkers.cpp
    ${SCB_CHESS_SRC}/count_moves.cpp
    ${SCB_CHESS_SRC}/get_fen.cpp
    ${SCB_CHESS_SRC}/is_legal.cpp
    ${SCB_CHESS_SRC}/king_allowed.cpp
    ${SCB_CHESS_SRC}/legal_captures.cpp
    ${SCB_CHESS_SRC}/legal_moves.cpp
    ${SCB_CHESS_SRC}/legal_noncaptures.cpp
    ${SCB_CHESS_SRC}/makemove.cpp
    ${SCB_CHESS_SRC}/movegen.cpp
    ${SCB_CHESS_SRC}/perft.cpp
    ${SCB_CHESS_SRC}/pinned.cpp
    ${SCB_CHESS_SRC}/predict_hash.cpp
    ${SCB_CHESS_SRC}/set_fen.cpp
    ${SCB_CHESS_SRC}/square_attacked.cpp
    ${SCB_CHESS_SRC}/squares_attacked.cpp
    ${SCB_CHESS_SRC}/undomove.cpp
    ${SCB_CHESS_SRC}/valid.cpp
    ${SCB_CHESS_SRC}/zobrist.cpp
)
target_include_directories(libchess_vendor SYSTEM PUBLIC "${SCB_CHESS_SRC}")
set_target_properties(libchess_vendor PROPERTIES POSITION_INDEPENDENT_CODE ON)
add_library(scb_rules SHARED rules/src/libchess_adapter.cpp)
target_include_directories(scb_rules PUBLIC rules/include)
target_link_libraries(scb_rules PUBLIC libchess_vendor)
target_compile_options(scb_rules PRIVATE -Wall -Wextra -Wpedantic)
set_target_properties(scb_rules PROPERTIES LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/lib")
add_executable(scb_console rules/src/console.c)
target_link_libraries(scb_console PRIVATE scb_rules)
set_target_properties(scb_console PROPERTIES LINKER_LANGUAGE CXX RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_executable(libchess_adapter_tests tests/libchess_adapter_tests.c)
target_link_libraries(libchess_adapter_tests PRIVATE scb_rules)
set_target_properties(libchess_adapter_tests PROPERTIES LINKER_LANGUAGE CXX RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_test(NAME libchess_adapter_tests COMMAND libchess_adapter_tests)
find_package(Python3 COMPONENTS Interpreter QUIET)
if(Python3_Interpreter_FOUND)
    foreach(test scb_link_tests board_game_tests stockfish_engine_tests stockfish_board_tests openrouter_engine_tests play_mode_tests coaching_tests specification_tests ui_game_tests ui_service_tests ui_hardware_tests pcb_mapping_tests led_diagnostics_tests custom_position_tests user_position_presets_tests guidance_tests player_guidance_tests automated_movement_tests)
        add_test(NAME ${test} COMMAND ${Python3_EXECUTABLE} "${SCB_PI5_ROOT}/tests/${test}.py")
    endforeach()
    set_tests_properties(stockfish_board_tests play_mode_tests coaching_tests ui_game_tests ui_service_tests ui_hardware_tests led_diagnostics_tests custom_position_tests user_position_presets_tests guidance_tests player_guidance_tests automated_movement_tests PROPERTIES ENVIRONMENT "SCB_RULES_LIBRARY=$<TARGET_FILE:scb_rules>")
endif()
````

## S65 — pi5/ui/CMakeLists.txt

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–81**. SHA-256: `73908cf0109bab25b464991cf778f7ffcdd7a0599e11b63967437a955566378f`.

````cmake
cmake_minimum_required(VERSION 3.20)
project(SCB_Touch_UI VERSION 0.1.0 LANGUAGES C CXX)

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
option(SCB_UI_HEADLESS "Build the screenshot/test renderer without SDL2" OFF)
set(LV_BUILD_CONF_PATH "${CMAKE_CURRENT_SOURCE_DIR}/lv_conf.h" CACHE PATH "" FORCE)
set(CONFIG_LV_BUILD_DEMOS OFF CACHE BOOL "" FORCE)
set(CONFIG_LV_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(CONFIG_LV_USE_THORVG_INTERNAL OFF CACHE BOOL "" FORCE)
if(POLICY CMP0135)
    cmake_policy(SET CMP0135 NEW)
endif()
include(FetchContent)
find_package(SQLite3 REQUIRED)
# One schema is shared by the C player manager and the Python game service.
set(SCB_SCHEMA_FILE "${CMAKE_CURRENT_SOURCE_DIR}/../storage/schema.sql")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${SCB_SCHEMA_FILE}")
file(READ "${SCB_SCHEMA_FILE}" SCB_SCHEMA_SQL)
string(REPLACE "\\" "\\\\" SCB_SCHEMA_SQL "${SCB_SCHEMA_SQL}")
string(REPLACE "\"" "\\\"" SCB_SCHEMA_SQL "${SCB_SCHEMA_SQL}")
string(REPLACE "\n" "\\n\"\n\"" SCB_SCHEMA_SQL "${SCB_SCHEMA_SQL}")
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/storage_schema.h" "static const char scb_schema_sql[] = \"${SCB_SCHEMA_SQL}\";\n")
# Pin both the release and checksum so a later upstream release cannot change the UI API.
FetchContent_Declare(lvgl
    URL https://codeload.github.com/lvgl/lvgl/tar.gz/refs/tags/v9.3.0
    URL_HASH SHA256=4933becfd3603b29158a5d04138139582836ef2bc17beb6c39dccda9cb0d32e7)
FetchContent_MakeAvailable(lvgl)

add_library(scb_players STATIC src/player_store.c)
target_include_directories(scb_players PUBLIC src)
target_include_directories(scb_players PRIVATE "${CMAKE_CURRENT_BINARY_DIR}")
if(TARGET SQLite3::SQLite3)
    target_link_libraries(scb_players PUBLIC SQLite3::SQLite3)
else()
    target_link_libraries(scb_players PUBLIC SQLite::SQLite3)
endif()
target_compile_options(scb_players PRIVATE -Wall -Wextra -Werror)
add_executable(scb_touch_ui src/main.c src/scb_ui.c src/ui_bridge.c)
target_include_directories(scb_touch_ui PRIVATE src)
target_link_libraries(scb_touch_ui PRIVATE lvgl::lvgl scb_players m)
target_compile_definitions(scb_touch_ui PRIVATE
    _POSIX_C_SOURCE=200809L
    SCB_UI_ASSET_DIR="${CMAKE_CURRENT_SOURCE_DIR}/assets")
target_compile_options(scb_touch_ui PRIVATE -Wall -Wextra -Werror)
if(SCB_UI_HEADLESS)
    target_compile_definitions(scb_touch_ui PRIVATE SCB_UI_HEADLESS=1)
else()
    find_package(SDL2 CONFIG REQUIRED)
    target_link_libraries(scb_touch_ui PRIVATE SDL2::SDL2)
endif()
enable_testing()
add_executable(player_store_tests tests/player_store_tests.c)
target_link_libraries(player_store_tests PRIVATE scb_players)
target_compile_definitions(player_store_tests PRIVATE _POSIX_C_SOURCE=200809L)
if(APPLE)
    target_compile_definitions(scb_touch_ui PRIVATE _DARWIN_C_SOURCE=1)
    target_compile_definitions(player_store_tests PRIVATE _DARWIN_C_SOURCE=1)
endif()
target_compile_options(player_store_tests PRIVATE -Wall -Wextra -Werror)
add_test(NAME player_database COMMAND player_store_tests)
add_test(NAME touch_ui_interactions COMMAND scb_touch_ui --smoke-test)
if(NOT DEFINED Python3_EXECUTABLE AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/../.venv/bin/python")
    set(Python3_EXECUTABLE "${CMAKE_CURRENT_SOURCE_DIR}/../.venv/bin/python")
endif()
find_package(Python3 COMPONENTS Interpreter QUIET)
if(Python3_Interpreter_FOUND)
    add_test(NAME board_coordinate_mapping COMMAND "${Python3_EXECUTABLE}" -B
        "${CMAKE_CURRENT_SOURCE_DIR}/../tests/board_coordinates_tests.py")
    add_test(NAME touch_ui_service_integration COMMAND "${Python3_EXECUTABLE}" -B
        "${CMAKE_CURRENT_SOURCE_DIR}/../tests/ui_service_tests.py")
    add_test(NAME custom_position_ui_integration COMMAND "${Python3_EXECUTABLE}" -B
        "${CMAKE_CURRENT_SOURCE_DIR}/../tests/custom_position_ui_tests.py")
    set_tests_properties(custom_position_ui_integration touch_ui_service_integration PROPERTIES
        ENVIRONMENT "SCB_TOUCH_UI_BINARY=$<TARGET_FILE:scb_touch_ui>" TIMEOUT 60)
endif()
if(NOT SCB_UI_HEADLESS)
    add_test(NAME touch_ui_pointer_input COMMAND scb_touch_ui --input-test)
    set_tests_properties(touch_ui_pointer_input PROPERTIES
        ENVIRONMENT "SDL_VIDEODRIVER=dummy;SDL_AUDIODRIVER=dummy")
endif()
````

## S66 — CMakeLists.txt

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–15**. SHA-256: `a831e2682e6e75ad64b54571998ad537b93273b77751648b19cd059c4cdb9caf`.

````cmake
cmake_minimum_required(VERSION 3.16)
project(SmartChessBoard LANGUAGES C CXX)
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
enable_testing()
add_subdirectory(pi5)
option(SCB_BUILD_ESP32_HOST_TESTS "Build portable ESP32 logic tests on the host" ON)
if(SCB_BUILD_ESP32_HOST_TESTS)
    add_subdirectory(esp32/tests)
endif()
````

## S67 — pi5/start.sh

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–16**. SHA-256: `fde20e71aaa87a4a1b43149a66089325073a83cefc2e14086d59fbd158378f9a`.

````sh
#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
task_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$task_root"
task_python="$task_root/.venv/bin/python"
if [ ! -x "$task_python" ]; then task_python=python3; fi
task_mode=play
case "${1:-}" in test|--self-test|play|board|ui) task_mode=$1; shift ;; esac
case "$task_mode" in
    test|--self-test) exec "$task_python" app/stockfish_engine.py --self-test "$@" ;;
    play) exec "$task_python" app/play.py "$@" ;;
    board) exec "$task_python" app/play.py --board "$@" ;;
    ui) exec sh "$task_root/ui/run.sh" "$@" ;;
    *) echo "Usage: sh start.sh [play|test|board|ui] [options]" >&2; exit 2 ;;
esac
````

## S68 — pi5/ui/run.sh

Snapshot/subsystem: Raspberry Pi current native service, rules/record helpers and UI. Original lines **1–13**. SHA-256: `9b7dbd5b869477eef4f1bda2fa4607c458f3e08234813a51e981ff7ef7138c57`.

````sh
#!/bin/sh
set -eu
task_ui=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
task_binary="$task_ui/build/native/scb_touch_ui"
if [ ! -x "$task_binary" ]; then sh "$task_ui/build.sh"; fi
task_pi=$(CDPATH= cd -- "$task_ui/.." && pwd)
task_python="$task_pi/.venv/bin/python"
if [ ! -x "$task_python" ]; then task_python=python3; fi
if [ "${1:-}" = --window ]; then
    shift
    exec "$task_python" -B "$task_pi/app/ui_launcher.py" --binary "$task_binary" -- "$@"
fi
exec "$task_python" -B "$task_pi/app/ui_launcher.py" --binary "$task_binary" -- --fullscreen "$@"
````

## S69 — pi5/tests/automated_movement_tests.py

Snapshot/subsystem: Relevant software verification source (no physical proof). Original lines **1–153**. SHA-256: `7ef6eb23b43e38aedf8c60a38e1cbdd8a6b59c46028b2ca2adb4e288480267a2`.

Definitions (original line numbers): `AutomatedMovementTests` L15–L150; `AutomatedMovementTests.make` L16–L27; `AutomatedMovementTests.accepted` L29–L34; `AutomatedMovementTests.test_defaults_off_and_all_modes_export_no_ready_claim` L36–L46; `AutomatedMovementTests.test_traditional_custom_builtin_and_saved_with_either_human` L48–L59; `AutomatedMovementTests.test_runtime_toggle_changes_only_preference_no_motion` L61–L70; `AutomatedMovementTests.test_guidance_independent_with_current_lift` L72–L81; `AutomatedMovementTests.test_real_readiness_blocks_even_legacy_runtime_optin_and_fake_claims` L83–L101; `AutomatedMovementTests.test_off_blocks_execution_and_manual_acceptance_is_unchanged` L103–L113; `AutomatedMovementTests.test_on_still_preserves_manual_execution_fallback` L115–L120; `AutomatedMovementTests.test_pending_motion_and_stopping_lock_setting_without_cancel` L122–L134; `AutomatedMovementTests.test_preferences_survive_pause_disconnect_and_reset_for_new_game` L136–L142; `AutomatedMovementTests.test_invalid_values_do_not_mutate_settings` L144–L150.

````python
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
````

## S70 — pi5/tests/ui_hardware_tests.py

Snapshot/subsystem: Relevant software verification source (no physical proof). Original lines **1–231**. SHA-256: `5a26929cad898085016db1f6a5c7a32688f9aebaf90c7358e90c6e32909ebcf9`.

Definitions (original line numbers): `Mcu` L21–L56; `Mcu.__init__` L23–L32; `Mcu.request` L34–L53; `Mcu.close` L55–L56; `HardwareFlowTests` L59–L228; `HardwareFlowTests.setUp` L60–L80; `HardwareFlowTests.tearDown` L82–L86; `HardwareFlowTests.start` L88–L92; `HardwareFlowTests.update_until` L94–L100; `HardwareFlowTests.leds` L102–L103; `HardwareFlowTests.computer_turn` L105–L112; `HardwareFlowTests.test_led_guidance_accepted_illegal_restore_and_end` L114–L139; `HardwareFlowTests.test_motion_waits_for_done_and_fresh_matching_snapshot` L141–L160; `HardwareFlowTests.test_motion_wrong_final_board_pauses_without_commit` L162–L168; `HardwareFlowTests.test_reconnect_does_not_clear_fault_explicit_reset_then_resume` L170–L187; `HardwareFlowTests.test_fault_during_motion_sends_stop_and_ignores_late_done` L189–L199; `HardwareFlowTests.test_no_runtime_opt_in_and_no_calibration_block_motion` L201–L211; `HardwareFlowTests.test_ack_is_not_motion_completion` L213–L218; `HardwareFlowTests.test_clock_or_internal_pause_stops_motion` L220–L228.

````python
"""Motion/fault/LED integration with real rules and SQLite, simulated MCU only."""
import os
from pathlib import Path
import queue
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from board_game import expected_occupancy
from game_store import GameStore
from scb_link import Frame
from ui_game import START_OCCUPANCY
from ui_service import UiCore
from ui_hardware import execute_motion


class Mcu:
    _failure = None
    def __init__(self):
        self.events = queue.Queue()
        self.commands = []
        self.mask = START_OCCUPANCY
        self.fault = "NONE"
        self.calibrated = True
        self.finish = threading.Event()
        self.entered = threading.Event()
        self.finish.set()
        self.motion_reply = "DONE"

    def request(self, cmd, **kwargs):
        self.commands.append(cmd)
        if cmd == "STATUS":
            return Frame("STATUS", 1, f"armed=0 moving=0 magnet=0 origin={int(self.calibrated)} steps=10 fault={self.fault}")
        if cmd == "SNAPSHOT":
            return Frame("SNAPSHOT", 1, f"occupy={self.mask:016X} frame=100 fault={self.fault}")
        if cmd == "CLEAR_FAULT":
            self.fault = "NONE"
        if cmd.startswith("MOVE "):
            self.entered.set()
            if not self.finish.wait(2):
                raise TimeoutError("Simulated motion timeout")
            return Frame(self.motion_reply, 1, "MOVE")
        if cmd.startswith("GOTO "):
            return Frame("DONE", 1, "GOTO")
        if cmd == "STOP":
            self.finish.set()
        if cmd == "SCAN":
            self.events.put(Frame("BOARD", None, f"{self.mask:016X}"))
        return Frame("ACK", 1, cmd)

    def close(self):
        self.finish.set()


class HardwareFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = GameStore(Path(self.temp.name) / "players.sqlite3")
        self.store.db.executescript("INSERT INTO players(name) VALUES('White'); INSERT INTO players(name) VALUES('Black');")
        self.link = Mcu()
        self.core = UiCore(self.store, link_factory=lambda _: self.link, automatic_motion=True)
        # Software-only integration fixture: exercise the existing post-readiness
        # DONE/snapshot/fault workflow. Production readiness stays closed; the new
        # automated_movement_tests separately verify that real gate cannot be bypassed.
        original_readiness = self.core.automatic_movement_readiness
        def verified_fixture():
            result = original_readiness()
            result.update(ready=True)
            return result
        readiness_patch = patch.object(self.core, "automatic_movement_readiness", side_effect=verified_fixture)
        readiness_patch.start()
        self.addCleanup(readiness_patch.stop)
        self.core.link = self.link
        self.core.last_ports = self.core.last_poll = self.core.now()
        self.s = self.core.session
        self.s.connection(True)

    def tearDown(self):
        self.link.finish.set()
        self.core.close()
        self.store.close()
        self.temp.cleanup()

    def start(self, mode="pvp"):
        self.s.prepare(mode, 1, 2, "w", 0, True)
        self.s.on_board(START_OCCUPANCY)
        self.s.check()
        self.s.start(True)

    def update_until(self, predicate):
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            self.core.update()
            if predicate(): return
            time.sleep(.005)
        self.fail(f"Timed out: {self.core.state()}")

    def leds(self, command):
        self.update_until(lambda: self.core.led_sent == command and not self.core.led_job)

    def computer_turn(self):
        self.start("pvc")
        self.s.set_automated_movement(True)
        self.s.maybe_search = lambda **_: None
        self.s.on_board(expected_occupancy(self.s.game.fen(), "e2e4"))
        self.s.commit("e2e4", explicit=True)
        self.s.computer_move = "e7e5"
        self.link.mask = self.s.mask

    def test_led_guidance_accepted_illegal_restore_and_end(self):
        self.start()
        self.leds("LED_CLEAR")
        self.s.on_board(START_OCCUPANCY & ~(1 << 12))
        self.s.event("LIFT e2")
        self.leds("GUIDE 0000000010100000")
        self.assertEqual(self.s.legal_destinations, ["e3", "e4"])
        self.s.on_board(START_OCCUPANCY)
        self.leds("LED_CLEAR")
        self.s.on_board(expected_occupancy(self.s.game.fen(), "e2e4"))
        self.s.event("MOVE e2e4")
        self.leds("MARK e2 e4 LEGAL")
        self.s.on_board(self.s.mask)  # A periodic SCAN must not erase accepted feedback.
        self.assertEqual(self.s.feedback_command, "MARK e2 e4 LEGAL")
        accepted = self.s.mask
        self.s.on_board(accepted ^ (1 << 52) ^ (1 << 28))
        self.s.event("MOVE e7e4")
        self.leds("MARK e7 e4 ILLEGAL")
        self.s.event("LIFT d7")
        self.s.set_guidance(False)
        self.assertEqual(self.s.feedback_command, "MARK e7 e4 ILLEGAL")
        self.assertEqual(self.s.game.move_history, ["e2e4"])
        self.s.on_board(accepted)
        self.leds("LED_CLEAR")
        self.s.end()
        self.assertEqual(self.s.feedback_command, "LED_CLEAR")

    def test_motion_waits_for_done_and_fresh_matching_snapshot(self):
        self.computer_turn()
        target = expected_occupancy(self.s.game.fen(), "e7e5")
        self.link.finish.clear()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertTrue(self.link.entered.wait(1))
        self.s.on_board(target)
        self.s.event("MOVE e7e5")
        with self.assertRaises(ValueError): self.s.commit("e7e5", explicit=True)
        self.assertEqual(self.s.game.move_history, ["e2e4"])
        self.assertNotIn("SNAPSHOT", self.link.commands)
        self.link.mask = target
        # A queued old frame cannot undo the post-motion snapshot.
        self.link.events.put(Frame("BOARD", None, f"{START_OCCUPANCY:016X}"))
        self.link.finish.set()
        self.update_until(lambda: self.core.motion_job is None)
        self.assertEqual(self.s.game.move_history, ["e2e4", "e7e5"])
        self.assertEqual(self.s.mask, target)
        self.assertFalse(self.s.motion_active)
        self.assertLess(self.link.commands.index("MOVE e7 e5"), self.link.commands.index("SNAPSHOT"))

    def test_motion_wrong_final_board_pauses_without_commit(self):
        self.computer_turn()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.update_until(lambda: self.core.motion_job is None)
        self.assertTrue(self.s.paused)
        self.assertIn("mismatch", self.core.fault)
        self.assertEqual(self.s.game.move_history, ["e2e4"])

    def test_reconnect_does_not_clear_fault_explicit_reset_then_resume(self):
        self.start()
        self.core.latch_fault("MOTION_TIMEOUT")
        self.core.handle({"cmd": "disconnect"})
        self.update_until(lambda: self.core.job is None)
        self.core.handle({"cmd": "connect", "port": "/dev/test"})
        self.update_until(lambda: self.core.link is not None)
        self.assertTrue(self.core.fault)
        self.assertTrue(self.s.paused)
        with self.assertRaises(ValueError): self.core.handle({"cmd": "resume"})
        self.update_until(lambda: not self.core.job)
        self.core.handle({"cmd": "reset_fault"})
        self.update_until(lambda: not self.core.job)
        self.assertFalse(self.core.fault)
        self.assertTrue(self.s.paused)  # Reset does not restart clocks/play.
        self.core.handle({"cmd": "resume"})
        self.update_until(lambda: not self.core.job)
        self.assertFalse(self.s.paused)

    def test_fault_during_motion_sends_stop_and_ignores_late_done(self):
        self.computer_turn()
        self.link.finish.clear()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertTrue(self.link.entered.wait(1))
        self.link.events.put(Frame("FAULT", None, "MOTION_TIMEOUT"))
        self.update_until(lambda: self.core.motion_job is None)
        self.assertIn("STOP", self.link.commands)
        self.assertEqual(self.s.game.move_history, ["e2e4"])
        self.assertTrue(self.s.paused)
        self.assertTrue(self.core.fault)

    def test_no_runtime_opt_in_and_no_calibration_block_motion(self):
        self.computer_turn()
        self.core.automatic_motion = False
        with self.assertRaises(ValueError): self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertNotIn("ARM", self.link.commands)
        self.core.automatic_motion = True
        self.link.calibrated = False
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.update_until(lambda: self.core.motion_job is None)
        self.assertNotIn("ARM", self.link.commands)
        self.assertTrue(self.core.fault)

    def test_ack_is_not_motion_completion(self):
        self.link.motion_reply = "ACK"
        with self.assertRaisesRegex(ValueError, "completion"):
            execute_motion(self.link, "e2e4", threading.Event())
        self.assertIn("STOP", self.link.commands)
        self.assertNotIn("SNAPSHOT", self.link.commands)

    def test_clock_or_internal_pause_stops_motion(self):
        self.computer_turn()
        self.link.finish.clear()
        self.core.handle({"cmd": "execute_computer", "move": "e7e5"})
        self.assertTrue(self.link.entered.wait(1))
        self.s.pause("Time expired")
        self.update_until(lambda: self.core.motion_job is None)
        self.assertIn("STOP", self.link.commands)
        self.assertEqual(self.s.game.move_history, ["e2e4"])


if __name__ == "__main__": unittest.main()
````

## S71 — esp32/tests/esp32_core_tests.c

Snapshot/subsystem: Relevant software verification source (no physical proof). Original lines **1–351**. SHA-256: `2fe42a3212ca57ce031aa132d8f55516b59ae511ee738b744ae2cda387ecabbd`.

Definitions (original line numbers): `write_pin` L13; `read_pin` L16; `pulse` L29; `leds` L37; `emit` L40; `init` L45; `cmd` L52; `ticks` L53; `contains` L56; `test_board` L58; `test_scan_covers_all_64_squares` L72; `sensor_lines` L92; `test_sensor_traces_use_the_accepted_frame` L98; `test_protocol` L148; `test_live_inputs_do_not_drive_sensor_outputs` L168; `test_fresh_raw_diagnostics_and_unchanged_stable_frames` L181; `arm` L214; `test_motion` L215; `test_watchdogs` L230; `test_ambiguous_and_led_mapping` L248; `test_spec_timing_and_power_defaults` L261; `test_fresh_snapshot_fault_latch_and_guidance` L311; `main` L342.

````c
#include "scb_core.h"
#include "board_pins.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    bool pins[SCB_GPIO_COUNT], board[64], fail_pulse;
    unsigned x_pulses, y_pulses, renders;
    char output[65536];
    size_t used;
} Fake;
static bool write_pin(void *v, unsigned pin, bool high) {
    Fake *f = v; assert(pin < SCB_GPIO_COUNT); f->pins[pin] = high; return true;
}
static bool read_pin(void *v, unsigned pin) {
    Fake *f = v;
    const unsigned columns[] = SCB_COLUMN_PINS;
    unsigned col = 0;
    while (col < 8 && columns[col] != pin) ++col;
    assert(col < 8);
    unsigned row = (unsigned)f->pins[SCB_PIN_ROW_A0] |
                   ((unsigned)f->pins[SCB_PIN_ROW_A1] << 1) |
                   ((unsigned)f->pins[SCB_PIN_ROW_A2] << 2);
    /* Model the measured sensor behavior independently of firmware polarity:
       a placed magnet produces a HIGH digital output. */
    return f->board[row * 8 + col];
}
static bool pulse(void *v, unsigned pin) {
    Fake *f = v;
    assert(!f->pins[SCB_PIN_MOTOR_EN]);
    if (f->fail_pulse) return false;
    if (pin == SCB_PIN_X_STEP) ++f->x_pulses;
    else { assert(pin == SCB_PIN_Y_STEP); ++f->y_pulses; }
    return true;
}
static bool leds(void *v, const ScbLedGrid *grid) {
    Fake *f = v; assert(grid); ++f->renders; return true;
}
static void emit(void *v, const char *s) {
    Fake *f = v; size_t n = strlen(s); assert(n && s[n - 1] == '\n');
    assert(n + f->used < sizeof(f->output));
    memcpy(f->output + f->used, s, n + 1); f->used += n;
}
static void init(ScbCore *c, Fake *f) {
    memset(f, 0, sizeof(*f));
    assert(scb_core_init(c, (ScbIo){.ctx = f, .write = write_pin, .read = read_pin,
        .pulse = pulse, .show_leds = leds, .emit = emit}, 1));
    assert(f->pins[SCB_PIN_MOTOR_EN] && !f->pins[SCB_PIN_MAGNET]);
    assert(!c->active_low);
}
static void cmd(ScbCore *c, const char *s, int64_t now) { scb_core_feed(c, s, strlen(s), now); }
static void ticks(ScbCore *c, int64_t start, int count) {
    for (int i = 1; i <= count; ++i) scb_core_tick(c, start + i * 1000);
}
static void contains(Fake *f, const char *s) { if (!strstr(f->output, s)) { fprintf(stderr, "Missing %s\n%s", s, f->output); assert(0); } }

static void test_board(void) {
    ScbCore c; Fake f; init(&c, &f);
    f.board[0] = f.board[63] = f.board[12] = true;
    ticks(&c, 1, 30);
    assert(c.board_ready); contains(&f, "BOARD 8000000000001001\n");
    f.board[12] = false; ticks(&c, 30001, 30); contains(&f, "EVENT LIFT e2\n");
    f.board[28] = true; ticks(&c, 60001, 30); contains(&f, "EVENT MOVE e2e4\n");
    cmd(&c, "@4 SCAN\n", 91000); contains(&f, "ACK 4 SCAN\n");
    cmd(&c, "@5 RAW\n", 92000); contains(&f, "RAW 8000000010000001\n");
    cmd(&c, "POLARITY LOW\n", 93000); assert(!c.board_ready);
    ticks(&c, 93000, 30); assert(c.stable[1] && !c.stable[0]);
    cmd(&c, "POLARITY HIGH\n", 124000);
    ticks(&c, 124000, 30); assert(!c.stable[1] && c.stable[0]);
}
static void test_scan_covers_all_64_squares(void) {
    ScbCore c; Fake f; init(&c, &f);
    int64_t now = 1;
    for (unsigned square = 0; square < 64; ++square) {
        memset(f.board, 0, sizeof(f.board));
        f.board[square] = true;
        ticks(&c, now, 40);
        now += 40000;
        assert(c.board_ready);
        for (unsigned other = 0; other < 64; ++other)
            assert(c.stable[other] == (other == square));
        char expected[40];
        snprintf(expected, sizeof(expected), "BOARD %016llX\n", 1ULL << square);
        contains(&f, expected);
    }
    memset(f.board, 0, sizeof(f.board));
    ticks(&c, now, 40);
    for (unsigned square = 0; square < 64; ++square) assert(!c.stable[square]);
    contains(&f, "BOARD 0000000000000000\n");
}
static unsigned sensor_lines(const Fake *f) {
    unsigned count = 0;
    const char *cursor = f->output;
    while ((cursor = strstr(cursor, "SENSOR ")) != NULL) { ++count; cursor += 7; }
    return count;
}
static void test_sensor_traces_use_the_accepted_frame(void) {
    ScbCore c; Fake f; init(&c, &f);
    f.board[7] = f.board[16] = true; /* h1 and a3. */
    ticks(&c, 1, 33);
    assert(c.row != 0); /* The scanner has already switched away from row 0. */
    contains(&f, "SENSOR frame=2 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000001 occupy=0000000000010080 polarity=HIGH\n");
    contains(&f, "mux=010 A0=10:0 A1=9:1 A2=8:0 inputs=10000000 occupy=0000000000010080 polarity=HIGH\n");
    assert(sensor_lines(&f) == 2); /* Only occupied rows are reported. */

    f.used = 0; f.output[0] = '\0';
    f.board[7] = false; f.board[63] = true;
    ticks(&c, 33001, 40);
    assert(c.sensor_trace_pending && sensor_lines(&f) == 0);
    ticks(&c, 73001, 160);
    assert(!c.sensor_trace_pending && sensor_lines(&f) == 3);
    contains(&f, "mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000000 occupy=8000000000010000 polarity=HIGH\n");
    contains(&f, "mux=111 A0=10:1 A1=9:1 A2=8:1 inputs=00000001 occupy=8000000000010000 polarity=HIGH\n");

    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@55 SCAN\n", 233500);
    assert(sensor_lines(&f) == 8); /* SCAN includes all rows and bypasses rate limiting. */
    contains(&f, "BOARD 8000000000010000\n");
    contains(&f, "ACK 55 SCAN\n");

    f.used = 0; f.output[0] = '\0';
    memset(f.board, 0, sizeof(f.board));
    ticks(&c, 233001, 40);
    assert(sensor_lines(&f) == 0 && c.sensor_trace_pending);
    contains(&f, "BOARD 0000000000000000\n");
    ticks(&c, 273001, 180);
    assert(sensor_lines(&f) == 2 && !c.sensor_trace_pending);
    contains(&f, "mux=111 A0=10:1 A1=9:1 A2=8:1 inputs=00000000 occupy=0000000000000000 polarity=HIGH\n");

    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@56 SCAN\n", 454000);
    assert(sensor_lines(&f) == 8); /* Empty board still has eight raw input rows. */
    contains(&f, "mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000000 occupy=0000000000000000 polarity=HIGH\n");

    f.used = 0; f.output[0] = '\0';
    f.board[0] = true;
    cmd(&c, "POLARITY LOW\n", 455000);
    ticks(&c, 455000, 30);
    contains(&f, "inputs=10000000 occupy=FFFFFFFFFFFFFFFE polarity=LOW\n");
    assert(sensor_lines(&f) == 8);
    const char *start = f.output, *end;
    while ((end = strchr(start, '\n')) != NULL) {
        assert((size_t)(end - start) < SCB_LINE_CAPACITY);
        start = end + 1;
    }
}
static void test_protocol(void) {
    ScbCore c; Fake f; init(&c, &f);
    contains(&f, "HELLO SCB_MASTER_PCB_V3_S3 1\n");
    cmd(&c, "@6 STATUS\n", 50); contains(&f, "polarity=HIGH fault=NONE\n");
    cmd(&c, "@7 PI", 100); cmd(&c, "NG\r\n", 200); contains(&f, "ACK 7 PING\n");
    cmd(&c, "@8 LED a1 20 0 0\n", 300); assert(c.leds.pixels[0].red == 20);
    unsigned renders = f.renders;
    cmd(&c, "@9 LED a1 256 0 0\n", 400); assert(f.renders == renders);
    contains(&f, "ERR 9 COMMAND_OR_ARGS\n");
    cmd(&c, "@10 LED_CLEAR extra\n", 500); assert(f.renders == renders);
    cmd(&c, "@11 SET_STEPS 0\n@12 SET_STEPS 9999999999999999999999\n", 600);
    assert(!c.steps_per_tile);
    char longline[300]; memset(longline, 'X', sizeof(longline));
    scb_core_feed(&c, longline, sizeof(longline), 700);
    cmd(&c, "MAGNET ON\n@13 STATUS\n", 800);
    assert(!c.magnet); contains(&f, "ERR 0 LINE_DROPPED\n"); contains(&f, "STATUS 13");
    const char nul[] = "MAGNET ON\0\n";
    scb_core_feed(&c, nul, sizeof(nul)-1, 900); assert(!c.magnet);
    cmd(&c, "@-1 ARM\n", 1000); assert(!c.armed);
}
static void test_live_inputs_do_not_drive_sensor_outputs(void) {
    ScbCore c; Fake f; init(&c, &f);
    bool pins_before[SCB_GPIO_COUNT];
    memcpy(pins_before, f.pins, sizeof(pins_before));
    cmd(&c, "@41 INPUTS\n", 100);
    contains(&f, "STATUS 41 inputs=00000000\n");
    f.board[0] = f.board[7] = true;
    cmd(&c, "@42 INPUTS\n", 200);
    contains(&f, "STATUS 42 inputs=10000001\n");
    assert(!memcmp(pins_before, f.pins, sizeof(pins_before)));
    assert(!c.armed && !c.moving && !c.magnet);
    assert(!c.board_ready); /* No frame/debounce needed for live electrical inputs. */
}
static void test_fresh_raw_diagnostics_and_unchanged_stable_frames(void) {
    ScbCore c; Fake f; init(&c, &f);
    ticks(&c, 1, 10);
    assert(c.scan_frames == 1 && !c.board_ready);
    cmd(&c, "@60 RAW TRACE\n", 10002); /* RAW works before debounce first confirms. */
    contains(&f, "SENSOR_RAW frame=1 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=00000000 occupy=0000000000000000 polarity=HIGH\n");
    contains(&f, "ACK 60 RAW\n");
    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@63 RAW\n", 10003);
    contains(&f, "RAW 0000000000000000\n");
    assert(!strstr(f.output, "SENSOR_RAW")); /* Automated sampling is not flooded. */
    ticks(&c, 10001, 20);
    assert(c.board_ready && c.stable_frame == c.scan_frames && c.scan_frames == 3);
    size_t used = f.used;
    ticks(&c, 30001, 20);
    assert(c.stable_frame == 5 && f.used == used); /* Fresh observation, no duplicate events. */

    f.board[0] = true;
    ticks(&c, 50001, 10);
    assert(c.scan_frames == 6 && c.stable_frame == 5 && !c.stable[0]);
    assert(c.raw_frame[0]); /* A changed, unconfirmed input is visible separately. */
    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@61 RAW TRACE\n", 60002);
    contains(&f, "RAW 0000000000000001\n");
    contains(&f, "SENSOR_RAW frame=6 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=10000000 occupy=0000000000000001 polarity=HIGH\n");

    f.board[0] = false;
    ticks(&c, 60001, 2); /* Row0 of the next, incomplete scan has changed again. */
    assert(c.sampled_inputs[0] == 0 && c.raw_inputs[0] == 1);
    f.used = 0; f.output[0] = '\0';
    cmd(&c, "@62 RAW TRACE\n", 62002);
    contains(&f, "SENSOR_RAW frame=6 mux=000 A0=10:0 A1=9:0 A2=8:0 inputs=10000000 occupy=0000000000000001 polarity=HIGH\n");
}
static void arm(ScbCore *c) { cmd(c, "PING\nARM\nSET_STEPS 3\nORIGIN a1\n", 1000); assert(c->armed && c->origin_valid); }
static void test_motion(void) {
    ScbCore c; Fake f; init(&c, &f);
    cmd(&c, "@1 MOVE a1 b1\n", 10); contains(&f, "ERR 1 NOT_ARMED\n");
    arm(&c); cmd(&c, "@2 GOTO b1\n", 2000); ticks(&c, 2000, 45);
    assert(f.x_pulses == 3 && !f.y_pulses && c.x == 3);
    assert(!c.moving && f.pins[SCB_PIN_MOTOR_EN]); contains(&f, "DONE 2 MOTION\n");
    cmd(&c, "@3 MOVE a1 a2\n", 49000); contains(&f, "ERR 3 SOURCE_NOT_ALIGNED\n");
    cmd(&c, "@4 MOVE b1 b2\n", 50000); assert(c.magnet && !f.pins[SCB_PIN_MOTOR_EN]);
    ticks(&c, 50000, 150); assert(f.y_pulses == 3 && !c.moving && !c.magnet);
    contains(&f, "DONE 4 MOTION\n");
    cmd(&c, "HOME\n", 201000); contains(&f, "NO_HOME_SWITCHES");
    cmd(&c, "@5 GOTO h8\n@6 STOP\n", 202000);
    assert(!c.armed && !c.moving && !c.origin_valid && !c.magnet && f.pins[SCB_PIN_MOTOR_EN]);
    contains(&f, "ERR 5 STOPPED\n"); contains(&f, "ACK 6 STOP\n");
}
static void test_watchdogs(void) {
    ScbCore c; Fake f; init(&c, &f); arm(&c);
    cmd(&c, "@21 MOVE a1 h8\n", 2000);
    /* Late PING does not rescue stale armed/motion state. */
    cmd(&c, "@22 PING\n", 3000000);
    assert(!c.armed && !c.moving && !c.magnet && f.pins[SCB_PIN_MOTOR_EN]);
    contains(&f, "ERR 21 LINK_TIMEOUT\n");
    init(&c, &f); arm(&c); cmd(&c, "MAGNET ON\n", 2000);
    for (int i = 1; i <= 6; ++i) {
        cmd(&c, "PING\n", i * 1000000);
        if (i < 5) cmd(&c, "MAGNET ON\n", i * 1000000);
        scb_core_tick(&c, i * 1000000);
    }
    assert(!c.magnet && !c.armed); contains(&f, "FAULT MAGNET_TIMEOUT\n");
    init(&c, &f); arm(&c); f.fail_pulse = true;
    cmd(&c, "GOTO b1\n", 2000); scb_core_tick(&c, 4000);
    assert(!c.moving && !c.armed && f.pins[SCB_PIN_MOTOR_EN]); contains(&f, "FAULT GPIO\n");
}
static void test_ambiguous_and_led_mapping(void) {
    ScbMoveTracker t; ScbBoardEvent e; bool b[64] = {0};
    b[4] = b[7] = true; scb_move_tracker_initialize(&t);
    assert(!scb_move_tracker_process(&t, b, &e));
    b[4] = b[7] = false; b[5] = b[6] = true;
    assert(!scb_move_tracker_process(&t, b, &e)); assert(e.kind == SCB_EVENT_AMBIGUOUS);
    ScbLedGrid g; scb_led_grid_init(&g);
    assert(scb_led_index(&g, 0) == 0 && scb_led_index(&g, 8) == 15);
    assert(scb_led_set_square(&g, 64, (ScbRgb){0}) == -1);
    assert(scb_led_mark_move(&g, 12, 28, true) == 0);
    assert(g.pixels[scb_led_index(&g, 12)].blue == 20);
    assert(g.pixels[scb_led_index(&g, 28)].green == 20);
}
static void test_spec_timing_and_power_defaults(void) {
    ScbCore c; Fake f; init(&c, &f);
    /* 1 ms control schedule: full frames arrive at 8, 18, 28 ... ms. */
    ticks(&c, 1, 1000);
    assert(c.scan_frames == 100 && c.frame_us == 10000 && c.max_frame_us == 10000);
    assert(c.scan_misses == 0 && c.debounce_us == 10000);
    f.board[12] = true;
    ticks(&c, 1000001, 30);
    assert(c.stable[12] && c.debounce_us == 10000);
    cmd(&c, "@31 TIMING\n", 1030002);
    contains(&f, "TIMING 31 frames=103 frame_us=10000 max_us=10000 misses=0 debounce_us=10000\n");
    cmd(&c, "LED a1 255 100 40\n", 1030003);
    assert(c.leds.pixels[0].red == SCB_LED_CHANNEL_LIMIT);
    assert(c.leds.pixels[0].green == SCB_LED_CHANNEL_LIMIT);
    assert(c.leds.pixels[0].blue == SCB_LED_CHANNEL_LIMIT);
    cmd(&c, "@32 PLATFORM\n", 1030004); contains(&f, "ERR 32 UNAVAILABLE\n");
    /* A delayed schedule must be measured, not reported as the target rate. */
    ticks(&c, 1100001, 30);
    assert(c.scan_misses > 0 && c.max_frame_us >= SCB_SCAN_LIMIT_US);
    /* Sensor/LED traffic while moving still advances complete scan frames. */
    init(&c, &f); arm(&c);
    cmd(&c, "GOTO h8\n", 2000);
    for (int i = 1; i <= 200; ++i) {
        if (i % 5 == 0) cmd(&c, "LED a1 10 0 0\n", 2000 + i * 1000);
        scb_core_tick(&c, 2000 + i * 1000);
    }
    assert(c.scan_frames >= 19 && c.scan_misses == 0);
    const unsigned columns[] = SCB_COLUMN_PINS;
    const unsigned expected_columns[] = {13,14,4,5,11,12,6,7};
    assert(!memcmp(columns, expected_columns, sizeof(columns)));
    assert(SCB_PIN_ROW_A0 == 10 && SCB_PIN_ROW_A1 == 9 && SCB_PIN_ROW_A2 == 8);
    assert(SCB_PIN_UART_TX == 17 && SCB_PIN_UART_RX == 18);
    assert(SCB_PIN_LED == 21 && SCB_PIN_MAGNET == 33 && SCB_PIN_MOTOR_EN == 38);
    assert(SCB_PIN_X_STEP == 35 && SCB_PIN_X_DIR == 34);
    assert(SCB_PIN_Y_STEP == 37 && SCB_PIN_Y_DIR == 36);
    assert(SCB_PIN_PCB_TEST == 46);

    const unsigned pins[] = {SCB_PIN_LED, SCB_PIN_ROW_A0, SCB_PIN_ROW_A1, SCB_PIN_ROW_A2,
        13,14,4,5,11,12,6,7,SCB_PIN_UART_TX,SCB_PIN_UART_RX,SCB_PIN_MAGNET,
        SCB_PIN_X_STEP,SCB_PIN_X_DIR,SCB_PIN_Y_STEP,SCB_PIN_Y_DIR,SCB_PIN_MOTOR_EN,
        SCB_PIN_USB_DM,SCB_PIN_USB_DP};
    for (unsigned i = 0; i < sizeof(pins)/sizeof(pins[0]); ++i) {
        assert(pins[i] < SCB_GPIO_COUNT);
        /* No nonexistent pins 22..25, external flash 26..32 or boot straps. */
        assert(!(pins[i] >= 22 && pins[i] <= 32));
        assert(pins[i] != 0 && pins[i] != 3 && pins[i] != 45 && pins[i] != 46);
        for (unsigned j = i + 1; j < sizeof(pins)/sizeof(pins[0]); ++j)
            assert(pins[i] != pins[j]);
    }
}
static void test_fresh_snapshot_fault_latch_and_guidance(void) {
    ScbCore c; Fake f; init(&c, &f);
    ticks(&c, 1, 30);
    cmd(&c, "@80 SNAPSHOT\n", 30002);
    assert(c.snapshot_pending && !strstr(f.output, "SNAPSHOT 80"));
    unsigned frames = c.scan_frames;
    ticks(&c, 30002, 8);
    assert(c.snapshot_pending); /* One fresh frame cannot pass debounce. */
    ticks(&c, 38002, 20);
    assert(!c.snapshot_pending && c.scan_frames >= frames + SCB_DEBOUNCE_SCANS);
    contains(&f, "SNAPSHOT 80 occupy=0000000000000000");
    cmd(&c, "GUIDE 8000000000000001\n", 60000);
    for (unsigned q = 0; q < 64; ++q) {
        ScbRgb v = c.leds.pixels[scb_led_index(&c.leds, q)];
        assert(!v.red && !v.blue && v.green == ((q == 0 || q == 63) ? 20 : 0));
    }
    cmd(&c, "GUIDE 0000000000000000\n", 60001);
    for (unsigned q = 0; q < 64; ++q) assert(!c.leds.pixels[q].green);
    cmd(&c, "@81 GUIDE xxxx\n", 60002); contains(&f, "ERR 81 COMMAND_OR_ARGS");
    cmd(&c, "@82 SNAPSHOT\n", 60003);
    scb_core_fault(&c, "TEST_MOTION");
    assert(!c.snapshot_pending); contains(&f, "ERR 82 TEST_MOTION");
    cmd(&c, "PING\nSTATUS\n@83 ARM\nSTOP\n", 60004);
    contains(&f, "fault=TEST_MOTION"); contains(&f, "ERR 83 FAULT_LATCHED");
    assert(!strcmp(c.fault, "TEST_MOTION"));
    cmd(&c, "CLEAR_FAULT\n", 60005);
    assert(!c.fault[0] && !c.armed && !c.origin_valid && !c.magnet);
    c.origin_valid = true; c.steps_per_tile = 20;
    cmd(&c, "IDLE\n", 60006);
    assert(c.origin_valid && !c.armed && !c.magnet);
}
int main(void) {
    test_board(); test_scan_covers_all_64_squares();
    test_sensor_traces_use_the_accepted_frame();
    test_protocol(); test_live_inputs_do_not_drive_sensor_outputs();
    test_fresh_raw_diagnostics_and_unchanged_stable_frames();
    test_motion(); test_watchdogs(); test_ambiguous_and_led_mapping();
    test_spec_timing_and_power_defaults();
    test_fresh_snapshot_fault_latch_and_guidance();
    puts("ESP32-S3 PCB V3 portable-core tests passed (simulated GPIO): sensing, framing, outputs, motion, watchdogs.");
}
````

## S72 — esp32/tests/motor_control_tests.c

Snapshot/subsystem: Relevant software verification source (no physical proof). Original lines **1–264**. SHA-256: `a16dc3f0ec6b4f73c3ab4fdd76e96753ef7bb0816d91a44e64b1d24319dcb5cc`.

Definitions (original line numbers): `write_pin` L19; `output` L43; `config` L48; `init` L53; `reference` L59; `finish` L63; `position` L72; `test_startup_and_calibration` L77; `test_cartesian_and_independent_motors` L97; `test_all_mappings_and_dda` L115; `test_limits_stop_and_failures` L138; `test_intermediate_limits` L170; `test_timing_and_profile` L181; `feed` L213; `contains` L216; `bench_init` L217; `bench_arm` L221; `test_bench_protocol_and_watchdogs` L225; `main` L259.

````c
#include "scb/motor_control.h"
#include "motor_bench.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

/* Simulation values ONLY. They do not describe our mechanism or a GPIO map. */
static const ScbMotorPins pins = {.step = {0, 1}, .dir = {2, 3}, .enable = 4};
typedef struct {
    bool pin[5];
    int fail_pin;
    bool fail_high;
    unsigned writes, rises[2], falls[2];
    int64_t now, changed[5], rise_time[4096];
    unsigned rise_events;
    char output[65536];
} Fake;
static bool write_pin(void *ctx, unsigned pin, bool high) {
    Fake *f = ctx; assert(pin < 5);
    if (!f->writes++) assert(pin == pins.enable && high);
    if ((int)pin == f->fail_pin && high == f->fail_high) return false;
    if (pin < 2 && f->pin[pin] != high) {
        if (high) {
            assert(!f->pin[pins.enable]);
            assert(f->now - f->changed[pin] >= SCB_MOTOR_EDGE_US);
            assert(f->now - f->changed[pins.dir[pin]] >= SCB_MOTOR_EDGE_US);
            if (f->rise_events == 0 || f->rise_time[f->rise_events - 1] != f->now) {
                assert(f->rise_events < 4096);
                f->rise_time[f->rise_events++] = f->now;
            }
            ++f->rises[pin];
        } else {
            /* An emergency disable may truncate the final pulse. */
            assert(f->pin[pins.enable] || f->now - f->changed[pin] >= SCB_MOTOR_EDGE_US);
            ++f->falls[pin];
        }
    }
    if (f->pin[pin] != high) f->changed[pin] = f->now;
    f->pin[pin] = high;
    return true;
}
static void output(void *ctx, const char *s) {
    Fake *f = ctx;
    assert(strlen(f->output) + strlen(s) < sizeof(f->output));
    strcat(f->output, s);
}
static ScbMotorConfig config(void) {
    return (ScbMotorConfig){.map = {{1, 1}, {1, -1}}, .steps_per_mm = {10, 10},
        .min_mm = {-20, -20}, .max_mm = {20, 20},
        .speed_mm_s = 10, .acceleration_mm_s2 = 20, .poll_period_us = 1000};
}
static void init(ScbMotor *m, Fake *f, const ScbMotorConfig *c) {
    memset(f, 0, sizeof(*f)); f->fail_pin = -1;
    assert(scb_motor_init(m, (ScbMotorIo){f, write_pin}, pins, c, 0) == SCB_MOTOR_OK);
    assert(f->pin[pins.enable] && !f->pin[0] && !f->pin[1]);
    assert(!m->enabled && !m->referenced && !m->moving && !f->rises[0] && !f->rises[1]);
}
static void reference(ScbMotor *m) {
    assert(scb_motor_enable(m) == SCB_MOTOR_OK);
    assert(scb_motor_reference(m, 0, 0) == SCB_MOTOR_OK);
}
static void finish(ScbMotor *m, Fake *f) {
    unsigned calls = 0;
    while (m->moving) {
        f->now += m->config.poll_period_us;
        assert(scb_motor_tick(m, f->now) == SCB_MOTOR_OK);
        assert(++calls < 100000);
    }
    assert(!f->pin[0] && !f->pin[1] && m->enabled && m->referenced);
}
static void position(ScbMotor *m, double x, double y) {
    double actual_x, actual_y;
    assert(scb_motor_position(m, &actual_x, &actual_y) == SCB_MOTOR_OK);
    assert(fabs(actual_x - x) < 1e-9 && fabs(actual_y - y) < 1e-9);
}
static void test_startup_and_calibration(void) {
    ScbMotor m; Fake f; ScbMotorConfig c = config(); init(&m, &f, &c);
    assert(scb_motor_move_to(&m, 1, 1, 0) == SCB_MOTOR_DISABLED);
    assert(scb_motor_enable(&m) == SCB_MOTOR_OK);
    assert(scb_motor_move_to(&m, 1, 1, 0) == SCB_MOTOR_REFERENCE);
    for (unsigned i = 0; i < 7; ++i) {
        c = config();
        if (i == 0) c.map[0][0] = 0;
        if (i == 1) c.map[1][1] = 1; /* Singular, not CoreXY. */
        if (i == 2) c.steps_per_mm[0] = 0;
        if (i == 3) c.speed_mm_s = NAN;
        if (i == 4) c.acceleration_mm_s2 = -1;
        if (i == 5) c.min_mm[1] = c.max_mm[1];
        if (i == 6) c.poll_period_us = 0;
        assert(scb_motor_stop(&m) == SCB_MOTOR_OK);
        assert(scb_motor_init(&m, (ScbMotorIo){&f, write_pin}, pins, &c, f.now) == SCB_MOTOR_CONFIG);
        assert(f.pin[pins.enable] && !f.pin[0] && !f.pin[1]);
        assert(scb_motor_enable(&m) == SCB_MOTOR_CONFIG);
    }
}
static void test_cartesian_and_independent_motors(void) {
    ScbMotor m; Fake f; ScbMotorConfig c = config(); init(&m, &f, &c); reference(&m);
    assert(scb_motor_move_to(&m, 1, 0, f.now) == SCB_MOTOR_OK);
    assert(f.pin[pins.dir[0]] && f.pin[pins.dir[1]]);
    finish(&m, &f); position(&m, 1, 0);
    assert(f.rises[0] == 10 && f.rises[1] == 10);
    assert(scb_motor_move_to(&m, 1, 1, f.now) == SCB_MOTOR_OK);
    assert(f.pin[pins.dir[0]] && !f.pin[pins.dir[1]]);
    finish(&m, &f); position(&m, 1, 1);
    assert(f.rises[0] == 20 && f.rises[1] == 20);
    assert(scb_motor_move_to(&m, 0, 0, f.now) == SCB_MOTOR_OK);
    finish(&m, &f); position(&m, 0, 0);
    assert(f.rises[0] == 40 && f.rises[1] == 20); /* Diagonal: A only. */
    assert(scb_motor_move_motors(&m, 0, 10, f.now) == SCB_MOTOR_OK);
    finish(&m, &f); position(&m, 0.5, -0.5);
    assert(f.rises[0] == 40 && f.rises[1] == 30);
    assert(f.rises[0] == f.falls[0] && f.rises[1] == f.falls[1]);
}
static void test_all_mappings_and_dda(void) {
    for (int ax = -1; ax <= 1; ax += 2) for (int ay = -1; ay <= 1; ay += 2)
        for (int bx = -1; bx <= 1; bx += 2) {
            ScbMotor m; Fake f; ScbMotorConfig c = config();
            c.map[0][0] = ax; c.map[0][1] = ay;
            c.map[1][0] = bx; c.map[1][1] = -ax * bx * ay;
            init(&m, &f, &c); reference(&m);
            assert(scb_motor_move_to(&m, 0.7, -0.2, 0) == SCB_MOTOR_OK);
            finish(&m, &f); position(&m, 0.7, -0.2);
            assert(m.position[0] == ax * 7 - ay * 2);
            assert(m.position[1] == bx * 7 - c.map[1][1] * 2);
            assert(scb_motor_move_to(&m, 0, 0, f.now) == SCB_MOTOR_OK);
            finish(&m, &f); position(&m, 0, 0);
        }
    ScbMotor m; Fake f; ScbMotorConfig c = config(); c.steps_per_mm[1] = 20;
    init(&m, &f, &c); reference(&m);
    assert(scb_motor_move_to(&m, 0.8, 0.2, 0) == SCB_MOTOR_OK);
    finish(&m, &f); position(&m, 0.8, 0.2);
    assert(f.rises[0] == 10 && f.rises[1] == 12);
    /* Absolute rounding must not accumulate relative rounding drift. */
    assert(scb_motor_move_to(&m, 0.81, 0.21, f.now) == SCB_MOTOR_OK);
    finish(&m, &f); position(&m, 0.8, 0.2);
}
static void test_limits_stop_and_failures(void) {
    ScbMotor m; Fake f; ScbMotorConfig c = config(); init(&m, &f, &c); reference(&m);
    assert(scb_motor_move_to(&m, 21, 0, 0) == SCB_MOTOR_LIMIT);
    assert(scb_motor_move_to(&m, NAN, 0, 0) == SCB_MOTOR_LIMIT);
    assert(scb_motor_move_motors(&m, INT32_MAX, 0, 0) == SCB_MOTOR_LIMIT);
    assert(!m.moving && !f.rises[0]);
    assert(scb_motor_move_to(&m, 2, 1, 0) == SCB_MOTOR_OK);
    assert(scb_motor_reference(&m, 1, 1) == SCB_MOTOR_BUSY);
    assert(scb_motor_profile(&m, 1, 1) == SCB_MOTOR_BUSY);
    assert(scb_motor_move_to(&m, 0, 0, 0) == SCB_MOTOR_BUSY);
    f.now = m.rise_at_us; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK);
    unsigned pulses = f.rises[0] + f.rises[1]; assert(pulses);
    assert(scb_motor_stop(&m) == SCB_MOTOR_OK);
    f.now += 100000; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK);
    assert(f.rises[0] + f.rises[1] == pulses && !m.referenced && f.pin[pins.enable]);
    reference(&m);
    assert(scb_motor_move_to(&m, 1, 0, f.now) == SCB_MOTOR_OK);
    f.fail_pin = (int)pins.step[1]; f.fail_high = true;
    f.now = m.rise_at_us;
    assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_GPIO);
    assert(!m.moving && !m.referenced && f.pin[pins.enable] && !f.pin[0] && !f.pin[1]);
    assert(scb_motor_enable(&m) == SCB_MOTOR_CONFIG);
    /* Falling STEP write failure and disable failure are also surfaced. */
    init(&m, &f, &c); reference(&m);
    assert(scb_motor_move_to(&m, 1, 0, 0) == SCB_MOTOR_OK);
    f.now = m.rise_at_us; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK);
    f.fail_pin = 0; f.fail_high = false; f.now += 1000;
    assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_GPIO);
    assert(f.pin[pins.enable] && !f.pin[1] && !m.referenced);
    f.fail_pin = (int)pins.enable; f.fail_high = true;
    assert(scb_motor_stop(&m) == SCB_MOTOR_GPIO);
}
static void test_intermediate_limits(void) {
    ScbMotor m; Fake f; ScbMotorConfig c = config();
    c.steps_per_mm[1] = 20; c.min_mm[1] = 0;
    init(&m, &f, &c); reference(&m);
    /* Rounded endpoint is inside, but unequal motor scales can make the first
     * DDA event cross the lower Y boundary. It must stop BEFORE that pulse. */
    assert(scb_motor_move_to(&m, 1, 0, 0) == SCB_MOTOR_OK);
    f.now = m.rise_at_us;
    assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_LIMIT);
    assert(!f.rises[0] && !f.rises[1] && !m.referenced && f.pin[pins.enable]);
}
static void test_timing_and_profile(void) {
    ScbMotor m; Fake f; ScbMotorConfig c = config(); init(&m, &f, &c); reference(&m);
    assert(scb_motor_move_to(&m, 10, 0, 0) == SCB_MOTOR_OK);
    int64_t first = m.rise_at_us;
    f.now = first - 1; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK);
    assert(!f.rises[0]);
    f.now = first; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK);
    assert(f.rises[0] == 1);
    assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK); /* Same time cannot shorten HIGH. */
    assert(f.pin[0]);
    f.now += 4; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK); assert(f.pin[0]);
    ++f.now; assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK); assert(!f.pin[0]);
    finish(&m, &f);
    assert(f.rise_events == 100);
    int64_t early = f.rise_time[1] - f.rise_time[0];
    int64_t middle = f.rise_time[50] - f.rise_time[49];
    int64_t late = f.rise_time[99] - f.rise_time[98];
    assert(early > middle && late > middle);
    assert(f.now >= 1500000); /* 10 mm, 10 mm/s, 20 mm/s2 trapezoid. */
    assert(scb_motor_profile(&m, 1e5, 1e6) == SCB_MOTOR_OK);
    unsigned before = f.rise_events;
    assert(scb_motor_move_to(&m, 0, 0, f.now) == SCB_MOTOR_OK);
    finish(&m, &f);
    for (unsigned i = before + 1; i < f.rise_events; ++i)
        assert(f.rise_time[i] - f.rise_time[i - 1] >= 2000);
    assert(scb_motor_move_to(&m, 1, 0, f.now) == SCB_MOTOR_OK);
    f.now += 1000000; before = f.rises[0];
    assert(scb_motor_tick(&m, f.now) == SCB_MOTOR_OK);
    assert(f.rises[0] == before + 1); /* Delayed tick emits one event, no burst. */
    assert(scb_motor_tick(&m, f.now - 1) == SCB_MOTOR_TIME);
    assert(!m.referenced && !m.enabled);
}
static void feed(ScbMotorBench *b, Fake *f, const char *cmd, int64_t now) {
    f->now = now; scb_motor_bench_feed(b, cmd, strlen(cmd), now);
}
static void contains(Fake *f, const char *text) { assert(strstr(f->output, text)); }
static void bench_init(ScbMotorBench *b, Fake *f) {
    memset(f, 0, sizeof(*f)); f->fail_pin = -1;
    scb_motor_bench_init(b, (ScbMotorIo){f, write_pin}, pins, output, f);
}
static void bench_arm(ScbMotorBench *b, Fake *f) {
    feed(b, f, "MAP 1 1 1 -1\nSCALE 10 10\nLIMITS -20 20 -20 20\nPROFILE 10 20\nPING\nARM\nORIGIN 0 0\n", f->now);
    assert(b->motor.enabled && b->motor.referenced);
}
static void test_bench_protocol_and_watchdogs(void) {
    ScbMotorBench b; Fake f; bench_init(&b, &f);
    feed(&b, &f, "@1 ARM\nPING\n@2 ARM\n", 1000);
    contains(&f, "ERR 1 PING_REQUIRED\n"); contains(&f, "ERR 2 CALIBRATE_FIRST\n");
    assert(f.pin[pins.enable] && !f.rises[0]);
    feed(&b, &f, "MAP 1 1 1 1\nSCALE nan 10\nLIMITS 1 0 0 1\nPROFILE 0 1\n", 1000);
    assert(b.configured == 0);
    bench_arm(&b, &f);
    feed(&b, &f, "@3 GO", 2000); feed(&b, &f, "TO 1 0\r\n", 2000);
    contains(&f, "ACK 3 MOTION\n");
    for (int i = 3; b.motor.moving; ++i) {
        f.now = i * 1000; scb_motor_bench_tick(&b, f.now); assert(i < 2000);
    }
    contains(&f, "DONE 3 MOTION\n"); position(&b.motor, 1, 0);
    feed(&b, &f, "@4 JOG B -1\n@5 STOP\n", f.now);
    contains(&f, "ERR 4 STOPPED\n"); contains(&f, "ACK 5 STOP\n");
    assert(!b.motor.enabled && !b.motor.referenced);
    bench_arm(&b, &f); feed(&b, &f, "@6 GOTO 10 0\n", f.now);
    feed(&b, &f, "@7 PING\n", f.now + SCB_BENCH_LINK_TIMEOUT_US);
    contains(&f, "ERR 6 LINK_TIMEOUT\n"); contains(&f, "FAULT LINK_TIMEOUT\n");
    assert(!b.motor.enabled && !b.motor.referenced);
    bench_arm(&b, &f);
    feed(&b, &f, "@8 GOTO 0 0\n", f.now); contains(&f, "DONE 8 MOTION\n");
    feed(&b, &f, "@9 GOTO 10 0\n", f.now);
    for (unsigned i = 0; i < 30; ++i) feed(&b, &f, "PING\n", f.now + 1000000);
    contains(&f, "ERR 9 MOTION_TIMEOUT\n"); assert(!b.motor.enabled);
    char longline[200]; memset(longline, 'X', sizeof(longline));
    scb_motor_bench_feed(&b, longline, sizeof(longline), f.now);
    feed(&b, &f, "ARM\n", f.now); contains(&f, "ERR 0 LINE_DROPPED\n");
    assert(!b.motor.enabled);
    const char nul[] = "ARM\0\n";
    scb_motor_bench_feed(&b, nul, sizeof(nul) - 1U, f.now); assert(!b.motor.enabled);
    feed(&b, &f, "@-1 ARM\n", f.now); contains(&f, "ERR 0 ID\n");
}
int main(void) {
    test_startup_and_calibration(); test_cartesian_and_independent_motors();
    test_all_mappings_and_dda(); test_limits_stop_and_failures();
    test_intermediate_limits(); test_timing_and_profile(); test_bench_protocol_and_watchdogs();
    puts("CoreXY motor tests passed (simulated GPIO, timing, limits, bench protocol and watchdogs).");
}
````

## S73 — esp32/tests/CMakeLists.txt

Snapshot/subsystem: Relevant software verification source (no physical proof). Original lines **1–35**. SHA-256: `eff24206709697aefba78a54b7d8d611ddb5fe0442dd347a1e21088ff7505ab1`.

````cmake
cmake_minimum_required(VERSION 3.16)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    project(SCB_ESP32_HostTests LANGUAGES C)
    enable_testing()
endif()
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(SCB_ESP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/..")
add_library(scb_board_logic STATIC
    "${SCB_ESP_ROOT}/components/board_logic/src/sensor_matrix.c"
    "${SCB_ESP_ROOT}/components/board_logic/src/led_grid.c"
)
target_include_directories(scb_board_logic PUBLIC "${SCB_ESP_ROOT}/components/board_logic/include")
target_compile_options(scb_board_logic PRIVATE -Wall -Wextra -Werror)
add_executable(esp32_core_tests esp32_core_tests.c "${SCB_ESP_ROOT}/main/scb_core.c")
target_include_directories(esp32_core_tests PRIVATE "${SCB_ESP_ROOT}/main")
target_compile_definitions(esp32_core_tests PRIVATE _POSIX_C_SOURCE=200809L)
target_compile_options(esp32_core_tests PRIVATE -Wall -Wextra -Werror -UNDEBUG)
target_link_libraries(esp32_core_tests PRIVATE scb_board_logic)
set_target_properties(esp32_core_tests PROPERTIES RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_test(NAME esp32_core_tests COMMAND esp32_core_tests)

set(SCB_MOTOR_ROOT "${SCB_ESP_ROOT}/components/motor_control")
set(SCB_MOTOR_BENCH "${SCB_ESP_ROOT}/bench/corexy_s3/main")
add_executable(motor_control_tests motor_control_tests.c
    "${SCB_MOTOR_ROOT}/src/motor_control.c" "${SCB_MOTOR_BENCH}/motor_bench.c")
target_include_directories(motor_control_tests PRIVATE "${SCB_MOTOR_ROOT}/include" "${SCB_MOTOR_BENCH}")
target_compile_definitions(motor_control_tests PRIVATE _POSIX_C_SOURCE=200809L)
target_compile_options(motor_control_tests PRIVATE -Wall -Wextra -Werror -UNDEBUG)
if(UNIX)
    target_link_libraries(motor_control_tests PRIVATE m)
endif()
set_target_properties(motor_control_tests PROPERTIES RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")
add_test(NAME motor_control_tests COMMAND motor_control_tests)
````

## S74 — esp32/tests/run_core_tests.sh

Snapshot/subsystem: Relevant software verification source (no physical proof). Original lines **1–21**. SHA-256: `6b8642f2662d40c0f0667b0fcad5e76ee32de13b7396d8a8840381f220f7b951`.

````sh
#!/bin/sh
set -eu
task_esp=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
task_build=${SCB_TEST_BUILD_DIR:-"${TMPDIR:-/tmp}/scb-core-tests"}
mkdir -p "$task_build"
${CC:-cc} -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Werror \
  -fsanitize="${SCB_SANITIZERS:-undefined}" -g \
  -I "$task_esp/components/board_logic/include" -I "$task_esp/main" \
  "$task_esp/tests/esp32_core_tests.c" "$task_esp/main/scb_core.c" \
  "$task_esp/components/board_logic/src/sensor_matrix.c" \
  "$task_esp/components/board_logic/src/led_grid.c" \
  -o "$task_build/esp32_core_tests"
"$task_build/esp32_core_tests"
${CC:-cc} -std=c17 -D_POSIX_C_SOURCE=200809L -Wall -Wextra -Werror \
  -fsanitize="${SCB_SANITIZERS:-undefined}" -g \
  -I "$task_esp/components/motor_control/include" -I "$task_esp/bench/corexy_s3/main" \
  "$task_esp/tests/motor_control_tests.c" \
  "$task_esp/components/motor_control/src/motor_control.c" \
  "$task_esp/bench/corexy_s3/main/motor_bench.c" \
  -lm -o "$task_build/motor_control_tests"
"$task_build/motor_control_tests"
````

## Exact tracked-file changes made in this task

New `automated_movement_tests.py` is included in full above; the following patch covers tracked source/tests/configuration/documentation. Firmware has no patch.

````diff
diff --git a/pi5/CMakeLists.txt b/pi5/CMakeLists.txt
index d48d756..c8ee309 100644
--- a/pi5/CMakeLists.txt
+++ b/pi5/CMakeLists.txt
@@ -50,8 +50,8 @@ set_target_properties(libchess_adapter_tests PROPERTIES LINKER_LANGUAGE CXX RUNT
 add_test(NAME libchess_adapter_tests COMMAND libchess_adapter_tests)
 find_package(Python3 COMPONENTS Interpreter QUIET)
 if(Python3_Interpreter_FOUND)
-    foreach(test scb_link_tests board_game_tests stockfish_engine_tests stockfish_board_tests openrouter_engine_tests play_mode_tests coaching_tests specification_tests ui_game_tests ui_service_tests ui_hardware_tests pcb_mapping_tests led_diagnostics_tests custom_position_tests user_position_presets_tests guidance_tests player_guidance_tests)
+    foreach(test scb_link_tests board_game_tests stockfish_engine_tests stockfish_board_tests openrouter_engine_tests play_mode_tests coaching_tests specification_tests ui_game_tests ui_service_tests ui_hardware_tests pcb_mapping_tests led_diagnostics_tests custom_position_tests user_position_presets_tests guidance_tests player_guidance_tests automated_movement_tests)
         add_test(NAME ${test} COMMAND ${Python3_EXECUTABLE} "${SCB_PI5_ROOT}/tests/${test}.py")
     endforeach()
-    set_tests_properties(stockfish_board_tests play_mode_tests coaching_tests ui_game_tests ui_service_tests ui_hardware_tests led_diagnostics_tests custom_position_tests user_position_presets_tests guidance_tests player_guidance_tests PROPERTIES ENVIRONMENT "SCB_RULES_LIBRARY=$<TARGET_FILE:scb_rules>")
+    set_tests_properties(stockfish_board_tests play_mode_tests coaching_tests ui_game_tests ui_service_tests ui_hardware_tests led_diagnostics_tests custom_position_tests user_position_presets_tests guidance_tests player_guidance_tests automated_movement_tests PROPERTIES ENVIRONMENT "SCB_RULES_LIBRARY=$<TARGET_FILE:scb_rules>")
 endif()
diff --git a/pi5/app/ui_game.py b/pi5/app/ui_game.py
index d8b3462..ba300e3 100644
--- a/pi5/app/ui_game.py
+++ b/pi5/app/ui_game.py
@@ -58,6 +58,7 @@ class GameSession:
         self.legal_source = ""
         self.legal_destinations = []
         self.ambiguous = False
+        self.automated_movement = False
         self.motion_active = False
         self.motion_move = ""
         self.feedback_command = "LED_CLEAR"
@@ -184,7 +185,7 @@ class GameSession:
 
     def prepare(self, mode, white_id, black_id, human, minutes, guidance=None,
                 coach_white=None, coach_black=None, *, starting_position="traditional", fen=None,
-                guidance_white=None, guidance_black=None, guidance_human=None):
+                guidance_white=None, guidance_black=None, guidance_human=None, automated_movement=False):
         # 检查设置和玩家，准备开局；这里只准备，不创建对局记录。
         if self.active or self.paused:
             raise ValueError("End the current game before preparing another")
@@ -193,6 +194,8 @@ class GameSession:
         if any(value is not None and not isinstance(value, bool)
                for value in (guidance, guidance_white, guidance_black, guidance_human)):
             raise ValueError("Guidance must be on or off")
+        if not isinstance(automated_movement, bool) or (automated_movement and mode != "pvc"):
+            raise ValueError("Automated Movement is an ON/OFF preference for Vs computer only")
         if mode == "coach" and (not isinstance(coach_white, bool) or not isinstance(coach_black, bool)):
             raise ValueError("White and Black must each choose AI coaching ON or OFF")
         if mode == "pvc":
@@ -228,6 +231,7 @@ class GameSession:
                                    "b": bool(guidance) if guidance_black is None else guidance_black}
         elif mode == "pvc":
             self.guidance_sides[human] = bool(guidance_human)
+        self.automated_movement = automated_movement if mode == "pvc" else False
         self.motion_active, self.motion_move = False, ""
         self.feedback_command = "LED_CLEAR"
         self._reset_guidance()
@@ -357,6 +361,14 @@ class GameSession:
             self._observe_guidance()
         self.maybe_search()
 
+    def set_automated_movement(self, enabled):
+        """Preference only: never schedules a motor operation or changes gameplay."""
+        if self.mode != "pvc" or not isinstance(enabled, bool):
+            raise ValueError("Automated Movement is an ON/OFF preference for Vs computer only")
+        if self.motion_active:
+            raise ValueError("Wait for the physical movement to finish before changing this setting")
+        self.automated_movement = enabled
+
     def set_coaching(self, side, enabled):
         # 两个玩家独立决定；关闭一方不会改变另一方的选择。
         if self.mode != "coach" or side not in {"w", "b"} or not isinstance(enabled, bool):
@@ -700,6 +712,7 @@ class GameSession:
                 "guidance_white": self.guidance_sides["w"], "guidance_black": self.guidance_sides["b"],
                 "guidance_human": self.mode == "pvc" and self.guidance_sides[self.human], "human": self.human,
                 "legal_source": self.legal_source,
+                "automated_movement": self.automated_movement,
                 "motion_active": self.motion_active, "motion_move": self.motion_move,
                 "coach_white": self.coaching["w"], "coach_black": self.coaching["b"],
                 "coaching_enabled": self.mode == "coach" and self.game is not None and self.coaching[self.game.fen().split()[1]],
diff --git a/pi5/app/ui_service.py b/pi5/app/ui_service.py
index 6c2efb8..01e1c57 100644
--- a/pi5/app/ui_service.py
+++ b/pi5/app/ui_service.py
@@ -86,6 +86,18 @@ class UiCore:
         self.diagnostic_error = ""
         self.board_barrier = 0.0
 
+    def automatic_movement_readiness(self):
+        """Read-only capability gate, deliberately closed pending hardware review.
+
+        STATUS origin/steps and SCB_AUTOMATIC_MOTION are necessary legacy gates,
+        not evidence of integrated CoreXY, calibration or collision-free paths.
+        No runtime request or environment variable can assert these verifications.
+        """
+        return {"ready": False, "runtime_opt_in": bool(self.automatic_motion),
+                "calibration_verified": False, "path_clearance_verified": False,
+                "motion_integration_verified": False,
+                "reason": "Not ready: hardware setup and movement paths need verification. Follow the manual move instructions."}
+
     def stop_motion(self):
         # STOP uses the short-request worker, so a long MOVE wait cannot delay it.
         if self.motion_job or self.session.motion_active:
@@ -200,7 +212,8 @@ class UiCore:
                                  request.get("coach_white"), request.get("coach_black"),
                                  starting_position=request.get("starting_position", "traditional"), fen=request.get("fen"),
                                  guidance_white=request.get("guidance_white"), guidance_black=request.get("guidance_black"),
-                                 guidance_human=request.get("guidance_human"))
+                                 guidance_human=request.get("guidance_human"),
+                                 automated_movement=request.get("automated_movement", False))
         elif cmd == "scan":
             if not self.link:
                 raise ValueError("Connect the board before scanning")
@@ -208,6 +221,10 @@ class UiCore:
             self.submit("poll", lambda: self.poll_board(diagnostics=True))
         elif cmd == "guidance":
             self.session.set_guidance(request.get("enabled"), side=request.get("side"))
+        elif cmd == "automated_movement":
+            if self.motion_job or (self.stop_job and not self.stop_job.done()):
+                raise ValueError("Wait for physical movement and stopping to finish before changing this setting")
+            self.session.set_automated_movement(request.get("enabled"))
         elif cmd == "coaching":
             self.session.set_coaching(request.get("side"), request.get("enabled"))
         elif cmd == "check":
@@ -253,6 +270,11 @@ class UiCore:
             link = self.link
             self.submit("reset_fault", lambda: reset_fault(link))
         elif cmd == "execute_computer":
+            if not self.session.automated_movement:
+                raise ValueError("Automated Movement is OFF; follow the manual move instructions")
+            readiness = self.automatic_movement_readiness()
+            if not readiness["ready"]:
+                raise ValueError(readiness["reason"])
             if not self.automatic_motion:
                 raise ValueError("Automatic motion is not enabled; execute the move manually")
             if self.fault or not self.link or self.motion_job or self.job:
@@ -494,6 +516,12 @@ class UiCore:
                       "motion_busy": self.motion_job is not None,
                       "led_feedback_pending": self.led_job is not None,
                       "engine_error": self.session.hint_error})
+        readiness = self.automatic_movement_readiness()
+        state.update({"automated_movement_ready": readiness["ready"],
+                      "automated_movement_readiness": readiness,
+                      "automated_movement_status": readiness["reason"] if self.session.automated_movement else "Manual execution.",
+                      "motion_setting_locked": self.session.motion_active or self.motion_job is not None or
+                                               bool(self.stop_job and not self.stop_job.done())})
         state["led_diagnostics"] = self.led_diagnostics.state()
         state["position_presets"] = PRESETS
         expected = None
diff --git a/pi5/tests/ui_hardware_tests.py b/pi5/tests/ui_hardware_tests.py
index 9247377..7923110 100644
--- a/pi5/tests/ui_hardware_tests.py
+++ b/pi5/tests/ui_hardware_tests.py
@@ -7,6 +7,7 @@ import tempfile
 import threading
 import time
 import unittest
+from unittest.mock import patch
 
 sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
 from board_game import expected_occupancy
@@ -62,6 +63,17 @@ class HardwareFlowTests(unittest.TestCase):
         self.store.db.executescript("INSERT INTO players(name) VALUES('White'); INSERT INTO players(name) VALUES('Black');")
         self.link = Mcu()
         self.core = UiCore(self.store, link_factory=lambda _: self.link, automatic_motion=True)
+        # Software-only integration fixture: exercise the existing post-readiness
+        # DONE/snapshot/fault workflow. Production readiness stays closed; the new
+        # automated_movement_tests separately verify that real gate cannot be bypassed.
+        original_readiness = self.core.automatic_movement_readiness
+        def verified_fixture():
+            result = original_readiness()
+            result.update(ready=True)
+            return result
+        readiness_patch = patch.object(self.core, "automatic_movement_readiness", side_effect=verified_fixture)
+        readiness_patch.start()
+        self.addCleanup(readiness_patch.stop)
         self.core.link = self.link
         self.core.last_ports = self.core.last_poll = self.core.now()
         self.s = self.core.session
@@ -92,6 +104,7 @@ class HardwareFlowTests(unittest.TestCase):
 
     def computer_turn(self):
         self.start("pvc")
+        self.s.set_automated_movement(True)
         self.s.maybe_search = lambda **_: None
         self.s.on_board(expected_occupancy(self.s.game.fen(), "e2e4"))
         self.s.commit("e2e4", explicit=True)
diff --git a/pi5/ui/README.md b/pi5/ui/README.md
index 0dbe5a7..eb38c75 100644
--- a/pi5/ui/README.md
+++ b/pi5/ui/README.md
@@ -41,7 +41,9 @@ Pages omit the team-name header, LOCAL UI badge and physical-board footer.
 
 Manual execution remains the default. In computer mode, open **Computer move / instructions** and follow the real Stockfish move manually. Instructions describe removals, moving a second piece and replacing a pawn where required. Replacement acceptance requires both matching occupancy and explicit confirmation of the specified piece.
 
-For a separately calibrated and hardware-verified mechanism, launch the service with `SCB_AUTOMATIC_MOTION=1` to expose **Execute automatically** for simple computer moves only. It requires a valid origin/steps declaration, then sends GOTO and MOVE through the existing MCU interface. Human moves are blocked until both DONE and a newly requested matching SNAPSHOT arrive. A mismatch, interruption or fault pauses the game without recording the computer move. No automatic capture, collision avoidance, CoreXY conversion or homing is supplied by this interface; these need separate hardware/motion integration. Tests use simulated actuators only.
+**Automated Movement** is a separate Vs computer preference in New game and Current game, default OFF for a new game. It applies to either human color and all starting positions, independently of Human Player Guidance. Changing it never starts motion, changes the position or interrupts a movement in progress. ON currently displays **Not ready. Use manual computer-move instructions.** The backend execution gate remains closed pending verified motor integration, calibration and collision-free paths, even with the legacy `SCB_AUTOMATIC_MOTION=1` opt-in. Keep executing computer moves manually.
+
+The existing future execution interfaces remain: validate a simple computer move, check calibration/status, approach with GOTO, transfer with MOVE, wait for DONE, request a new SNAPSHOT and commit only if expected occupancy matches. Failures stop/pause without retry or acceptance. Captures, castling, en passant and promotion remain manual; no path planning or firmware algorithm was added. Motion integration regressions use a clearly labelled, test-only readiness fixture and simulated actuators; production readiness cannot be enabled by a UI request or environment flag.
 
 Faults survive USB reconnection. Resolve the physical cause, then use **Board test → Sensor Test → Reset fault**. The service checks safe idle outputs, a cleared MCU fault latch and fresh matching occupancy. Reset does not resume play; press **Resume** separately. It invalidates the carriage reference, which must be declared again before another automatic move. Firmware without SNAPSHOT/CLEAR_FAULT support cannot pass reset/resume verification.
 
diff --git a/pi5/ui/src/scb_ui.c b/pi5/ui/src/scb_ui.c
index b7fb00b..012d7f0 100644
--- a/pi5/ui/src/scb_ui.c
+++ b/pi5/ui/src/scb_ui.c
@@ -23,7 +23,7 @@ typedef enum {
     A_USE_PLAYER, A_PREPARE, A_CHECK, A_VERIFIED, A_START, A_PAUSE, A_END,
     A_CONFIRM_END, A_HINT, A_CONFIRM_MOVE, A_PROMOTE, A_CONNECT,
     A_HISTORY_PAGE, A_REVIEW, A_REVIEW_STEP, A_GUIDANCE, A_SCAN, A_SQUARE, A_CONFIRM_COMPUTER, A_COACH, A_COACH_RETRY,
-    A_RESET_FAULT, A_EXECUTE_COMPUTER, A_ROTATE_DIAGNOSTICS, A_QUIT,
+    A_RESET_FAULT, A_EXECUTE_COMPUTER, A_AUTOMATED_MOVEMENT, A_ROTATE_DIAGNOSTICS, A_QUIT,
     A_LED_OPEN, A_LED_START, A_LED_PAUSE, A_LED_RESUME, A_LED_STOP, A_LED_RESTART,
     A_LED_COLOR, A_LED_SQUARE, A_LED_CLEAR, A_LED_PATTERN,
     A_POSITION_KIND, A_CUSTOM_PIECE, A_CUSTOM_SQUARE, A_CUSTOM_CLEAR, A_CUSTOM_STANDARD,
@@ -55,7 +55,7 @@ static struct {
     /* 界面中的临时选择；真正的对局状态由 Python 后台确认。 */
     int mode, human, minutes, pick_side, port_index, history_offset, review_return;
     ScbPlayer white, black;
-    bool verified, show_hint, ending, review_pending, reconnecting, guidance[2], human_guidance;
+    bool verified, show_hint, ending, review_pending, reconnecting, guidance[2], human_guidance, automated_movement;
     int selected_square, coach[2], diagnostic_rotation;
     int64_t review_id, review_ply, review_total;
     char instruction_move[8];
@@ -69,7 +69,7 @@ static lv_obj_t *piece_images[64], *sensor_tiles[64], *custom_tiles[64], *setup_
 static uint64_t setup_expected;
 static lv_obj_t *coaching_buttons[2], *coaching_text, *coaching_retry;
 static lv_obj_t *guidance_buttons[3], *scan_button, *sensor_detail, *sensor_timing, *computer_confirm;
-static lv_obj_t *fault_reset_button, *automatic_button;
+static lv_obj_t *fault_reset_button, *automatic_button, *automation_setting, *automation_notice;
 static char local_notice[256], port_options[1600];
 static unsigned last_changes;
 static uint32_t last_live_refresh;
@@ -206,7 +206,7 @@ static void shell(const char *title, const char *subtitle) {
     coaching_buttons[0] = coaching_buttons[1] = coaching_text = coaching_retry = NULL;
     for(int i = 0; i < 3; ++i) guidance_buttons[i] = NULL;
     scan_button = sensor_detail = sensor_timing = computer_confirm = NULL;
-    fault_reset_button = automatic_button = NULL;
+    fault_reset_button = automatic_button = automation_setting = automation_notice = NULL;
     memset(sensor_tiles, 0, sizeof(sensor_tiles));
     memset(custom_tiles, 0, sizeof(custom_tiles));
     memset(setup_tiles, 0, sizeof(setup_tiles));
@@ -320,9 +320,12 @@ static void setup(void) {
             lv_obj_set_style_text_font(control, font(20), 0);
         }
     } else if(config.mode == 1) {
-        lv_obj_t *control = button(root(), config.human_guidance ? "Human Player Guidance: ON" : "Human Player Guidance: OFF",
-                                  32, 1010, 656, 64, false, "setup-guidance-human", A_GUIDANCE, 2, NULL);
-        lv_obj_set_style_text_font(control, font(24), 0);
+        lv_obj_t *control = button(root(), config.human_guidance ? "Human Player\nGuidance: ON" : "Human Player\nGuidance: OFF",
+                                  32, 1010, 320, 64, false, "setup-guidance-human", A_GUIDANCE, 2, NULL);
+        lv_obj_set_style_text_font(control, font(20), 0);
+        control = button(root(), config.automated_movement ? "Automated Movement:\nON" : "Automated Movement:\nOFF",
+                         368, 1010, 320, 64, false, "setup-automated-movement", A_AUTOMATED_MOVEMENT, 0, NULL);
+        lv_obj_set_style_text_font(control, font(20), 0);
     } else if(config.mode == 2)
         text(root(), "Online AI advice is optional for each player.", 32, 1020, 656, 20, MUTED);
     status_label = text(root(), "", 32, 1084, 656, 20, RED);
@@ -538,15 +541,15 @@ static void active_game(void) {
     lv_obj_t *info = box(root(), 32, 590, 656, 310, PAPER, 24);
     text(info, "GAME STATUS / MOVE FEEDBACK", 24, 20, 608, 20, MUTED);
     /* 多个错误格子可上下滚动查看，不能用省略号截掉恢复指引。 */
-    lv_obj_t *feedback = box(info, 24, 76, 608, 160, PAPER, 0);
+    char mode[16];
+    ui_json_text(&bridge, bridge.state, "$.mode", mode, sizeof(mode));
+    lv_obj_t *feedback = box(info, 24, 76, 608, !strcmp(mode, "pvc") ? 100 : 160, PAPER, 0);
     lv_obj_add_flag(feedback, LV_OBJ_FLAG_SCROLLABLE);
     lv_obj_set_scroll_dir(feedback, LV_DIR_VER);
     lv_obj_set_scrollbar_mode(feedback, LV_SCROLLBAR_MODE_AUTO);
     status_label = text(feedback, "", 0, 0, 608, 24, INK);
     lv_obj_set_height(status_label, LV_SIZE_CONTENT);
     lv_label_set_long_mode(status_label, LV_LABEL_LONG_WRAP);
-    char mode[16];
-    ui_json_text(&bridge, bridge.state, "$.mode", mode, sizeof(mode));
     if(!strcmp(mode, "coach")) {
         for(int i = 0; i < 2; ++i) {
             coaching_buttons[i] = button(info, "", 24+i*312, 248, 296, 48, false,
@@ -556,9 +559,13 @@ static void active_game(void) {
         hint_button = button(root(), "AI coaching", 32, 940, 208, 80, false, "ai-coaching", A_NAV, UI_COACHING, "coaching");
         lv_obj_set_style_text_font(hint_button, font(24), 0);
     } else if(!strcmp(mode, "pvc")) {
-        guidance_buttons[2] = button(info, "Human Player Guidance: OFF", 24, 248, 608, 48, false,
+        guidance_buttons[2] = button(info, "Human Player Guidance: OFF", 24, 184, 608, 48, false,
                                      "game-guidance-human", A_GUIDANCE, 2, NULL);
         lv_obj_set_style_text_font(guidance_buttons[2], font(20), 0);
+        automation_setting = button(info, "Automated Movement: OFF", 24, 248, 608, 48, false,
+                                    "game-automated-movement", A_AUTOMATED_MOVEMENT, 0, NULL);
+        lv_obj_set_style_text_font(automation_setting, font(20), 0);
+        automation_notice = text(root(), "Manual execution.", 32, 904, 656, 20, MUTED);
     } else {
         for(int i = 0; i < 2; ++i) {
             guidance_buttons[i] = button(info, i ? "Black Guidance: OFF" : "White Guidance: OFF",
@@ -686,6 +693,7 @@ static void instructions(void) {
         snprintf(lines+used, sizeof(lines)-used, "%d. %s\n\n", i+1, step);
     }
     text(card, lines[0] ? lines : "Waiting for a validated computer move.", 24, 32, 608, 28, INK);
+    automation_notice = text(root(), "", 32, 954, 656, 20, MUTED);
     status_label = text(root(), "", 32, 976, 656, 24, MUTED);
     lv_obj_set_height(status_label, 104);
     lv_label_set_long_mode(status_label, LV_LABEL_LONG_DOT);
@@ -1053,7 +1061,8 @@ static void refresh_live(void) {
             button_value(computer_confirm, value);
         } else lv_obj_add_flag(computer_confirm, LV_OBJ_FLAG_HIDDEN);
         disable(computer_confirm, !active || paused || !known || !replacement_needed || state_flag("$.restore") || !state_flag("$.computer_action.placement_matches"));
-        bool automatic = state_flag("$.automatic_motion_enabled") && state_flag("$.computer_action.automatic_eligible");
+        bool automatic = state_flag("$.automated_movement") && state_flag("$.automated_movement_ready") &&
+                         state_flag("$.automatic_motion_enabled") && state_flag("$.computer_action.automatic_eligible");
         if(automatic) lv_obj_remove_flag(automatic_button, LV_OBJ_FLAG_HIDDEN);
         else lv_obj_add_flag(automatic_button, LV_OBJ_FLAG_HIDDEN);
         disable(automatic_button, !online || !active || paused || !state_flag("$.synced") || state_flag("$.motion_busy") || state_flag("$.usb_busy"));
@@ -1061,6 +1070,13 @@ static void refresh_live(void) {
     }
     if(current == UI_BOARD_TEST || current == UI_LED_TEST || is_led_page(current)) refresh_led_page();
     if(current == UI_REVIEW && error[0]) label_value(review_move, error);
+    if(automation_setting) {
+        button_value(automation_setting, state_flag("$.automated_movement") ? "Automated Movement: ON" : "Automated Movement: OFF");
+        disable(automation_setting, !online || !active || state_flag("$.motion_setting_locked"));
+    }
+    if(automation_notice)
+        label_value(automation_notice, state_flag("$.automated_movement") && !state_flag("$.automated_movement_ready") ?
+                    "Not ready. Use manual computer-move instructions." : "Manual execution.");
     char board_fault[256];
     if((current == UI_BOARD_SETUP || current == UI_GAME || current == UI_DIAGNOSTICS || current == UI_INSTRUCTIONS) && ui_json_text(&bridge, bridge.state, "$.fault", board_fault, sizeof(board_fault)) && board_fault[0])
         snprintf(message, sizeof(message), "Fault: %.150s. Resolve it; Board Test > Reset fault, then Resume.", board_fault);
@@ -1075,6 +1091,7 @@ static void click(lv_event_t *event) {
         /* 交给主循环正常退出，继续执行窗口、数据库及后台清理。 */
         case A_QUIT: quit_requested = true; break;
         case A_NAV:
+            if(!strcmp(hit.id, "new-game")) config.automated_movement = false;
             if(hit.value == UI_PROFILES && current == UI_HOME) config.pick_side = -1;
             scb_ui_show((UiScreen)hit.value);
             if(hit.value == UI_HISTORY) request_history();
@@ -1145,8 +1162,8 @@ static void click(lv_event_t *event) {
             config.show_hint = config.mode == 2;
             char quoted_fen[450];
             if(!ui_json_quote(&bridge, position.fen, quoted_fen, sizeof(quoted_fen))) break;
-            if(command("{\"cmd\":\"prepare\",\"mode\":\"%s\",\"white_id\":%" PRId64 ",\"black_id\":%" PRId64 ",\"human\":\"%s\",\"minutes\":%d,\"guidance_white\":%s,\"guidance_black\":%s,\"guidance_human\":%s,\"coach_white\":%s,\"coach_black\":%s,\"starting_position\":\"%s\",\"fen\":%s}",
-                mode_codes[config.mode], config.white.id, config.black.id, config.human ? "b" : "w", config.minutes, config.guidance[0] ? "true" : "false", config.guidance[1] ? "true" : "false", config.human_guidance ? "true" : "false",
+            if(command("{\"cmd\":\"prepare\",\"mode\":\"%s\",\"white_id\":%" PRId64 ",\"black_id\":%" PRId64 ",\"human\":\"%s\",\"minutes\":%d,\"guidance_white\":%s,\"guidance_black\":%s,\"guidance_human\":%s,\"automated_movement\":%s,\"coach_white\":%s,\"coach_black\":%s,\"starting_position\":\"%s\",\"fen\":%s}",
+                mode_codes[config.mode], config.white.id, config.black.id, config.human ? "b" : "w", config.minutes, config.guidance[0] ? "true" : "false", config.guidance[1] ? "true" : "false", config.human_guidance ? "true" : "false", config.mode == 1 && config.automated_movement ? "true" : "false",
                 config.coach[0] == 1 ? "true" : "false", config.coach[1] == 1 ? "true" : "false", position.custom ? "custom" : "traditional", quoted_fen)) scb_ui_show(UI_BOARD_SETUP);
             break;
         }
@@ -1172,6 +1189,12 @@ static void click(lv_event_t *event) {
             break;
         case A_COACH_RETRY: command("{\"cmd\":\"hint\"}"); break;
         case A_HINT: config.show_hint = true; command("{\"cmd\":\"hint\"}"); break;
+        case A_AUTOMATED_MOVEMENT:
+            if(current == UI_SETUP) {
+                config.automated_movement = !config.automated_movement;
+                scb_ui_show(UI_SETUP);
+            } else command("{\"cmd\":\"automated_movement\",\"enabled\":%s}", state_flag("$.automated_movement") ? "false" : "true");
+            break;
         case A_GUIDANCE:
             if(current == UI_SETUP) {
                 if(hit.value == 2) config.human_guidance = !config.human_guidance;
@@ -1490,11 +1513,14 @@ bool scb_ui_smoke_test(void) {
         if(hits[i].value != 2) return false;
         ++guidance_count;
     }
-    if(guidance_count != 1 || config.human_guidance) return false;
+    if(guidance_count != 1 || config.human_guidance || config.automated_movement) return false;
+    if(!press("setup-automated-movement") || !config.automated_movement || config.human_guidance) return false;
     if(!press("setup-guidance-human") || !config.human_guidance || !press("side-black") || !config.human_guidance) return false;
     lv_refr_now(NULL);
-    if(!label_bounds(root()) || !press("side-white") || !press("setup-guidance-human") || config.human_guidance) return false;
+    if(!config.automated_movement || !label_bounds(root()) || !press("side-white") || !press("setup-guidance-human") || config.human_guidance) return false;
+    if(!press("setup-automated-movement") || config.automated_movement) return false;
     if(!press("mode-pvp") || config.guidance[0] || config.guidance[1]) return false;
+    for(unsigned i=0;i<hit_count;++i) if(hits[i].action == A_AUTOMATED_MOVEMENT) return false;
     if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
     if(!press("setup-guidance-black") || !config.guidance[0] || !config.guidance[1]) return false;
     lv_refr_now(NULL);
@@ -1544,6 +1570,7 @@ bool scb_ui_smoke_test(void) {
     }
     scb_ui_show(UI_SETUP);
     if(!press("mode-coach") || config.coach[0] != -1 || config.coach[1] != -1) return false;
+    for(unsigned i=0;i<hit_count;++i) if(hits[i].action == A_AUTOMATED_MOVEMENT) return false;
     if(!press("prepare") || current != UI_SETUP || !strstr(lv_label_get_text(status_label), "each choose")) return false;
     if(!press("coach-white-on") || !press("coach-black-off") || config.coach[0] != 1 || config.coach[1] != 0) return false;
     lv_refr_now(NULL);
@@ -1778,9 +1805,11 @@ bool scb_ui_service_test(void) {
     /* Verify PvC setup serialization for both selected human colors, without
      * starting another game or asking the emulator to impersonate gameplay. */
     if(!press("back") || !press("back") || !press("new-game") || !press("mode-computer")) return false;
+    if(!press("setup-automated-movement") || !config.automated_movement) return false;
     if(!press("setup-guidance-human") || !press("side-black") || !config.human_guidance || !press("prepare")) return false;
     if(!wait_json(bridge.state, "$.mode", "pvc") || !wait_json(bridge.state, "$.human", "b") ||
        !wait_json(bridge.state, "$.guidance_human", "1") || state_flag("$.guidance_white")) return false;
+    if(!state_flag("$.automated_movement") || state_flag("$.automated_movement_ready")) return false;
     if(!press("back") || !press("side-white") || !config.human_guidance || !press("prepare")) return false;
     if(!wait_json(bridge.state, "$.human", "w") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance_black")) return false;
     if(!press("back") || !press("setup-guidance-human") || !press("prepare") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
@@ -1800,6 +1829,12 @@ bool scb_ui_service_test(void) {
     if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position") ||
        !wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game") ||
        !wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
+    if(!state_flag("$.automated_movement") || state_flag("$.automated_movement_ready") || !automation_setting ||
+       !strstr(lv_label_get_text(automation_notice), "Not ready")) return false;
+    if(!press("game-automated-movement") || !wait_json(bridge.state, "$.automated_movement", "0") ||
+       state_flag("$.guidance_human")) return false;
+    if(!press("game-automated-movement") || !wait_json(bridge.state, "$.automated_movement", "1") ||
+       state_flag("$.guidance_human") || state_flag("$.automated_movement_ready")) return false;
     if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "1") ||
        !state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
     if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
````
