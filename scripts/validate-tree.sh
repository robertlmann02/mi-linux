#!/bin/sh
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
exec timeout --foreground 120s python3 "$ROOT/scripts/validate-source-tree.py"
