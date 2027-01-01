#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")/.."
(( EUID != 0 )) || { echo 'Use an unprivileged account' >&2; exit 1; }
sandbox=$(mktemp -d)
trap 'rm -rf -- "$sandbox"' EXIT
export HOME="$sandbox" XDG_RUNTIME_DIR="$sandbox" TMPDIR="$sandbox"
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C.UTF-8
unset PYTHONPATH PYTHONHOME PYTHONOPTIMIZE GNUPGHOME APT_CONFIG
umask 022
py=/usr/bin/python3
find . \( -path ./lab -o -path ./backup -o -path ./records -o -path ./generated-units \
    -o -path './staging/gen-*' -o -path './staging/.run-*' -o -path './alpha/*.*???????' \) \
    -type d -prune -o -type f \( -name '*.py' -o -name '*.sh' \) -print0 > "$sandbox/files"
sources=()
scripts=(alpha/boot alpha/build alpha/media)
while IFS= read -r -d '' file; do
    case $file in
        *.py) sources+=("$file");;
        *.sh) scripts+=("$file");;
    esac
done < "$sandbox/files"
"$py" -I -c 'import sys, pathlib
for p in sys.argv[1:]: compile(pathlib.Path(p).read_bytes(), p, "exec")
print("Python syntax:", len(sys.argv)-1)' "${sources[@]}"
ruff check --no-cache --select E9,F "${sources[@]}"
for script in "${scripts[@]}"; do
    flags=()
    case $script in
        alpha/boot) flags=(-e SC2054);; # comma-separated QEMU drive options
        alpha/build) flags=(-e SC2024);; # redirects intentionally unprivileged
    esac
    case $(head -n 1 "$script") in
        '#!/bin/sh'*) sh -n "$script";;
        *) bash -n "$script";;
    esac
    shellcheck -S warning "${flags[@]}" "$script"
done
printf 'Shell syntax and ShellCheck: %s\n' "${#scripts[@]}"
"$py" test.py -v
"$py" -m unittest discover -s . -p 'test_*.py' -v
"$py" -m unittest discover -s ci -p 'test_*.py' -v
