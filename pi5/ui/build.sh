#!/bin/sh
# 只编译界面，不连接 MCU。
set -eu
task_ui=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cmake -S "$task_ui" -B "$task_ui/build/native" -DCMAKE_BUILD_TYPE=Release "$@"
cmake --build "$task_ui/build/native" -j "${SCB_UI_JOBS:-4}"
echo "Touchscreen UI built. Start with: sh pi5/start.sh ui"
