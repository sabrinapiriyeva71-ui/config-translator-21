#!/bin/sh
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python_cmd="$project_dir/.venv/bin/python"
if [ ! -x "$python_cmd" ]; then
    python_cmd=python3
fi
export PYTHONPATH="$project_dir/src${PYTHONPATH:+:$PYTHONPATH}"
exec "$python_cmd" -m conf21 "$@"
