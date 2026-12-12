#!/usr/bin/env python3
"""Fail-closed reviewed snapshot policy and generated-source reconciliation."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
KEY = '/usr/share/keyrings/debian-archive-keyring.gpg'
OPTIONS = f'[check-valid-until=no signed-by={KEY}]'


def mirrors(policy):
    stamp = policy['snapshot_date'].replace('-', '') + 'T000000Z'
    return (f'https://snapshot.debian.org/archive/debian/{stamp}/',
            f'https://snapshot.debian.org/archive/debian-security/{stamp}/')


def expected_stanzas(policy):
    mirror, security = mirrors(policy)
    common = {'Types': 'deb', 'Components': ' '.join(policy['components']),
              'Check-Valid-Until': 'no', 'Signed-By': KEY}
    return [dict(common, URIs=mirror, Suites='forky forky-updates'),
            dict(common, URIs=security, Suites='forky-security')]


def stanzas(text):
    paragraphs = []
    current = {}
    for line in text.splitlines() + ['']:
        if not line.strip():
            if current:
                paragraphs.append(current); current = {}
        elif line.startswith('#'):
            continue
        else:
            if line[:1].isspace() or ': ' not in line:
                raise ValueError('Unexpected source syntax')
            key, value = line.split(': ', 1)
            if key in current:
                raise ValueError('Duplicate source field')
            current[key] = value
    return paragraphs


def load_policy(root=ROOT):
    policy = json.loads((root / 'config/build-inputs.json').read_text())
    if policy.get('schema') != 1 or policy.get('distribution') != 'forky' or policy.get('architecture') != 'amd64' or policy.get('components') != ['main', 'contrib', 'non-free', 'non-free-firmware']:
        raise ValueError('Unreviewed build input policy')
    release = dt.date.fromisoformat(policy['release_date'])
    snapshot = dt.date.fromisoformat(policy['snapshot_date'])
    if release.isoformat() != policy['release_date'] or snapshot.isoformat() != policy['snapshot_date'] or release > dt.date.today() or release.day != 1 or release.month not in (1, 4, 7, 10):
        raise ValueError('Invalid/future reviewed release date')
    month = release.month - 6
    expected = dt.date(release.year if month > 0 else release.year - 1, month if month > 0 else month + 12, 1)
    if snapshot != expected:
        raise ValueError('Snapshot must be reviewed release minus six calendar months')
    package_list = (root / 'config/package-lists/mi-linux-base.list.chroot').read_text()
    requested = {line.strip() for line in package_list.splitlines() if line.strip() and not line.startswith('#')}
    if requested & {'calamares', 'calamares-settings-debian'}:
        raise ValueError('Supported profiles may not stage the legacy Calamares installer')
    includes = root / 'config/includes.chroot'
    if (includes / 'etc/calamares').exists():
        raise ValueError('Legacy installer configuration remains active')
    for launcher in includes.rglob('*.desktop'):
        text = launcher.read_text()
        if 'Exec=calamares' in text or 'add-calamares-desktop-icon' in text:
            raise ValueError('Legacy installer launcher remains active')
    for rel in ('config/includes.chroot/etc/apt/sources.list.d/debian.sources',
                'packages/mi-linux-default-settings/defaults/apt/sources.list.d/debian.sources'):
        if stanzas((root / rel).read_text()) != expected_stanzas(policy):
            raise ValueError(f'Installed source payload does not match reviewed build inputs: {rel}')
    return policy


def reconcile(apt, policy):
    """Only rewrite exact upstream-generated definitions. Validate before mutation."""
    apt = Path(apt)
    for path in (apt, apt / 'sources.list.d'):
        if path.is_symlink() or not path.is_dir():
            raise ValueError('Unsafe APT policy directory')
    mirror, security = mirrors(policy)
    components = ' '.join(policy['components'])
    allowed = {(mirror, 'forky'), (mirror, 'forky-updates'), (security, 'forky-security')}
    paths = [apt / 'sources.list', apt / 'sources.list.d/debian.list', apt / 'sources.list.d/zz-sources.list']
    staged = []
    for path in paths:
        if path.is_symlink():
            raise ValueError('Generated policy file is a symlink')
        if not path.exists():
            continue
        lines = []
        for line in path.read_text().splitlines():
            if not line or line.startswith('#'):
                continue
            match = re.fullmatch(r'deb (?:' + re.escape(OPTIONS) + r' )?(\S+) (\S+) (.+)', line)
            if not match or (match[1], match[2]) not in allowed or match[3] != components:
                raise ValueError(f'Unexpected generated source: {path.name}')
            lines.append(f'deb {OPTIONS} {match[1]} {match[2]} {components}\n')
        staged.append((path, ''.join(lines)))
    runtime = apt / 'sources.list.d/debian.sources'
    if runtime.is_symlink():
        raise ValueError('Runtime Debian sources are a symlink')
    active_runtime = runtime.exists()
    if active_runtime and stanzas(runtime.read_text()) != expected_stanzas(policy):
        raise ValueError('Runtime Debian policy drift')
    for path, text in staged:
        if active_runtime:
            path.unlink()
        else:
            path.write_text(text)


def verify_generated(root, policy, profile):
    assignments = {}
    for name in ('bootstrap', 'chroot', 'binary', 'common'):
        path = root / 'config' / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('Run auto/config before building')
        assignments.update(re.findall(r'^([A-Z_]+)="([^"\n]*)"', path.read_text(), re.M))
    mirror, security = mirrors(policy)
    for prefix in ('LB_', 'LB_PARENT_'):
        for phase in ('BOOTSTRAP', 'CHROOT', 'BINARY', 'DEBIAN_INSTALLER'):
            if assignments.get(prefix + 'MIRROR_' + phase) != mirror:
                raise ValueError('Generated mirror/input policy mismatch; rerun auto/config')
        for phase in ('CHROOT', 'BINARY'):
            if assignments.get(prefix + 'MIRROR_' + phase + '_SECURITY') != security:
                raise ValueError('Generated security mirror/input policy mismatch')
    expected = {'LB_ARCHITECTURE': 'amd64',
                'LB_DISTRIBUTION': 'forky', 'LB_DISTRIBUTION_CHROOT': 'forky', 'LB_DISTRIBUTION_BINARY': 'forky',
                'LB_PARENT_DISTRIBUTION': 'forky', 'LB_PARENT_DISTRIBUTION_CHROOT': 'forky', 'LB_PARENT_DISTRIBUTION_BINARY': 'forky',
                'LB_DEBIAN_INSTALLER_DISTRIBUTION': 'forky', 'LB_PARENT_DEBIAN_INSTALLER_DISTRIBUTION': 'forky',
                'LB_ARCHIVE_AREAS': ' '.join(policy['components']), 'LB_PARENT_ARCHIVE_AREAS': ' '.join(policy['components']),
                'APT_OPTIONS': '-o Acquire::Languages=none -o APT::Update::Error-Mode=any',
                'LB_APT_SECURE': 'true', 'LB_SECURITY': 'true', 'LB_UPDATES': 'true',
                'LB_BACKPORTS': 'false', 'LB_PROPOSED_UPDATES': 'false',
                'LB_APT_SOURCE_ARCHIVES': 'false',
                'LB_DEBIAN_INSTALLER': 'none' if profile == 'live-only' else 'live',
                'LB_DEBIAN_INSTALLER_GUI': 'false' if profile == 'live-only' else 'true'}
    mismatches = [key for key, value in expected.items() if assignments.get(key) != value]
    if profile not in ('live-only', 'installer') or mismatches:
        raise ValueError('Generated profile/trust settings differ from reviewed policy: ' + ', '.join(mismatches))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('stamp', 'release-date', 'verify', 'reconcile', 'verify-generated'))
    parser.add_argument('apt_directory', nargs='?', type=Path)
    args = parser.parse_args()
    policy = load_policy()
    if args.action == 'stamp':
        print(policy['snapshot_date'].replace('-', '') + 'T000000Z')
    elif args.action == 'release-date':
        print(policy['release_date'])
    elif args.action == 'verify-generated':
        if args.apt_directory is None:
            parser.error('verify-generated requires a profile')
        verify_generated(ROOT, policy, str(args.apt_directory))
    elif args.action == 'reconcile':
        if args.apt_directory is None:
            parser.error('reconcile requires the image APT directory')
        reconcile(args.apt_directory, policy)


if __name__ == '__main__':
    main()
