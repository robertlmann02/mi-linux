#!/bin/bash -p
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
# Do not resolve root executables or Python imports through caller-controlled paths.
script=${BASH_SOURCE[0]}
case "$script" in
    */*) script_dir=${script%/*} ;;
    *) script_dir=. ;;
esac
exec /usr/bin/python3 -I "$script_dir/usb_safety.py" "$@"
