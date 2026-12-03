#!/bin/sh
set -eu
task_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$task_root"
if [ "$(uname -s)" != Linux ]; then
    echo "Run setup.sh on the Pi running 64-bit Raspberry Pi OS." >&2
    exit 1
fi
case "$(uname -m)" in aarch64|arm64) ;; *) echo "64-bit ARM64 OS is required." >&2; exit 1 ;; esac
if ! command -v cmake >/dev/null 2>&1 || ! command -v c++ >/dev/null 2>&1 || ! command -v make >/dev/null 2>&1; then
    sudo apt-get update
    sudo apt-get install -y cmake build-essential
fi
if [ ! -x .venv/bin/python ]; then
    if ! python3 -m venv .venv; then
        sudo apt-get update
        sudo apt-get install -y python3-venv
        python3 -m venv .venv
    fi
fi
# Remove known retired code when updating an existing Pi without rsync --delete.
# Application data and private keys are outside this explicit removal list.
for task_old in app/play.py app/play_stockfish.py app/coaching.py app/opponents.py \
    app/move_guidance.py app/led_hint_demo.py rules/src/console.c \
    tests/board_game_tests.py tests/stockfish_board_tests.py tests/play_mode_tests.py \
    tests/coaching_tests.py ui/tools/make_preview.py build/bin/scb_console; do
    rm -f "$task_root/$task_old"
done
rm -rf "$task_root/ui/preview"
.venv/bin/python -m pip install --no-index --find-links vendor/python-wheels -r requirements.txt
chmod +x engines/stockfish/stockfish-linux-arm64-universal
.venv/bin/python app/verify_stockfish.py
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE="$task_root/.venv/bin/python"
cmake --build build -j 2
ctest --test-dir build --output-on-failure
mkdir -p runtime
.venv/bin/python app/stockfish_engine.py --self-test --report runtime/Stockfish_Runtime.json
echo "Setup verified on this Pi. Start the touchscreen with: sh start.sh ui"
