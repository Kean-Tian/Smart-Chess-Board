#!/bin/sh
# 启动 UI，或设置指导服务的 Key。
set -eu
export PYTHONDONTWRITEBYTECODE=1
task_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$task_root"
task_python="$task_root/.venv/bin/python"
if [ ! -x "$task_python" ]; then task_python=python3; fi
case "${1:-ui}" in
    ui) if [ "$#" -gt 0 ]; then shift; fi
        exec sh "$task_root/ui/run.sh" "$@" ;;
    --set-api-key) exec "$task_python" "$task_root/app/api_key_store.py" "$@" ;;
    -h|--help) echo "Usage: sh pi5/start.sh [ui [options]|--set-api-key]" ;;
    *) echo "Usage: sh pi5/start.sh [ui [options]|--set-api-key]" >&2; exit 2 ;;
esac
