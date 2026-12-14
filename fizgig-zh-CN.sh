#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if [ -x "$here/../venv/bin/python" ]; then
    exec "$here/../venv/bin/python" -B "$here/patch_cn.py" "$@"
fi
exec python3 -B "$here/patch_cn.py" "$@"
