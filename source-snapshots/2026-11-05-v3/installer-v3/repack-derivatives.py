#!/usr/bin/env python3
"""Public portable reconstruction of historical MI Linux v3 udeb overlays.
New export utility, 2026-12-06. SPDX-License-Identifier: GPL-3.0-or-later
Default is read-only verification; --build explicitly reconstructs packages.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
ASSIGN = {
    'base-installer': [
        'usr/lib/base-installer/library.sh',
        'usr/lib/mi-founder-sources',
        'usr/lib/mi-founder-source-cache',
        'usr/lib/mi-founder-sources-enabled',
        'usr/lib/finish-install.d/05mi-founder-sources',
        'usr/lib/finish-install.d/94zz-mi-founder-sources',
    ],
    'live-installer': ['var/lib/dpkg/info/live-installer.postinst'],
    'apt-setup-udeb': ['usr/bin/apt-setup'],
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stock', type=Path, help='directory containing authenticated original Debian udebs')
    ap.add_argument('--build', action='store_true', help='reconstruct derivatives; not byte-reproducibility proof')
    ap.add_argument('--output', type=Path, default=Path('rebuilt-udebs'))
    args = ap.parse_args()
    rows = json.loads((ROOT / 'historical/derivative-provenance.json').read_text())
    manifest = json.loads((ROOT / 'historical/runtime-acceptance-manifest.json').read_text())
    for row in rows:
        record = row['stock']['record']
        stock = args.stock / Path(record['Filename']).name
        if not stock.is_file() or sha(stock) != record['SHA256'] or stock.stat().st_size != int(record['Size']):
            raise SystemExit('Missing or unauthenticated stock input: ' + stock.name)
        for rel in ASSIGN[row['package']]:
            source = ROOT / 'historical/replacement' / rel
            if sha(source) != manifest[rel]['sha256']:
                raise SystemExit('Overlay content mismatch: ' + rel)
            if format(source.stat().st_mode & 0o777, '04o') != manifest[rel]['mode']:
                raise SystemExit('Overlay mode mismatch: ' + rel)
    print('PASS: 3 stock input hashes/sizes and 8 runtime overlay hashes/modes')
    if not args.build:
        return
    args.output.mkdir(parents=True, exist_ok=True)
    for row in rows:
        record = row['stock']['record']
        stock = args.stock / Path(record['Filename']).name
        destination = args.output / Path(row['derivative_path']).name
        if destination.exists():
            raise SystemExit('Refusing to overwrite: ' + str(destination))
        with tempfile.TemporaryDirectory(prefix='mi-linux-v3-repack-') as temporary:
            tree = Path(temporary) / 'package'
            subprocess.run(['dpkg-deb', '-R', str(stock), str(tree)], check=True)
            for rel in ASSIGN[row['package']]:
                target = tree / ('DEBIAN/postinst' if rel == 'var/lib/dpkg/info/live-installer.postinst' else rel)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / 'historical/replacement' / rel, target)
                target.chmod(int(manifest[rel]['mode'], 8))
            control = tree / 'DEBIAN/control'
            text = control.read_text()
            if re.search(r'^Version: (.+)$', text, re.M)[1] != record['Version']:
                raise SystemExit('Unexpected original package version')
            control.write_text(re.sub(r'^Version: .+$', 'Version: ' + row['derivative_version'], text, flags=re.M))
            subprocess.run(['dpkg-deb', '--root-owner-group', '-Zgzip', '-b', str(tree), str(destination.resolve())], check=True)
            print(json.dumps({'file': destination.name, 'sha256': sha(destination), 'historical_sha256': row['derivative_sha256'], 'byte_identical': sha(destination) == row['derivative_sha256']}))

if __name__ == '__main__':
    main()
