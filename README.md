# Smart Chess Board

Team 24. The SCB Master PCB V3 (ESP32-S3) controls the chessboard hardware; the Raspberry Pi 5 runs the chess rules, Stockfish, and application software.

## Git LFS Setup

The bundled Stockfish executables are stored with Git LFS. Install Git LFS before cloning this repository. If you already cloned it, run the following commands from the project root to download the actual engine files:

```sh
git lfs install
git lfs pull
```

## Getting Started

| Task | Start here |
|---|---|
| Modify Pi 5 features or choose a chess opponent | [pi5/](pi5/README.md) |
| Modify ESP32-S3 firmware or GPIO settings, or flash the firmware | [esp32/](esp32/README.md) |
| View current PCB connection evidence | [hardware/](hardware/README.md) |
| Check GPIO and ribbon-cable mappings | [Connection map](docs/PCB_Connection_Map.md) |
| Check Pi–MCU commands and messages | [USB protocol](docs/USB_Protocol.md) |
| Run the Pi 5 touchscreen UI and SQLite player manager | [Touch UI](pi5/ui/README.md) |

## Directory Structure

```text
SCB/
├── pi5/                       Pi 5 application, rules, Stockfish, dependencies
│   ├── app/                   Python applications and USB client
│   ├── rules/                 C/C++ rules interface, Python wrapper
│   ├── engines/stockfish/     Official ARM64 engine, source code, and license
│   ├── vendor/                libchess and offline Python wheels
│   ├── setup.sh               Initial setup on the Pi
│   └── start.sh               Startup on the Pi
├── esp32/                     Standalone ESP-IDF firmware project for SCB Master PCB V3 (ESP32-S3)
│   ├── main/                  GPIO configuration, control logic, and platform drivers
│   ├── components/board_logic/  Debouncing, move events, and LED square mapping
│   └── release/               Compiled firmware and flash-address manifest
├── hardware/                  Current PCB GPIO, connector and LED mapping evidence
├── docs/                      USB protocol and PCB wiring
└── CMakeLists.txt             Native Pi chess-rules build entry point
```

## Run the Touchscreen Application

On the Raspberry Pi desktop, run from the project root:

```sh
sh pi5/ui/setup.sh
sh pi5/start.sh ui
sh pi5/ui/install_desktop_shortcut.sh
```

The touchscreen is the gameplay entry point. PvP and local Stockfish PvC work without Internet. With coaching uses online OpenRouter advice and independent player settings. The retired Mac launcher, keyboard-game menu and standalone rules console have been removed.

To save or replace the private coaching key on the Pi:

```sh
sh pi5/start.sh --set-api-key
```

Input is hidden and the existing `pi5/.openrouter-key` file is reused with owner-only permissions. `OPENROUTER_API_KEY` overrides the saved key; `OPENROUTER_MODEL` selects the online model. Players, game history and calibration data are not removed by this cleanup. See the [Pi guide](pi5/README.md) for setup and [UI guide](pi5/ui/README.md) for controls.

## Build the Native Chess Rules

```sh
cmake -S pi5 -B pi5/build -DCMAKE_BUILD_TYPE=Release
cmake --build pi5/build -j 2
```

Cross-compile the ESP32 firmware separately in `esp32/`.

## Current Validation Scope and Limitations


The V3 schematic and PCB agree: X STEP=35/DIR=34 and Y STEP=37/DIR=36. The obsolete V2 motor-routing option has been removed. GPIO46 drives D6 HIGH after application startup for the requested PCB test; reset/boot strapping levels are not controlled by the application. Physical actuator accuracy remains unverified.

Stockfish games do not require a network connection or an API key. Online coaching requires an Internet connection and API credentials. Motion support remains at the bench-control stage, without automatic homing, obstacle avoidance, or complete capture-piece handling.

Third-party source code and licenses are kept under `engines/` and `vendor/` in the Pi directory for offline operation and rebuilding.
The old Pi direct-GPIO program and duplicate source files have been removed. Online coaching is integrated into the touchscreen application.

## Software Specification Targets

The software now targets 100 Hz full-board scanning, two-frame debounce, asynchronous LED feedback, and a 3-second default engine search. Configured timing targets still require measurement on the assembled hardware.
