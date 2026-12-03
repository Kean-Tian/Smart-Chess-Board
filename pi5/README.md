# Raspberry Pi 5 Application

The Pi runs the native touchscreen UI, authoritative chess rules, game clocks, SQLite storage, local Stockfish and online coaching. The Master PCB's ESP32-S3 scans sensors and controls outputs. Pi software communicates with it over USB; it does not drive Pi GPIO.

## Install and Launch

Run in the Raspberry Pi desktop Terminal from the project root:

```sh
sh pi5/ui/setup.sh
sh pi5/start.sh ui
sh pi5/ui/install_desktop_shortcut.sh
```

`sh pi5/start.sh` also opens the touchscreen UI. The startup script incrementally builds the native executable before launching it. Build failures prevent an older UI from starting; the build log is `~/.local/state/scb/ui_build.log`.

For a UI source update after dependencies are installed:

```sh
sh pi5/ui/build.sh
sh pi5/start.sh ui
```

Close the old UI first. Keep the existing private API key, databases, saved presets and calibration records. Do not copy a Mac virtual environment or build directory onto the Pi.

The former Mac keyboard-game launcher, terminal opponent menu, independent C rules console and HTML screenshot gallery have been removed. The graphical touchscreen is the gameplay entry point.

## Touchscreen Features

- New Game: PvP, local Stockfish PvC or two-player online coaching; player, side and time selections.
- Players: create, select, rename and delete actual SQLite profiles.
- History: actual saved games and move-by-move review without issuing physical movement commands.
- Board Test: live occupancy, timing and real two-scan debounce evidence; unavailable data is not an empty board.
- LED Test: diagnostic controls using the existing MCU connection.
- Motor & Magnet Test: bounded controls and calibration views. Motion remains subject to the current profile, operator confirmations and firmware checks; an ACK is not physical verification.
- Custom Position: edit/import/validate layouts, compare sensed occupancy and manage user presets.

See [UI documentation](ui/README.md) for the detailed interface and the [USB protocol](../docs/USB_Protocol.md) for communication.

## Online Coaching Key

```sh
sh pi5/start.sh --set-api-key
```

Input is hidden. The key is saved with owner-only permissions in `pi5/.openrouter-key`, excluded from Git. `OPENROUTER_API_KEY` overrides it; `OPENROUTER_MODEL` selects a model. Both players independently choose coaching settings. A missing key or unavailable online response does not require stopping local human gameplay. No key is stored in SQLite or displayed in the UI.

Local Stockfish requires no API key or Internet connection.

## File Responsibilities

| Location | Purpose |
|---|---|
| `ui/src/` | C/LVGL widgets, SDL input, SQLite player UI and local IPC client |
| `app/ui_launcher.py` | Start the native UI and Python service together |
| `app/ui_service.py` | UI requests, USB ownership and backend coordination |
| `app/ui_game.py` | Authoritative game state, clocks, move checks and restoration messages |
| `app/board_game.py` | Shared FEN, square and expected-occupancy helpers; no terminal game loop |
| `app/scb_link.py` | Serial requests, correlated replies, events, heartbeat and diagnostic console |
| `app/board_coordinates.py` | Single conversion between MCU masks and standard chess coordinates |
| `app/game_store.py` | SQLite games, moves and history |
| `app/stockfish_engine.py` | Local Stockfish UCI process |
| `app/openrouter_engine.py`, `app/ui_coach.py` | Online response validation and touchscreen coaching requests |
| `app/api_key_store.py` | Private key storage and hidden key setup |
| `app/setup_leds.py`, `app/led_diagnostics.py` | Setup feedback and LED diagnostics |
| `app/motor_diagnostics.py`, `app/motor_calibration.py`, `app/calibrated_motion.py` | Motor UI backend, measured profiles and bounded motion planning |
| `app/activate_interior.py`, `app/positioning_profile.json` | Provisional interior profile setup and explicit measurement recording |
| `app/position_presets.py`, `app/user_position_presets.py` | Built-in layouts and persistent user layouts |
| `rules/` | Native libchess adapter and Python binding |
| `storage/schema.sql` | Shared SQLite schema |
| `engines/stockfish/` | Pi engine, matching third-party source and licenses |
| `vendor/` | libchess and offline Python dependencies |
| `tests/` | Retained checks for the actual UI/backend, communication, rules and storage |

## Data and Settings

Default player/game database: `~/.local/share/scb/players.sqlite3`. User presets and calibration records use the application data directory. `SCB_PLAYER_DB` can select another database. Source cleanup never removes these files.

## Developer Checks

Build the native rules and retained backend checks on the Pi:

```sh
cmake -S pi5 -B pi5/build -DCMAKE_BUILD_TYPE=Release
cmake --build pi5/build -j2
ctest --test-dir pi5/build --output-on-failure
```

The shared rules library is placed in `pi5/build/lib/`. `SCB_RULES_LIBRARY` may select an explicitly built library. On another platform, `STOCKFISH_EXECUTABLE` may select a separately installed compatible engine; no prebuilt Mac test bundle is retained.

Optional UI checks:

```sh
sh pi5/ui/build.sh --tests
```

Normal UI builds omit developer fixtures. Native snapshots can still be generated by the optional developer renderer; the old static HTML gallery is no longer maintained. Automated tests do not establish physical sensor, LED or motor accuracy.

## Supporting Hardware Diagnostics

`app/scb_link.py` remains available for PING, STATUS, SCAN, RAW and other MCU commands. `app/board_diagnostics.py` measures scan timing; `app/sensor_diagnostics.py` collects raw sensor samples. Close the UI before using another serial client so only one process owns the port. See the [S3 test guide](../docs/ESP32_S3_Test_Guide.md).
