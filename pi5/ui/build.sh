#!/bin/sh
set -eu
task_ui=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
task_headless=OFF
task_tools=OFF
task_build="$task_ui/build/native"
# Product builds contain no embedded test or screenshot fixtures.
while [ "$#" -gt 0 ]; do
    case "$1" in
        --tests) task_tools=ON; shift ;;
        --headless) task_headless=ON; task_tools=ON; task_build="$task_ui/build/headless"; shift ;;
        *) break ;;
    esac
done
cmake -S "$task_ui" -B "$task_build" -DCMAKE_BUILD_TYPE=Release \
    -DSCB_UI_HEADLESS="$task_headless" -DSCB_UI_DEVELOPER_TOOLS="$task_tools" "$@"
cmake --build "$task_build" -j "${SCB_UI_JOBS:-4}"
if [ "$task_tools" = ON ]; then
    ctest --test-dir "$task_build" --output-on-failure
else
    echo "Product UI built. Optional UI checks: sh pi5/ui/build.sh --tests"
fi
