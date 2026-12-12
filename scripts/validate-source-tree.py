#!/usr/bin/env python3
"""Bounded read-only source syntax/credential check; never delete user files."""
import ast
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SECRET = re.compile(r'gho_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY|(?:TOKEN|SECRET)=\S+')


def main():
    result = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=ROOT, check=True,
                            capture_output=True, timeout=30)
    failed = False
    for rel in result.stdout.decode().split('\0'):
        if not rel or rel.startswith(('source-snapshots/', '.build/', 'out/', 'chroot/', 'cache/', 'binary/')):
            continue
        path = ROOT / rel
        if path.is_symlink() or not path.is_file():
            continue
        data = path.read_bytes()
        if b'\0' in data:
            continue
        try:
            text = data.decode('utf-8')
        except UnicodeDecodeError:
            continue
        try:
            if path.suffix == '.py':
                ast.parse(text, filename=rel)
            elif text.startswith('#!') and ('/sh' in text.splitlines()[0] or 'bash' in text.splitlines()[0]):
                shell = 'bash' if 'bash' in text.splitlines()[0] else 'sh'
                subprocess.run([shell, '-n', str(path)], check=True, timeout=10)
        except (SyntaxError, subprocess.SubprocessError) as error:
            print(f'{rel}: {error}', file=sys.stderr)
            failed = True
        if rel not in ('scripts/validate-source-tree.py', 'scripts/validate-tree.sh'):
            for number, line in enumerate(text.splitlines(), 1):
                # Keep documented placeholder values, not arbitrary secret lines.
                if SECRET.search(line) and not any(p in line for p in ('your-r2-secret-access-key', 'scoped-cloudflare-api-token')):
                    print(f'{rel}:{number}: potential credential (value withheld)', file=sys.stderr)
                    failed = True
    if not failed:
        print('MI Linux source validation passed (syntax/static scan only)')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
