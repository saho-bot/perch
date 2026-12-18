#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
    python3 -m venv .venv
fi
if [ ! -e .venv/perch-ready-010 ]; then
    .venv/bin/python -m pip install .
    touch .venv/perch-ready-010
fi
exec .venv/bin/python -m perch
