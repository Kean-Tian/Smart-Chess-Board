# User-saved Custom Position presets

This increment adds **Save as Preset**, **Built-in Presets** and **My Presets** to the existing Custom Mode. It does not create a separate game mode, rules engine, hardware connection or game database schema. Traditional remains the startup default. Existing board orientation, sensor comparison, FEN import, LED diagnostics and physical verification are retained.

## Advanced FEN fields: preserved in data

The Advanced page and turn-selection buttons have been removed from the editor. The fields below are retained in imported/loaded FEN and saved presets; Import FEN remains available to change them.

| Existing parameter | Meaning |
| --- | --- |
| White O-O / White O-O-O | White kingside/queenside castling rights (`K`, `Q`). They describe prior game history; placing a king/rook back on a home square does not grant a right automatically. |
| Black O-O / Black O-O-O | Black kingside/queenside castling rights (`k`, `q`), with the same history/position consistency checks. |
| En passant | The square passed over by the immediately preceding double pawn advance, or `-`. The production validator checks target rank, the pawn/origin/target squares and compatible counters. |
| Halfmove | Number of individual moves (plies) since the last pawn move or capture. Used by the existing 50-move-rule logic; it is not a chess-clock time. |
| Fullmove | The recorded fullmove number, starting at 1 and advancing after Black moves. It does not change the remaining clock times. |

The FEN or loaded preset specifies the starting player. Piece placement, starting player and the four advanced fields comprise the complete six-field FEN. All six are saved and restored. Manual Clear Board retains the existing defaults: White, no castling/en passant, halfmove 0, fullmove 1. Existing native validation and its numeric limits are unchanged.

## Touchscreen procedure

1. Open **New game → Custom Mode**. Create a position with the existing palette, import a FEN, or load a built-in/user preset and edit it.
2. Press **Save as Preset**. The existing native chess rules engine validates the current draft first. Invalid positions stay in the editor with an error; no preset is written.
3. For a valid position, the native naming dialog opens. Enter a unique name using the on-screen keyboard, then press **Save**. Names use the existing font's printable ASCII characters, 1–24 characters after trimming; comparisons ignore case. Cancel leaves the draft unchanged.
4. Successful save returns to the same Custom Position editor with a **Preset saved** confirmation. Saving requires neither physical occupancy nor players, a started game, a board connection or Internet. The local UI backend must be running, as for existing FEN validation.
5. Open **Presets → My Presets** to see the entry immediately. Each row displays name, piece count and starting player. **Load** restores the entire FEN and shows its board in the existing editor preview. The library retains the existing text-card style; there is no separate board/replay engine or thumbnail mapping.
6. **Rename** opens the same naming keyboard. **Delete** opens an explicit confirmation dialog; Cancel leaves the preset intact. A saved preset loaded and edited can be saved under a different name as a new entry, preserving its original.
7. **Built-in Presets** keeps Standard Starting Position and Basic Knight Practice unchanged. Built-ins have Load only; backend APIs also reject rename/delete of their IDs. Duplicate names, including built-in names, are rejected. There is intentionally no overwrite operation, so saving never silently replaces another position.
8. Starting a real game is still **Continue to game settings → Set up the board → Check position → confirm actual piece types/colors → Start game**. Saving/deleting presets never establishes board verification; loading a position invalidates old confirmation through the existing draft flow. Existing gameplay and saved-game replay remain independent of preset management.

The library displays four entries per page and supports up to 256 user presets. Updated lists arrive through the same existing Unix-socket client. Request IDs prevent old library replies from replacing a newer tab/page. If the service connection is lost during a write, the dialog enables Cancel and reports that the operation may have completed; reopen My Presets to inspect before retrying.

## Storage and persistence

Default file:

```text
~/.local/share/scb/position_presets.json
```

The path is beside the selected GameStore database. `XDG_DATA_HOME` therefore yields `$XDG_DATA_HOME/scb/position_presets.json`; an explicit `SCB_PLAYER_DB`/`--database` uses that database's parent directory. Databases in the same directory share the preset library. For isolated tests/demos, use an entirely separate directory, not just a differently named database beside production records.

User presets never go into tracked source files. Updating/rebuilding with Git preserves this application-data file, as well as existing game records. Leaving Custom Mode, starting/ending a game and orderly application/Pi restarts do not delete it. Persistence after actual final-Pi power cycling has not been physically tested in this change.

File format is versioned JSON containing `{id, name, fen}` records. The service revalidates each stored FEN through the production native interface. Read/list never creates a missing file. Writes use a private temporary file in the same directory, flush + file `fsync`, atomic `os.replace`, then directory `fsync`; a sidecar `position_presets.json.lock` serializes cooperating writers and each mutation reloads under the lock. Names and IDs remain stable across normal restarts. No GameStore write or database migration is used for preset operations.

Failure handling:

- Missing file: an empty My Presets library; built-ins remain available.
- Corrupt/unsupported file, duplicate stored names/IDs or invalid saved FEN: show the storage error, keep the original file unchanged and block mutations rather than silently resetting it. Built-ins remain usable.
- Duplicate new name or invalid input: keep the dialog open with an error; no overwrite.
- Permission/disk/temp-file/replace failure: show an error and preserve the previous committed file when replacement has not occurred; remove the temporary file where possible.
- Directory sync fails after replacement: explicitly report uncertain durability. A valid new file may already exist; inspect the library rather than assuming the save failed completely.

With the application closed, back up `position_presets.json` together with your existing application data to a separate safe location. Restore a known-valid backup if corruption occurs; preserve the damaged file for recovery before replacing or archiving it. There is no automatic destructive repair. Normal durability assumes a healthy filesystem/storage device supporting these sync operations; software tests do not establish SD-card/power-loss reliability.

## Architecture and changed files

| File | Change |
| --- | --- |
| `pi5/app/user_position_presets.py` (new) | Independent validated JSON store, built-in protection, pagination, atomic mutation and error handling |
| `pi5/app/ui_service.py` | Instantiate that store beside GameStore and expose `preset_list/save/rename/delete` before game-command clock handling |
| `pi5/ui/src/user_preset_ui.inc` (new) | Two-section library, naming/confirmation dialogs, keyboard and asynchronous save/manage replies |
| `pi5/ui/src/custom_position_ui.inc` | Add Save as Preset, validate before naming, load full FEN from the library and retain existing editor/advanced flow |
| `pi5/ui/src/scb_ui.c` | Small action/state/reply integration, keyboard routing and native regression exercises |
| `pi5/ui/src/ui_bridge.c`, `ui_bridge.h` | A separate bounded preset-reply buffer/change flag on the existing socket |
| `pi5/tests/user_position_presets_tests.py` (new) | Real native validation and temporary-file/API storage regression cases |
| `pi5/tests/custom_position_ui_tests.py` | Assert saved file results alongside the expanded native touchscreen-widget integration |
| `pi5/CMakeLists.txt` | Register the new software suite |
| `pi5/ui/README.md`, `CUSTOM_POSITIONS.md`, `USER_SAVED_PRESETS.md` (new) | User workflow, advanced-parameter explanation, storage, update and verification documentation |

No ESP32 firmware, sensor/coordinate mapping, rules engine, advanced-validation logic, schema, GameStore/GameSession implementation, normal motor/LED modules or existing standalone TIDR demos was changed. GameStore creates/uses its existing schema at normal startup; **preset commands themselves never update game records**.

## Raspberry Pi update commands

This implementation is local until explicitly committed/pushed. After its commit is available on GitHub, close the running SCB UI with **Quit Game** and close any separate serial console. Replace the SSH target and repository directory below with your actual values:

```sh
# On your computer:
ssh YOUR_PI_USER@YOUR_PI_IP

# In the SSH session, inside the Pi's Git checkout:
cd ~/SCB_Pi5
git status --short
git branch --show-current
```

Proceed on `main` only with a clean working tree; preserve local work rather than forcing a reset. Then:

```sh
git pull --ff-only origin main
sh pi5/ui/setup.sh
```

The existing installer rebuilds the backend/rules/UI and runs software checks; it does not flash the ESP32 or launch hardware demonstrations. On the Pi desktop terminal (so SDL has the real graphical session), start one UI:

```sh
cd ~/SCB_Pi5
sh pi5/start.sh ui
```

No ESP32 flash is required for this feature. User presets and game databases remain outside the code tree. From the touchscreen, follow the Save/Load/Rename/Delete procedure above; terminal commands are only for deployment, not preset creation or normal use.

## Executed software verification

- New suite: **23/23 tests passed** with both Release and assertion-enabled Debug native rules. Covers valid/invalid/imported positions, all six FEN fields, rename/delete/confirmation, duplicate names, built-in protection, missing/corrupt/invalid data, atomic write/sync failures, restart/reload, pagination and unchanged game database/session/verification state.
- Root CMake/CTest: **18/18 groups passed**, including Traditional/Custom gameplay, legal/illegal moves, clocks, storage/replay, LEDs, existing portable firmware tests and the new preset suite.
- Native headless LVGL build: succeeded with existing warnings-as-errors settings. Native CTest: **5/5 groups passed**, including the existing board-coordinate regression and Traditional/Custom widget→socket→real rules/SQLite→PTY integration. Expanded Custom integration saves while disconnected, renames, cancels/confirms deletion, edits/creates another preset, rejects duplicates, saves imported FEN and completes a normal accepted move/game/replay without additional game records.
- Native layout bounds checks include the naming/delete dialogs and populated library; rendered editor/library layouts were also visually inspected. These are software/native-render checks, not physical touchscreen verification.
- `git diff --check` passed. No production database was opened by these tests; all persistent records used temporary directories.

Headless builds omit SDL2 mouse/touch input tests on this Mac because its SDL2 development dependency is unavailable. Final Pi ARM64/physical touch and actual hardware/power-cycle checks remain manual and **NOT RUN**; no physical PASS is claimed. Unix-socket integration requires permission beyond the local socket-restricted sandbox and uses only temporary SQLite/PTY fixtures.

Local reproduction using the already configured build directories and build-only Python environment:

```sh
cmake -S . -B build/mode-selection
ctest --test-dir build/mode-selection --output-on-failure
cmake --build build/led-diagnostics-ui -j 4
SCB_RULES_LIBRARY="$PWD/build/mode-selection/lib/libscb_rules.dylib" ctest --test-dir build/led-diagnostics-ui --output-on-failure
SCB_RULES_LIBRARY="$PWD/build/custom-rules-debug/lib/libscb_rules.dylib" python3 -B pi5/tests/user_position_presets_tests.py
```

The native UI build was already configured with `SCB_UI_HEADLESS=ON` and the build-only Python interpreter with pyserial. On Linux use `.so` for the rules library. These commands do not run the normal controller against a physical device.
