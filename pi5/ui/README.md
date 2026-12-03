# Smart Chess Board touchscreen application

Native **C / LVGL 9.3 / SDL2** UI for Raspberry Pi 5 and the **5-inch Touch Display 2, 720 x 1280 portrait**. A local Python service owns the USB serial connection, authoritative chess rules, Stockfish worker, clocks and SQLite game records. The UI communicates through a private Unix socket; it does not update widgets from background threads.

There are no seed players, invented statistics, sample games or preset hint moves. Players and games are read from SQLite. A static starting-board diagram is a target layout, not a reported sensor measurement. Without fresh hardware data, occupancy is unavailable and Start remains disabled.

## Product builds and optional development checks

Normal `sh pi5/ui/build.sh` builds only the touchscreen application. It excludes embedded UI self-tests, snapshot fixtures and the removed Advanced/turn/Standard/rotation controls. It does not run UI CTest suites. Normal gameplay, FEN import, presets, occupancy borders, LEDs and motor controls are unchanged.

```sh
# Normal UI update, then launch from the Pi desktop:
sh pi5/ui/build.sh && sh pi5/start.sh ui

# Explicit developer build and all applicable UI checks:
sh pi5/ui/build.sh --tests

# Optional offline layout renderer / checks:
sh pi5/ui/build.sh --headless
```

Direct CMake builds enable checks with `-DSCB_UI_DEVELOPER_TOOLS=ON` (OFF by default). Developer-only widget tests and fixtures live in `tests/ui_checks.inc`; Python integration and database tests remain available and are not claimed to be unused. To return to a product binary after checking, run `sh pi5/ui/build.sh` again. Test/snapshot command-line switches require the developer binary and are rejected by a product binary before opening its database.

The existing `pi5/ui/setup.sh` installer still installs dependencies and invokes backend setup, including backend tests. This cleanup changes UI builds only; it does not remove firmware/backend checks. Use `build.sh` for routine UI-only rebuilds once dependencies are installed. Production builds ignore `SCB_UI_TEST_MODE` and always use the real service bridge.

## Install and launch

From the project root on 64-bit Raspberry Pi OS:

```sh
sh pi5/ui/setup.sh
sh pi5/start.sh ui
```

The installer prepares the existing Pi Python environment, compiles the native chess-rules library, verifies the bundled ARM64 Stockfish, installs SQLite/SDL2 development libraries, builds the UI and runs checks. The first installation needs Internet access for apt and pinned LVGL. Completion does not automatically launch the application: use the second command.

The launcher starts the local game service and then the UI. The top-left Quit Game button or Escape closes the UI; the service saves an unfinished active game as interrupted. Only one UI/controller should run at a time. For a smaller desktop window:

```sh
sh pi5/start.sh ui --window
```

After source changes, rerun setup.sh when backend/dependencies changed. For C-only changes use `sh pi5/ui/build.sh`. Use the launcher rather than starting the C binary alone, otherwise the game service is absent.

## First actual game

Custom initial board setup also provides steady placement LEDs: white for a
missing white piece, purple for a missing black piece, and red for an unexpected
occupied square. Matching occupancy turns its LED OFF; piece identity still
requires manual confirmation. See [Custom setup LED guidance](../../docs/CUSTOM_SETUP_LED_GUIDANCE.md)
for ownership, cleanup, power scope and the final-hardware verification procedure.

1. In **Players**, create saved profiles. PvP and Coaching require two different players; PvC needs one human profile.
2. Close any serial terminal using the board. Connect SCB Master PCB V3 (ESP32-S3) to the Pi using a data USB cable and the tested sensor wiring/power supply.
3. Open **New game**. Choose mode, assign actual players, select the human side for PvC, and choose 5 minutes, 10 minutes or no clock. In With coaching, White and Black must each explicitly choose AI coaching ON or OFF; all four combinations, including both OFF, are allowed.
4. Open **Set up the board**. Select the USB serial port at the top and press **Connect board**. The main-menu **Board test → Sensor Test** page can also connect the same board.
5. Arrange the standard starting position and press **Check position**. A fresh matching full-board occupancy frame is required.
6. Confirm the actual piece types and colors, then press **Start game**. Hall occupancy cannot identify piece types. Firmware coordinates are used unchanged; verify physical mapping before gameplay.
7. Play on the physical board. A move advances the game only after legality and matching occupancy checks; accepted moves and clocks are saved transactionally.

The main-menu **Board test → Sensor Test** opens the existing live 64-square occupancy viewer with fixed firmware coordinates. `O` means occupied, a blank means empty, and `?` means unavailable. Tap a square to see its coordinate and state. Red borders identify differences from the current logical position, when one exists. Diagnostic display orientation is separate from firmware and game coordinates.

**Scan now** requests SCAN, STATUS and TIMING through the existing USB owner. It displays the MCU-reported full-board period/debounce interval and the separately measured USB SCAN round trip. Timing is unavailable until reported by the connected firmware; it is never replaced by a preset value. SCAN returns the firmware's latest debounced snapshot, not a guaranteed newly acquired frame. The board grid updates from sensor reports while the game continues; viewing the page does not reset or edit the game. It does not control LEDs, motors or the magnet.

Pages omit the team-name header, LOCAL UI badge and physical-board footer.

Manual execution remains the default. In computer mode, open **Computer move / instructions** and follow the real Stockfish move manually. Instructions describe removals, moving a second piece and replacing a pawn where required. Replacement acceptance requires both matching occupancy and explicit confirmation of the specified piece.

While waiting for a verified computer move to be executed manually, the board
shows its source in blue and destination in green immediately, independently of
Human Player Guidance and the selected human color. The pattern stays during
piece lifting and placement. Illegal-move warnings take priority; restoring the
accepted position restores the still-pending computer instruction. Pause,
disconnection, stale data, diagnostics and actual automatic motion suppress the
pending instruction. LEDs alone never accept a move. Automated Movement ON with
the existing closed readiness gate still uses these manual instructions.

After this change is published, close the current application normally, then
update from the repository directory on the Pi (no firmware flash is needed):

```sh
git pull --ff-only origin main
sh pi5/ui/setup.sh
sh pi5/start.sh ui
```

Physical verification: start Vs computer with Human Player Guidance OFF, confirm
the blue/green squares match **Computer move / instructions** before lifting,
then verify lift, complete placement, illegal execution/restoration and pause.
Repeat with the other human color and a Custom starting position. Software tests
use native rules, temporary databases and simulated inputs; they do not establish
physical LED colors, mapping or illumination timing.

**Automated Movement** is a separate Vs computer preference in New game and Current game, default OFF for a new game. It applies to either human color and all starting positions, independently of Human Player Guidance. Changing it never starts motion, changes the position or interrupts a movement in progress. ON currently displays **Not ready. Use manual computer-move instructions.** The backend execution gate remains closed pending verified motor integration, calibration and collision-free paths, even with the legacy `SCB_AUTOMATIC_MOTION=1` opt-in. Keep executing computer moves manually.

The existing future execution interfaces remain: validate a simple computer move, check calibration/status, approach with GOTO, transfer with MOVE, wait for DONE, request a new SNAPSHOT and commit only if expected occupancy matches. Failures stop/pause without retry or acceptance. Captures, castling, en passant and promotion remain manual; no path planning or firmware algorithm was added. Motion integration regressions use a clearly labelled, test-only readiness fixture and simulated actuators; production readiness cannot be enabled by a UI request or environment flag.

Faults survive USB reconnection. Resolve the physical cause, then use **Board test → Sensor Test → Reset fault**. The service checks safe idle outputs, a cleared MCU fault latch and fresh matching occupancy. Reset does not resume play; press **Resume** separately. It invalidates the carriage reference, which must be declared again before another automatic move. Firmware without SNAPSHOT/CLEAR_FAULT support cannot pass reset/resume verification.

The service sends `GUIDE` for all legal destination squares, `MARK ... LEGAL` for blue source/green destination and `MARK ... ILLEGAL` for red source/destination. Illegal feedback remains until accepted-position restoration. Turning guidance off does not clear an illegal warning. Preparation and game completion send LED_CLEAR; periodic scans do not clear accepted feedback. LED ACK means queued output, so the 500 ms physical illumination target still needs measurement on the assembled board.

## New game and Active Game

- **Two players:** two saved human players. The Pi validates physical moves.
- **Vs computer:** a saved human plays White or Black against the actual local Stockfish process. Searches run in a worker, while scanning, clocks, pause and navigation remain responsive. Default search time is 2 seconds; the existing engine wrapper enforces its response budget.
- **With coaching:** two saved humans with optional online AI advice from the existing OpenRouter coaching API. White and Black opt in independently before setup and can toggle their own setting during play. Only the enabled player to move triggers an AI request. The service sends a snapshot of the current FEN and legal moves; a returned suggestion must be legal and current. Advice never plays a move or falls back to Stockfish. The AI coaching page shows the full returned explanation and allows retry. Both OFF makes no API request and needs no key.
- **Guidance:** Two players has independent **White Guidance** and **Black Guidance** controls in setup and Current game. Vs computer has **Human Player Guidance**, associated with the selected human color and effective only on human turns. Choices start OFF; setup retains explicitly selected choices while the application remains open. Effective guidance follows the authoritative side to move only after acceptance. Changing an inactive player’s preference leaves the active guide intact. Disabling an active guide clears it while preserving accepted and illegal MARK feedback. Stockfish **Hint** remains Two players only and enables guidance only for the player to move. With coaching retains its separate White/Black AI settings.
- **Time control:** both clocks are maintained by the service using monotonic time, independent of the currently displayed page. They switch only after an accepted physical move.
- **Pause / Resume:** clocks stop; board sensing continues. Moves are not committed during pause. Resume requires reconnection and synchronization with the accepted position.
- **Board connection:** opens the same basic connection controls during a game. Reconnection keeps the game paused until the physical position matches and Resume is pressed.
- **End:** Cancel keeps the game. Confirmation records White win, Black win, Draw or End without a result, as selected by the players. Rules-detected checkmate/draw stores its actual result automatically.
- **Clock expiry:** pauses the game and asks the players to confirm the outcome; it does not invent a FIDE timeout result without complete material adjudication.
- **Hint / AI coaching:** Two players can request a local Stockfish hint. With coaching opens a dedicated online-advice page; Request/Retry is available only on an enabled, synchronized turn. Vs computer has neither control. Failed AI calls show an error and do not prevent human play.
- **Confirm move:** enter UCI, such as `e2e4`, when sensor changes are ambiguous. The same legality and matching-occupancy checks still apply. Promotions require a piece choice. Castling waits for the complete king/rook occupancy change.
- **View position:** opens the last recorded position without altering the live game, useful when restoring an illegal move. Back returns to Active Game. Clocks continue while viewing unless paused.

Board disconnect, stale sensor data or local UI-controller loss pauses an active game. Reconnection never silently resumes clocks or accepts an unverified position. An engine error does not fabricate a move. A failed SQLite move write does not advance the logical position.

## Motor & Magnet Test preparation

Board Test now includes **Motor & Magnet Test** alongside Sensor Test and LED
Test. Its page and **Calibration / config** read-only view are always accessible,
including when disconnected, uncalibrated or viewing during an active/paused game.
Page navigation does not grant hardware ownership. Reading STATUS/MOTOR_STATUS
requires a connection, no active/paused game, no motion or LED owner, no USB
operation in progress and no unresolved fault. **Read safe status** retries that
read when the conditions are satisfied; completed calibration is not required.
The page shows connection, last reported motor/magnet state, calibration field
declarations, microstep declaration and explicit blocking reasons. Values not
exposed by MOTOR_STATUS are identified as such; this view does not write controller
configuration. Disconnected status is unknown; displayed controller reports are
last readings, never proof of physical output state.
With GPTimer-capable firmware, **Authorize future tests** enables confirmation
prompts on the existing A/B +/- and Magnet ON controls. Each motor prompt defaults
to 16 pulses, 100 start STEP/s, 200 maximum STEP/s and 200 STEP/s². Profiles are
bounded to 10000 STEP/s and 32768 pulses with a nominal slow-start budget below
29 s; the unchanged firmware 30 s watchdog remains authoritative. The teammate's
6000/12000/4800 reference requires the separate opt-in described below. Confirm actual
1/16 wiring, approved phase current/supply, clearance and cutoff for each test.
Magnet ON is a 1..1000 ms pulse (100 ms default); Magnet OFF uses STOP ALL. Opening
or authorizing never energizes hardware. Cartesian/reference/square/transfer and
normal automatic gameplay remain disabled. Old firmware keeps actuator controls
disabled explicitly.

Reference-profile diagnostic (service API, UI layout/defaults unchanged): after
safe status and diagnostic authorization, explicitly confirm approved current/
supply, actual 1/16 wiring, travel clearance and a physical cutoff, then send
`{"cmd":"motor_diag_run","steps":[32768,0],"profile":"reference","hardware_confirmed":true}`.
Choose the signed pulse count for the cleared travel; 32768 is the maximum, not
a calibrated distance. Exactly one motor may run; `[0,-N]` selects reverse B.
Firmware must advertise `reference=1`; the profile fixes 6000 start, 12000 maximum
STEP/s and 4800 STEP/s². Short moves may never reach maximum speed. Ordinary and
calibrated profiles retain their 10000 STEP/s cap. Existing STOP, watchdogs,
ownership and automatic disable remain in force. Issued pulses do not prove motion.

After a completed independent jog, open **Calibration / config** and tap the text
to enter signed X/Y mm and save an independent lead-screw calibration candidate.
A (STEP35/DIR34) controls X: scale = issued pulses / `abs(dX)`, with dY=0.
B (STEP37/DIR36) is expected to control Y: verify physically, then use issued
pulses / `abs(dY)`, with dX=0. Cross-axis or zero displacement is rejected.
Repeat both directions to compare backlash and direction mapping. Records persist atomically
in `motor_calibration.json` beside the existing player database, with profiles,
units, mapping observations and verification status; no schema/game record is
changed. Saving never applies controller settings or enables automated movement.

Calibrated motion reuses that same JSON file. Generate an **offline** blank profile
and fill every required value from measurements; null fields intentionally fail:

```sh
pi5/.venv/bin/python pi5/app/calibrated_motion.py --template > /tmp/scb-motion-profile.json
# Fill measured parameters before storing. Use the directory of the actual DB.
pi5/.venv/bin/python pi5/app/calibrated_motion.py --profile /tmp/scb-motion-profile.json \
  --store "$HOME/.local/share/scb/motor_calibration.json" --confirm-measured
```

Required runtime fields: `kinematics: "cartesian"`, separate A/X and B/Y `scales`
(emitted STEP/mm), `map: [[sX,0],[0,sY]]` with independently measured +/-1 signs,
actual `microsteps`, measured `square_spacing_mm`, file/rank `board_axes`,
`a1_xy_mm`, X/Y `limits_mm`, approved mm/s and mm/s², `pulse_profile`, pickup,
release and reference settling times. Transfer additionally needs measured piece
radii, carriage radius, clearance/uncertainty, explicit mechanical exclusion zones
(`[]` only after inspection), and worst-case timing overheads. `prepare` includes
configuration/reference settling plus the initial fresh snapshot; `snapshot` bounds
each subsequent fresh snapshot; `segment_overhead` includes serial/position queries.
Legacy CoreXY profiles are rejected rather than converted. Preserve historical
records; store newly measured axis parameters and new evidence. B/Y verification
is still pending; no automatic readiness or calibration is inferred from A/X.

Physical evidence is separate from software validation. After an **actual** check,
record its operator and evidence location, one named check at a time:

```sh
pi5/.venv/bin/python pi5/app/calibrated_motion.py \
  --store "$HOME/.local/share/scb/motor_calibration.json" \
  --evidence calibration --operator ACTUAL_OPERATOR --reference ACTUAL_LAB_RECORD --confirm-measured
```

Cartesian checks require `electrical`, `calibration`, `direction_mapping`,
`travel_limits`, `motor_profile`. Transfer also requires `reference_alignment`,
`coordinated_motion`, `path_clearance`, `magnet`, `timing`, `piece_transfer`.
References must describe real checks, including firmware/hardware identity and
re-enable alignment/backlash uncertainty. Evidence is bound to the exact profile;
parameter changes invalidate it. Neither saving numbers, software tests nor ACKs
automatically create evidence. The CLI never opens hardware.

In the existing Motor page: **Read safe status** reloads stored configuration;
long-press Calibration/config text for explicit **Apply**. **Manual reference**
records a physically aligned known square. **X/Y jog** accepts signed mm;
**Move to Square** accepts a1-h8 or `origin` (the last manual reference). Position
is estimated, not encoder feedback. The unchanged 5 s idle hold still applies;
expiry/STOP/disable/fault/disconnect invalidates the reference. HOME stays disabled.
All these actions retain diagnostic ownership and per-request safety confirmation.

Single-piece transfer stays disabled until all transfer evidence and live checks
pass. It checks the prepared FEN/physical identities, plans clearance-inflated
routes, performs pickup/carry/OFF/release and fresh snapshot verification, and
does not commit a diagnostic move to game records. Restore pieces before gameplay.
Actual game acceptance uses the existing transaction only after a matched final
snapshot. No safe route/budget means manual fallback, including the existing LED
instructions. Execution uses one major GPTimer/DDA, never independent timer starts.
The whole sequence must fit <30 s, magnet ON <5 s and each idle hold <5 s.

Normal Automated Movement remains OFF by default. Full profile-bound evidence,
new firmware capabilities and the existing explicit `SCB_AUTOMATIC_MOTION=1`
runtime opt-in are all necessary. Its existing Execute button requests physical
reference/safety confirmation; blank reference uses an already valid held estimate.
Never manually move an energized carriage. Missing evidence/geometry/reference,
captures, en passant, castling and promotions retain manual execution. Nothing
runs automatically when opening a page, loading a file or toggling the preference.

STOP and exit use the existing priority STOP worker and check safe outputs.
Leaving a view-only page without diagnostic ownership sends no diagnostic STOP.
Unknown or failed shutdown retains ownership until a safe stop is verified;
use Sensor Test to reconnect/reset faults, then reopen the motor page and retry
STOP. Never infer physical safety from an unknown/disconnected state. The
[proposed electrical/mechanical procedure](../../docs/MOTOR_MAGNET_TEST_PROCEDURE.md)
is for a separately approved future hardware session, not an automatically run test.

## Board connection

Only the essential port selector and Connect/Disconnect button remain in **Set up the board**. **Check position** requests a full-board snapshot. Periodic snapshots keep game data fresh; disconnected or stale boards cannot start or silently resume a game.

Sensor events still update the game. Board test shares the same connection; close external serial terminals before connecting. Missing or malformed data is unavailable, not an empty board. Invalid data pauses an active game. Coordinates pass through unchanged from firmware; physical wiring-to-coordinate mapping still needs on-board verification.

## SQLite players and history

Default database:

```text
~/.local/share/scb/players.sqlite3
```

`XDG_DATA_HOME`, `SCB_PLAYER_DB`, or `--database PATH` can override it. It is outside the code directory and is not included in an update.

The shared `pi5/storage/schema.sql` migrates the earlier player-only schema in place to version 2. Existing player IDs, names and selection remain. Tables contain players, selection, board settings, games and accepted moves. Each move stores the resulting FEN and both clocks. Game rows retain participant-name snapshots even if a player is renamed/deleted later.

Players support creation, selection, rename, confirmed deletion and pagination. Counts are computed from actual completed game rows for the selected player ID: completed games, wins, losses and draws. Active/interrupted games are excluded; games ended without a result count as completed but not as wins/losses/draws. Renaming preserves statistics because the ID is unchanged. Names are 1-24 printable ASCII characters, trimmed and unique ignoring ASCII case. The bundled font lacks Chinese glyphs; unsupported names are rejected. SQL values are bound parameters. No player is created automatically.

History lists actual active, completed and interrupted games. Review reads initial FEN or the saved position for a selected ply. Previous/Next do not ask Stockfish, roll back a live game, contact the MCU or move physical pieces. Leaving the application retains committed moves; unfinished games are marked interrupted rather than given an invented winner.

## Service and files

| File | Responsibility |
|---|---|
| `src/scb_ui.c` | Native pages, settings, widgets and main-thread updates |
| `src/ui_bridge.c` | Nonblocking Unix-socket transport and SQLite JSON decoding |
| `src/player_store.c` | C-side player persistence, using the shared schema |
| `src/main.c` | LVGL drawing, SDL mouse/touch/keyboard and test host |
| `../app/ui_launcher.py` | Start/stop one UI and its local service |
| `../app/ui_service.py` | Serial ownership, asynchronous I/O, snapshots and UI protocol |
| `../app/ui_game.py` | Legal physical moves, clocks, game state and independent Stockfish/AI workers |
| `../app/ui_coach.py` | Noninteractive adapter to the existing OpenRouter coaching transport |
| `../app/game_store.py` | Transactional game records and read-only replay |
| `../storage/schema.sql` | One database schema shared by C and Python |

The socket defaults to `$XDG_RUNTIME_DIR/scb-ui.sock`, or `~/.local/share/scb/scb-ui.sock`; override with `SCB_UI_SOCKET`. It is local and user-only. The service log is next to the database as `ui_service.log`. `SCB_SERIAL_PORT` can advertise an explicitly configured serial device. Never run a separate serial console against the same board while this service is connected.

## Verification

```sh
sh pi5/ui/setup.sh
```

Checks include native rules, USB framing, actual SQLite migration/persistence, legal move acceptance, clocks, pause/resume, checkmate, captures, castling, promotions, stale/disconnected boards, failed persistence and actual Stockfish opponent/hint searches. The native UI integration test goes through widgets, a Unix socket, the real rules/SQLite service and a PTY-emulated MCU, checks the diagnostic grid and TIMING response, toggles each player’s guidance independently, reconnects a paused game, then reopens saved replay. It also checks human-side selection in Vs computer setup and the human runtime control in a Custom game. Additional tests cover ambiguous-move confirmation, computer replacement confirmation, discarded hint results, invalid occupancy, real completed-game statistics and failed resume writes. SDL tests cover mouse/touch fast clicks and keyboard controls at three window sizes.

Tests and screenshots use isolated temporary databases; they do not create fixtures in the user's player library. No test commands a physical motor, opens a real board or calls a network API. PTY timing/inputs are test fixtures, not measured hardware results.

The development Mac build passes these software checks. Pi ARM64 execution, actual sensor polarity/orientation, physical touch and end-to-end hardware latency require verification on the connected Pi and board.

`preview/index.html` is only an offline layout gallery, generated by the C renderer with an empty temporary database and no service. It contains no working database or sample games. The initial-board image is explicitly the target arrangement. Real operation requires the native launcher.

## References

- [SQLite C interface](https://www.sqlite.org/cintro.html)
- [SQLite JSON functions](https://www.sqlite.org/json1.html)
- [Official Touch Display 2 installation](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html)
- [LVGL 9.3 SDL integration](https://lvgl.io/docs/open/9.3/details/integration/driver/sdl)

## Updating an existing Pi installation

Close the running SCB window, copy the updated source into the existing `SCB_Pi5` folder, then run:

```sh
cd ~/SCB_Pi5
sh pi5/ui/setup.sh
sh pi5/start.sh ui
```

Keep `~/.local/share/scb/players.sqlite3`; it contains your actual players and games. Do not copy a Mac build or virtual environment to the Pi. This update uses the existing schema and does not delete players or games. Online coaching requires Internet and a key saved on this Pi. Automatic motion and stretch features such as time bonuses are not enabled. Local Stockfish remains the offline PvC opponent.

## AI coaching setup on the Pi

A key saved on your Mac is not automatically copied to the Pi. If the Pi has no saved OpenRouter key, close the UI and run from the Pi Terminal:

```sh
cd ~/SCB_Pi5/pi5
.venv/bin/python app/play.py --set-api-key
```

Input is hidden. The existing private `pi5/.openrouter-key` file is reused and excluded from Git/update archives. `OPENROUTER_API_KEY` overrides that file; `OPENROUTER_MODEL` selects a model, otherwise the existing default applies. No key is written into game records, UI state or screenshots.

UI AI requests run in a separate worker, with an 8-second HTTP timeout, one attempt per request and a 10-second UI waiting limit. Failure shows an unavailable message without pausing human play or generating replacement advice. Old-position results and results disabled while pending are discarded. Changing networks may require retrying AI advice. Tests mock HTTP responses and do not charge an API account; real connectivity, credentials and model availability need verification on the Pi.

## Fixed Board / Sensor Test view

The diagnostic display uses the final alignment patches supplied for the Pi Terminal: fixed rotation, vertical correction and four-corner diagonal correction. The rotation control is hidden. Columns are a-h from left to right; rows are 8-1 from top to bottom. Tapping a cell shows both its PCB display coordinate and the original Sensor coordinate. Firmware masks, LED addressing and game/replay coordinates are unchanged.

This version reconstructs those supplied patches; the Pi was unreachable when committing it. Software tests check the mapping, but the final physical alignment must still be verified on the Pi using all four corners and interior squares.

## Integrated LED diagnostics (TIDR #40 / #41)

**Board test** now opens **Sensor Test** and **LED Test**. Sensor Test retains its existing PCB mapping and live updates. LED Test offers Automatic RGB, independent Manual LEDs and externally measured Current Limit patterns, through the same connection. End active/paused games before entry. See [LED_DIAGNOSTICS.md](LED_DIAGNOSTICS.md) for build commands, touchscreen-only TA procedures, measurement limits, cleanup and scoped rollback. RGB values remain capped at 32/255; no firmware or database-schema changes are included.

## Traditional and Custom starting positions

**New game** now has **Traditional** (default) and **Custom Mode**, independently of the existing PvP / offline PvC / Coaching choices. Custom Mode includes a touchscreen piece editor, six-field FEN import, optional advanced parameters and **Preset Positions**. Select **Basic Knight Practice** to load White Ka8/Pa2/Ng1 and Black Kh8 automatically, then validate and continue through normal physical occupancy and piece-identity confirmation. These are real playable games saved/reviewed through the existing GameStore, not scripted demonstrations.

See [CUSTOM_POSITIONS.md](CUSTOM_POSITIONS.md) for the complete touchscreen procedure, rules validation, adding presets, build/test results and scoped rollback. Rebuild with `sh pi5/ui/setup.sh` for this update: the new validated FEN API requires both the rules library and UI. Existing database schema/version and records are preserved.

## Shared chessboard view and custom occupancy feedback

Every UI chessboard uses Board / Sensor Test as its display-coordinate reference, including Custom Position, Set up the board, reconnection, saved-position/history review, and automatic/manual LED grids. The labels run a-h left to right and 1-8 top to bottom. Internal FEN, stored moves and firmware addresses are not rotated or renamed.

Custom editing and setup compare current target occupancy with fresh sensor reports. Red borders identify missing and unexpected pieces; matching, disconnected, invalid or stale data clears old borders. Unavailable data is explicitly labeled rather than treated as an empty board. These checks verify presence only. Custom Position has Scan now, which shares the existing backend connection. Draft edits preserve fresh readings while clearing start readiness; actual game preparation still requires a new scan.

### Standard board coordinates

All UI boards use a1 at bottom-left, h1 at bottom-right, a8 at top-left and h8 at top-right. The UI service wraps its real USB link with `board_coordinates.BoardCoordinateLink`: legacy MCU row numbers are reversed once on input and square-bearing LED/motion commands are reversed on output. Sensor detections keep their physical screen cells. FEN, game rules and saved positions retain standard chess coordinates. Direct `scb_link.py` console output continues to show raw MCU numbering. Deploy the Python adapter and UI together; updating only the UI would misalign sensing and targets. No firmware change is required.

## My Presets

In **New game → Custom Mode**, **Save as Preset** validates the current position, opens a touchscreen naming dialog and returns to the editor with a save confirmation. No board connection, game start or Internet is required. **Presets** now has **Built-in Presets** (read-only) and **My Presets** (Load / Rename / Delete with confirmation). Saving always creates a new uniquely named preset; it never overwrites another entry. All six FEN fields are retained, and starting a game still requires normal physical verification.

User positions live beside the selected game database in `position_presets.json` (normally `~/.local/share/scb/position_presets.json`), outside tracked source. No game-database migration is needed. Advanced remains an optional page, closed by default. See [USER_SAVED_PRESETS.md](USER_SAVED_PRESETS.md) for parameter meanings, persistence/error handling, touchscreen operation, update commands and software results.

### Two-scan evidence in Sensor Test

The scrollable panel below scan timing displays recent real MCU debounce records. Tap the square being tested, place or lift a magnetic piece, and compare `1/2 WAIT` against `2/2 ACCEPT`. `raw` is that square's sampled value; `accepted` is its accepted value (`O` occupied, `-` empty, `?` no accepted baseline). Counts refer to identical **whole-board** scans. The bounded history retains up to eight candidate/acceptance observations; frame-number gaps are normal while unchanged scans are omitted. This requires firmware supporting `DEBOUNCE`; update both the Pi code and MCU application. Host tests and preview fixtures do not establish physical sensor accuracy.
