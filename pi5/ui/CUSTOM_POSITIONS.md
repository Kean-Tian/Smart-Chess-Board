# Traditional and Custom starting positions

Custom Mode is a normal product feature in **New game**, independent of Two players / Vs computer / With coaching. Traditional remains the default after application startup. Starting-position changes never replace an active or paused game; end it through the normal workflow first.

## Rebuild and launch on the final Raspberry Pi 5

Close the old application with Quit Game. Do not run a second controller or serial terminal. From the repository root on the Pi desktop:

```sh
sh pi5/ui/setup.sh
sh pi5/start.sh ui
```

Rebuild **both** rules/backend and UI for this update; a C-UI-only rebuild is insufficient because Custom Mode adds a native rules API. `setup.sh` uses the existing Python/SDL2/SQLite/rules dependencies and builds the Pi binaries. No firmware flashing, automatic motor opt-in, new serial connection or database reset is required. Do not copy Mac binaries/virtual environments to the Pi.

For an isolated normal UI library without affecting actual players/records:

```sh
SCB_PLAYER_DB="$HOME/.local/share/scb/custom-practice.sqlite3" sh pi5/start.sh ui
```

Create players in that library through the existing Players page. This is optional isolation, not a special demo application.

## Touchscreen workflow: Basic Knight Practice

1. Create/select normal player profiles, then open **New game → Custom Mode → Presets**.
2. Select **Basic Knight Practice** (description: *Practice knight movement and basic chess rules with widely spaced pieces.*). This loads the complete position into the editor:

   ```text
   K6k/8/8/8/8/8/P7/6N1 w - - 0 1
   ```

   White king a8, white pawn a2, white knight g1, black king h8. The pieces are widely spaced for physical sensor practice. White to move, no castling, no en passant, halfmove 0, fullmove 1. No manual editor placement or FEN typing is needed. Preset selection remains editable.
3. Press **Continue to game settings**. The production native rules engine validates the position before continuing. Choose Two players, Vs computer or With coaching, players/human side, clock and existing mode-specific guidance/coaching settings. Two players offers independent White/Black Guidance and local Stockfish hints; Vs computer offers human-only Guidance and its offline Stockfish opponent; Coaching retains independent optional online advice. These settings apply equally to edited, imported, built-in and user-saved positions.
4. Press **Set up the board**. The target diagram shows the actual selected position. Place those four physical pieces, with all other squares empty. Connect the existing ESP32 port through the usual connection control.
5. **Pieces / differences** lists all 64 logical squares in eight pages with required piece/color and missing/unexpected occupancy. It updates with available sensor data; unavailable sensing is never treated as an empty square. Use this to resolve mismatches. The logical board orientation and firmware square names are unchanged.
6. Return and press **Check position**. It requests the existing SCAN/STATUS workflow. Start remains gated on fresh matching occupancy plus **I verified piece types and colors**. Hall sensing does not identify piece types/colors; verify those on the real board yourself. Changing the draft or preparing a different FEN invalidates old readiness/confirmation.
7. Press **Start game**. Play any legal move, not a scripted sequence. For example g1e2, g1f3, g1h3, a2a3 or a2a4 are available from the starting position, but their availability is calculated by libchess. An illegal move follows the existing rejection/restoration path; clocks, turns and accepted records use the ordinary GameSession transaction flow. No preset-specific move/LED/error response is hardcoded.
8. End the game normally. Open **History**, select the saved game and review Previous/Next. Ply zero is the saved custom initial FEN; later positions are the actual accepted saved positions.

## Manual editor and FEN import

- Palette **W K/Q/R/B/N/P**, **B K/Q/R/B/N/P** and **Erase** selects a piece; tapping a board square places/replaces/removes it. The board reuses the game/replay renderer, with the same orientation as Board / Sensor Test: rows 8-1 from top to bottom and columns a-h from left to right.
- **Clear Board** resets to an empty draft, White to move, rights `-`, en passant `-`, halfmove 0, fullmove 1. It must be completed/validated before use. The built-in Standard Starting Position preset loads the full orthodox standard FEN including its castling rights. Placing a king/rook on its home square never grants castling rights by itself.
- The removed White/Black and Advanced controls no longer have hidden page/action code. Starting side, castling rights and counters remain part of imported/loaded FEN and are preserved by editing and saving. Import FEN can set these fields; Clear Board uses its existing defaults.
- **Import FEN** accepts all six fields using the on-screen keyboard (or the existing desktop paste path). A failed import shows an error and preserves the prior editor board. Successful import updates placement and every FEN parameter together.
- **Validate** reports native errors without starting/saving a game. **Continue** validates, then returns to normal game settings. Validation replies include the exact requested FEN and draft revision, so an old reply cannot approve a newer draft.
- Selecting Traditional returns to the standard setup without changing game-mode choices. While running, the application remembers your selected option; a fresh application startup defaults to Traditional.

## Rules integration and supported validity

The bundled libchess already implements `Position::set_fen`, legal generation, check/mate/stalemate and special moves. Its loader is permissive and asserts `valid()` on unsafe input. The new additive C API `scb_rules_create_fen(fen,error,capacity)` first guards the loader and returns a newly owned game or a readable error; it never mutates an existing game. Existing `scb_rules_create()` remains unchanged.

`Game(fen=...)` uses that API; ordinary `Game()` remains the standard game. Malformed syntax errors are distinguished from position-consistency errors. Guards cover rank widths/symbols, six fields, color, king counts/adjacency/nonmoving king in check, back-rank pawns, impossible piece/promotion counts, duplicate/inconsistent orthodox castling rights, en passant target/rank/just-moved pawn/empty origin and target/halfmove conditions, and numeric counters. The king-safety guard uses bundled libchess attack/move-generation primitives before calling the asserting loader; no second move validator or chess engine is introduced. Active-side check is allowed. Checkmate/stalemate and the existing engine's supported draw conditions can be initial positions; they are saved as completed games atomically with no clock countdown/search.

Input is an ASCII single line up to 200 characters; counters are bounded at 1,000,000 and fullmove must be >=1. Orthodox chess only; no Chess960/variant FEN. Validation checks syntax and local structural consistency, not a full retrograde proof that a position has a legal history from move one. Draw adjudication remains the existing engine behavior (repetition/50-move rule); this feature does not add a new insufficient-material adjudicator.

`GameSession.prepare(..., starting_position="custom", fen=...)` validates before replacing a prepared position. Candidate games for atomic move commits are rebuilt from that **same initial FEN plus accepted history**, retaining repetition history and existing failed-write behavior. Standard preparation/candidates still use the old default constructor. Startup occupancy and invalidation use the selected target instead of a standard-board constant.

Stockfish receives `position fen <initial FEN> moves <accepted history>` for Custom Mode; Traditional retains `position startpos moves ...`. The starting FEN is captured when queuing a search so a later draft cannot change its origin. AI coaching already receives the actual current FEN/legal moves and continues to do so. Motion configuration, eligibility, calibration, serial ownership and safety paths are unchanged.

## Storage, backups and compatibility

**No schema change or database migration is needed.** Existing schema version 2 already stores `initial_fen`, each accepted move/FEN, current FEN, clocks, results and player snapshots. Custom games use those same tables and replay APIs. An additive optional result/reason argument in `GameStore.start` lets an already-terminal starting position be saved in one insert transaction. Existing callers default to the original active-game behavior.

No existing production database was opened by implementation/testing; all executed tests used temporary files. Old standard records remain readable. An older application can still read saved FEN positions, but lacks the new Custom Mode creation UI.

Before deploying, close the application and use SQLite's backup API to an unused filename (rather than copying a live WAL file). For the default Pi database, an optional manual backup is:

```sh
python3 - <<'PY'
from pathlib import Path
import sqlite3, uuid
source = Path.home() / '.local/share/scb/players.sqlite3'
backup = source.with_name('players-before-custom-' + uuid.uuid4().hex + '.sqlite3')
with sqlite3.connect(source.as_uri() + '?mode=ro', uri=True) as src:
    with sqlite3.connect(backup) as dst:
        src.backup(dst)
print(backup)
PY
```

Use your explicitly configured database path instead if applicable. Do not replace/delete the production library during an update. There is no migration to reverse.

## Add another preset / reuse for future isolated diagnostics

Users can now create persistent positions directly with **Save as Preset → My Presets**, including Rename and confirmed Delete, without modifying code. See [User-saved presets](USER_SAVED_PRESETS.md). The following source-catalog instructions are only for developers adding a built-in preset; built-ins remain read-only in the UI.

Add a dictionary to `PRESETS` in `pi5/app/position_presets.py` with a unique stable `id`, readable `name`, `description` and complete orthodox `fen`. Validate it using `validate_position(fen)` and add a catalog/software test. The native Presets page reads the catalog from the existing service and paginates four entries per page; no game-logic or preset-specific UI branch is needed. Restart the application after updating its catalog. Presets are data, not pre-created game records or expected-output scripts.

Future diagnostic code can instantiate **the same** `GameSession` with a `GameStore` in its own isolated directory/database, then call `prepare(..., starting_position="custom", fen=preset_fen)` and the existing physical verification/start workflow. Such sessions must not point at the production library; isolation keeps their records out of real statistics/history. `validate_position(fen)` is a read-only native initialization helper. No new Illegal Move Test or TIDR demo was implemented here.

## Changed files

| File | Purpose |
| --- | --- |
| `pi5/app/position_presets.py` (new) | Normal-product catalog and read-only native validation helper |
| `pi5/rules/src/fen_validation.h` (new) | Safe input/position guards before libchess FEN loading |
| `pi5/rules/src/libchess_adapter.cpp` | Add validated FEN constructor |
| `pi5/rules/include/scb/libchess_adapter.h` | Additive C API declaration |
| `pi5/rules/python/scb_rules.py` | Optional initial FEN; support empty terminal legal-move lists |
| `pi5/app/ui_game.py` | Selected initial FEN, occupancy gates, candidate reconstruction, terminal start and engine snapshot |
| `pi5/app/stockfish_engine.py` | Preserve the custom FEN origin when sending move history |
| `pi5/app/game_store.py` | Optional atomic terminal-game initialization using existing schema |
| `pi5/app/ui_service.py` | Draft validation/invalidation, prepare parameters and preset catalog on existing socket |
| `pi5/ui/src/custom_position_ui.inc` (new) | Native editor, palette, presets, FEN/advanced inputs and physical arrangement/differences |
| `pi5/ui/src/scb_ui.c` | New Game selection, routing/actions, revision handling and native custom integration exercise |
| `pi5/ui/src/scb_ui.h` | Append page IDs and isolated native test entry |
| `pi5/ui/src/ui_bridge.c`, `ui_bridge.h` | Separate draft-validation reply buffer/change flag |
| `pi5/ui/src/main.c` | Explicit isolated custom-service test argument; normal launcher unchanged |
| `pi5/app/ui_launcher.py` | Recognize that isolated test argument without launching a normal service |
| `pi5/tests/custom_position_tests.py` (new) | Rules/session/storage/engine/isolation regression cases |
| `pi5/tests/custom_position_ui_tests.py` (new) | Native-widget → socket → rules/SQLite → PTY-only custom-game integration |
| `pi5/CMakeLists.txt`, `pi5/ui/CMakeLists.txt` | Register the new software suites |
| `pi5/ui/README.md`, `pi5/ui/CUSTOM_POSITIONS.md` (new) | Product workflow, verification, compatibility and scoped rollback documentation |

ESP32 firmware, vendor chess library, schema, normal serial/motion drivers, LED diagnostic module/pages, Sensor Test mapping and existing standalone demos are unchanged. The New Game layout gained starting-position controls; unrelated pages retain their behavior.

## Verification and practical limits

Software tests use real bundled rules and temporary SQLite, with emulated UCI/AI/PTY transport where appropriate. These are not proof of physical sensors, touch, illumination or motors. New native pages are included in the existing 720×1280 widget/text-bounds tests. The integration exercises actual widget selection/editing/erase, preset loading, invalid/valid FEN import, advanced settings, physical occupancy fixtures, actual accepted custom moves, end/save and custom ply-zero replay. Existing native integration still covers Traditional gameplay, Sensor Test and LED diagnostics.

Final executed results and local reproduction commands are recorded below. Pi ARM64/SDL2/touch, final-board mapping/occupancy and actual LEDs require operator verification; real offline Stockfish on the Pi and actual online coaching connectivity also remain hardware/deployment checks. No hardware demo or production service was automatically launched. No physical PASS is claimed.

## Revert only this feature

The working tree was clean at the start. Before any later work, preserve/review the scoped diff for the modified files in the table (`git diff -- pi5/CMakeLists.txt pi5/app/game_store.py pi5/app/stockfish_engine.py pi5/app/ui_game.py pi5/app/ui_launcher.py pi5/app/ui_service.py pi5/rules/include/scb/libchess_adapter.h pi5/rules/python/scb_rules.py pi5/rules/src/libchess_adapter.cpp pi5/ui/CMakeLists.txt pi5/ui/src/main.c pi5/ui/src/scb_ui.c pi5/ui/src/scb_ui.h pi5/ui/src/ui_bridge.c pi5/ui/src/ui_bridge.h pi5/ui/README.md > /tmp/scb-custom-existing.patch`).

If the patch contains only this feature, check with `git apply --reverse --check /tmp/scb-custom-existing.patch`, then reverse that exact reviewed patch with `git apply --reverse /tmp/scb-custom-existing.patch`. Separately archive/remove only the six new files marked above after checking for later work. If committed, prefer reverting a reviewed feature-only commit. Rebuild both native rules and UI afterward. Do not use a repository-wide reset/restore; do not delete databases, revert the previously committed LED work, or flash firmware.

## Executed results — 2026-11-29

| Verification | Actual result |
| --- | --- |
| Root Release rules/host build | Succeeded |
| Root CTest (`build/mode-selection`) | 17/17 groups passed |
| Dedicated custom-position suite | 23/23 cases passed (Release and Debug native libraries) |
| Fresh Debug rules build, assertions enabled | Succeeded; malformed/invalid FEN rejected without process abort |
| Headless native LVGL UI build (`-Wall -Wextra -Werror`) | Succeeded |
| Native UI CTest (`build/led-diagnostics-ui`) | 4/4 groups passed, including Traditional and Custom socket/PTY integration |
| Page layout | All native text/widget bounds passed; New Game/editor/advanced snapshots visually inspected |
| Scoped Git review | `git diff --check` passed; 16 modified existing files and 6 new files, listed above |
| Final Pi/ESP32/touchscreen/physical LED verification | NOT RUN |

The root native-integration case is optional without a UI binary; the separate native CTest explicitly provided the compiled binary and executed both real-widget integrations. SDL2 pointer-input tests are not in this Mac headless build because SDL2 development dependencies are unavailable; the normal Pi installer runs them. The first fresh Mac Debug build needed an explicit SDK C++ header include path (the existing Release cache already had it); this was supplied as a **build-only CMake option**, after which the Debug build and 23 tests passed. No repository toolchain/configuration workaround was added.

Executed local software reproduction (repo root, existing build-only Python environment with pyserial):

```sh
cmake -S . -B build/mode-selection
cmake --build build/mode-selection -j 4
ctest --test-dir build/mode-selection --output-on-failure
cmake -S pi5/ui -B build/led-diagnostics-ui -DSCB_UI_HEADLESS=ON -DPython3_EXECUTABLE="$PWD/build/led-check-venv/bin/python"
cmake --build build/led-diagnostics-ui -j 4
SCB_RULES_LIBRARY="$PWD/build/mode-selection/lib/libscb_rules.dylib" ctest --test-dir build/led-diagnostics-ui --output-on-failure
```

Use `.so` instead of `.dylib` for a Linux rules build. Unix socket/PTY permissions are needed for native integration; the test process and service own only temporary databases/sockets and an emulated serial device. On this Mac the socket integration was run with permission outside the restricted socket sandbox. Optional assertion-enabled Mac check:

```sh
cmake -S pi5 -B build/custom-rules-debug -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS=-isystem/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1
cmake --build build/custom-rules-debug -j 4
SCB_RULES_LIBRARY="$PWD/build/custom-rules-debug/lib/libscb_rules.dylib" python3 -B pi5/tests/custom_position_tests.py
```

## Custom editor alignment and live occupancy borders

Custom Position now uses the exact `diagnostic_square()` mapping from Board / Sensor Test for piece placement, image positions and touch targets. Columns are a-h from left to right and rows are 8-1 from top to bottom, matching that page. FEN storage and game/rules coordinates are unchanged; only the editor display is aligned. Setup, saved-position/review and LED grids now use that same display mapping as well.

With a board already connected through Board / Sensor Test, the editor uses the same backend's fresh 64-square occupancy. A red border marks each missing or unexpected occupied square relative to the **current local draft**, not a previously prepared game position. Borders refresh with backend updates and local edits, and clear when matched. Disconnected, stale, malformed or unknown data clears mismatch borders and explicitly shows unavailable; a valid empty board still produces missing-piece borders. Hall sensors do not verify piece identities/colors.

No second serial reader, motion/LED command or database migration is introduced. Native tests cover all 64 edit/tap/image locations, missing and unexpected pieces, draft edits, matching occupancy and invalid/stale/disconnected data. Socket/PTY integration checks the editor with live backend occupancy while preserving custom setup, move acceptance and saved replay. Physical Pi alignment still needs the four-corner and interior-square check.

### Setup/check page coverage

The subsequent **Set up the board** page (and **Board connection** when reconnecting) now also uses the Sensor Test mapping and a-h / 1-8 display labels. Transparent overlays above piece images mark missing/unexpected occupancy in red. They compare against the exact target FEN drawn on that page: selected custom/standard start, or the last accepted live position during reconnection. This is shared comparison logic with the editor. Valid empty data is compared normally; unavailable/stale/malformed data clears borders and reports unavailable. Readiness and manual piece-identity confirmation gates remain in the backend.

Regression tests cover all 64 setup image/overlay locations, missing and unexpected occupancy, clearing on match/disconnect, and reconnecting against the accepted position rather than the editor draft.

### Continuous feedback and all-board alignment

All UI grids now share the Sensor Test display mapping: custom editing, standard/custom setup, reconnect target, saved/current-position review, and automatic/manual LED test grids. Protocol/FEN/database squares retain their identities; only their screen positions change together.

Editing a draft still clears readiness and piece-identity confirmation, but no longer invalidates a sensor snapshot that is still fresh. It requests another normal background poll. Preparing the actual game still invalidates the previous scan, preserving the start gate. Custom Position includes a Scan now control using the existing backend/USB owner.

Tests cover real PTY -> service -> socket -> editor mismatch arrival and clearing, in addition to 64-cell mapping and unavailable-data cases. `--snapshots DIR` produces explicitly isolated/simulated `custom-mismatch`, `custom-matched`, `custom-unavailable` and `setup-mismatch` renders; normal UI never loads these fixtures. Rendered-pixel inspection confirms borders on the expected two cells in mismatched fixtures and no borders for matched/unavailable fixtures.

### Standard board coordinates

All UI boards use a1 at bottom-left, h1 at bottom-right, a8 at top-left and h8 at top-right. The UI service wraps its real USB link with `board_coordinates.BoardCoordinateLink`: legacy MCU row numbers are reversed once on input and square-bearing LED/motion commands are reversed on output. Sensor detections keep their physical screen cells. FEN, game rules and saved positions retain standard chess coordinates. Direct `scb_link.py` console output continues to show raw MCU numbering. Deploy the Python adapter and UI together; updating only the UI would misalign sensing and targets. No firmware change is required.
