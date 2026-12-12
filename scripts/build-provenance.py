#!/usr/bin/env python3
"""Record observed inputs/outputs; this is not a reproducible-build attestation."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def command(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, timeout=30).strip()


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def record(phase, profile):
    paths = command('git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z').split('\0')
    sources = {}
    for rel in paths:
        if rel.startswith(('.build/', 'out/', 'binary/', 'chroot/', 'cache/', '.git/')):
            continue
        path = ROOT / rel
        if path.is_file() and not path.is_symlink():
            sources[rel] = sha256(path)
        elif path.is_symlink():
            sources[rel] = {'symlink': os.readlink(path)}
        elif rel:
            sources[rel] = {'missing': True}
    packages = []
    for path in sorted((ROOT / 'config/packages.chroot').glob('*.deb')):
        packages.append({'path': str(path.relative_to(ROOT)), 'sha256': sha256(path),
                         'identity': command('dpkg-deb', '-f', str(path), 'Package', 'Version', 'Architecture')})
    outputs = {p.name: sha256(p) for pattern in ('*.iso', '*.packages', '*.buildinfo')
               for p in sorted(ROOT.glob(pattern)) if p.is_file()} if phase == 'after' else {}
    return {'schema': 1, 'phase': phase, 'profile': profile,
            'recorded_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
            'source_commit': command('git', 'rev-parse', 'HEAD'),
            'source_date_epoch': os.environ.get('SOURCE_DATE_EPOCH'),
            'git_status': command('git', 'status', '--porcelain', '--untracked-files=all'),
            'tracked_file_sha256': sources, 'local_deb_inputs': packages,
            'tool_versions': {tool: command(tool, '--version') for tool in ('dpkg-deb', 'lb')},
            'output_sha256': outputs,
            'reproducibility': 'Observed recipe and artifact hashes only; network inputs are not locked. Byte reproducibility and boot/install acceptance are NOT established.'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=('before', 'after'))
    parser.add_argument('profile', choices=('live-only', 'installer'))
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    result = record(args.phase, args.profile)
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    temp = args.destination.with_suffix('.tmp')
    temp.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    temp.replace(args.destination)


if __name__ == '__main__':
    main()
