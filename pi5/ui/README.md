# Raspberry Pi Touchscreen UI

Native C/LVGL interface with SDL2 display and touch input. A local Python service handles chess rules, clocks, USB communication, Stockfish, coaching and game records. The C interface and Python service exchange JSON messages over a Unix socket.

## Install and Launch

Run from the project root in a Raspberry Pi desktop Terminal:

```sh
sh pi5/ui/setup.sh
sh pi5/start.sh ui
sh pi5/ui/install_desktop_shortcut.sh
```

After changing source files:

```sh
sh pi5/ui/build.sh
sh pi5/start.sh ui
```

Startup rebuilds changed sources and refuses to launch an old executable when a build fails. The build log is `~/.local/state/scb/ui_build.log`. Close the old application before launching another instance. The desktop shortcut uses the same launcher.

`sh pi5/start.sh ui --window` opens a window instead of fullscreen. Quit Game returns to the desktop. Escape also closes the display. Run from the Pi desktop session so SDL can access the display.

## Pages

- **New game:** choose players, PvP/PvC/coaching, human side and time control. Standard or custom setup must match valid sensed occupancy before starting; the user confirms piece identities and colors.
- **Custom Position:** choose pieces, tap squares, import FEN, validate a layout and manage saved presets. Red borders compare actual occupancy with the selected layout; sensors cannot identify piece type or color.
- **Players:** create, select, rename and delete stored profiles using the on-screen keyboard.
- **History:** view saved results and replay recorded positions without sending movement commands.
- **Board Test / Sensor Test:** connect the MCU USB port, display occupied/empty/unavailable squares, mismatches, timing and reported two-scan debounce evidence. Board coordinates use a1 at bottom left and h8 at top right.
- **LED Test:** automatic RGB, manual square selection and current-limit patterns through the existing MCU connection.
- **Motor & Magnet Test:** directional or bounded motor controls, magnet controls and STOP. Availability depends on connection, controller state and required confirmations. Physical calibration and clear travel remain necessary.
- **Active game:** turn, clocks, accepted moves, restoration messages, manual computer-move instructions, pause/resume and game completion. Online coaching settings are independent for the two players.

USB replies acknowledge controller processing; they do not prove correct physical sensing, light output or movement. Close other serial clients before connecting through the UI.

## Storage and API Key

Players and games use `~/.local/share/scb/players.sqlite3` by default. `SCB_PLAYER_DB` selects another database. Saved custom positions use `position_presets.json` beside the selected database. Keep these files during source updates.

Set or replace the private coaching key:

```sh
sh pi5/start.sh --set-api-key
```

Input is hidden; the key is stored in `pi5/.openrouter-key`, excluded from Git. `OPENROUTER_API_KEY` overrides it and `OPENROUTER_MODEL` selects a model. Local Stockfish and human gameplay do not require an online service.

## Source Files

| File | Purpose |
|---|---|
| `src/main.c` | SDL window, touch/mouse/keyboard input and LVGL rendering loop |
| `src/scb_ui.c` | Pages, widgets, callbacks and displayed backend state |
| `src/ui_bridge.c` | Nonblocking Unix-socket communication |
| `src/player_store.c` | SQLite player operations using the shared schema |
| `src/custom_position_ui.inc`, `src/user_preset_ui.inc` | Custom layouts, saved presets and their forms |
| `src/led_test_ui.inc`, `src/motor_test_ui.inc` | Current hardware diagnostic pages |
| `../app/ui_launcher.py` | Launch and supervise the interface and local service |
| `../app/ui_service.py`, `../app/ui_game.py`, `../app/ui_hardware.py` | Requests, game state and hardware integration |

See the [Pi guide](../README.md), [USB protocol](../../docs/USB_Protocol.md) and [PCB connection map](../../docs/PCB_Connection_Map.md).
