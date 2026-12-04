#!/bin/sh
# 先编译，再启动 UI 和后台。
set -eu
task_ui=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
task_binary="$task_ui/build/native/scb_touch_ui"
# Recheck dependencies even when an older executable already exists. CMake's
# incremental build also tracks included pages such as motor_test_ui.inc.
task_state="${XDG_STATE_HOME:-$HOME/.local/state}/scb"
mkdir -p "$task_state"
task_build_log="$task_state/ui_build.log"
if ! sh "$task_ui/build.sh" >"$task_build_log" 2>&1; then
    cat "$task_build_log" >&2
    printf 'UI update failed; the old UI was not launched. Build log: %s\n' "$task_build_log" >&2
    exit 1
fi
task_pi=$(CDPATH= cd -- "$task_ui/.." && pwd)
task_python="$task_pi/.venv/bin/python"
if [ ! -x "$task_python" ]; then task_python=python3; fi
if [ "${1:-}" = --window ]; then
    shift
    exec "$task_python" -B "$task_pi/app/ui_launcher.py" --binary "$task_binary" -- "$@"
fi
exec "$task_python" -B "$task_pi/app/ui_launcher.py" --binary "$task_binary" -- --fullscreen "$@"
