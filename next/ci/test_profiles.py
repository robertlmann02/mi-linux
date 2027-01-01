# SPDX-License-Identifier: GPL-3.0-only
"""Offline checks on actual binary packages, not an installed-system test."""
import fcntl
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

NEXT = Path(__file__).resolve().parents[1]
PYTHON = '/usr/bin/python3'
DEPS = {
    'core': 'base-files apt ca-certificates debian-archive-keyring apparmor nftables '
            'unattended-upgrades linux-image-amd64 systemd-sysv debian-security-support',
    'gnome': 'gnome-core gdm3 network-manager pipewire-audio gnome-software flatpak',
    'desktop': 'mi-linux-core mi-linux-gnome firefox-esr evolution',
    'server': 'mi-linux-core iproute2 systemd-resolved',
}


class Profiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.debs = self.root / 'lab/debs'
        self.debs.parent.mkdir()

    def invoke(self, *args, error=None):
        result = subprocess.run(args, cwd=self.root, capture_output=True, text=True, timeout=180)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        return result.stdout

    def build(self, **kwargs):
        self.invoke(PYTHON, '-I', NEXT / 'build.py', self.debs, **kwargs)

    def test_binary_contract(self):
        self.build()
        self.assertEqual({p.name for p in self.debs.iterdir()},
                         {f'mi-linux-{role}.deb' for role in DEPS})
        for role, deps in DEPS.items():
            with self.subTest(role=role):
                name = 'mi-linux-' + role
                deb = self.debs / (name + '.deb')

                def field(key):
                    return self.invoke('dpkg-deb', '-f', deb, key).strip()

                self.assertEqual(field('Package'), name)
                self.assertEqual(field('Architecture'), 'amd64')
                self.assertEqual(field('Version'), '2027.1~dev1')
                self.assertCountEqual(re.split(r',\s*', field('Depends')), deps.split())
                self.assertFalse(field('Recommends'))
                dest = self.root / role
                self.invoke('dpkg-deb', '-R', deb, dest)
                notice = f'usr/share/doc/{name}/copyright'
                files = {'DEBIAN/control', notice}
                if role == 'core':
                    release = 'usr/lib/mi-linux/release'
                    files.add(release)
                    text = (dest / release).read_text().splitlines()
                    self.assertIn('VERSION_ID="' + field('Version') + '"', text)
                    self.assertIn('DEBIAN_CODENAME=trixie', text)
                self.assertIn('GPL-3.0-only', (dest / notice).read_text())
                self.assertEqual({str(p.relative_to(dest)) for p in dest.rglob('*')
                                  if p.is_symlink() or not p.is_dir()}, files)

    def test_refuse_existing_output(self):
        self.debs.mkdir()
        marker = self.debs / 'mi-linux-core.deb'
        marker.write_bytes(b'prior generation')
        self.build(error='FileExistsError')
        self.assertEqual(marker.read_bytes(), b'prior generation')

    def test_installer_and_version(self):
        recipe = (NEXT / 'alpha/root.sh').read_text()
        desktop, = re.findall(r'^\s*desktop\) p\+=\(([^)]*)\)', recipe, re.M)
        desktop = desktop.split()
        self.assertLessEqual({'calamares', 'calamares-settings-debian', 'user-setup'}, set(desktop))
        self.assertRegex(recipe, r'(?m)^\s*server\) p\+=\(/inputs/mi-linux-server\.deb\);;')
        self.assertIn('systemctl set-default multi-user.target', recipe)
        for path in ('README.md', 'RELEASE.md', 'alpha/media', 'alpha/root.sh'):
            with self.subTest(path=path):
                self.assertRegex((NEXT / path).read_text(), r'\b2027\.1\b')

    def test_unit_templates(self):
        self.invoke(PYTHON, '-I', NEXT / 'units.py')
        units = self.root / 'generated-units'
        modes = {'advisory', 'daily', 'weekly', 'monthly', 'quarterly'}
        self.assertEqual({p.name for p in units.glob('*.timer')},
                         {f'mi-next-{mode}.timer' for mode in modes})
        for mode in modes:
            timer = (units / f'mi-next-{mode}.timer').read_text()
            self.assertIn(f'Unit=mi-next@{mode}.service\n', timer)
        service = (units / 'mi-next@.service').read_text().splitlines()
        self.assertIn('NoNewPrivileges=yes', service)
        self.assertIn('UMask=0077', service)

    def test_bad_baseline_records_failure_without_promotion(self):
        records = self.root / 'records'
        records.mkdir()
        shutil.copyfile(NEXT / 'ops.py', self.root / 'ops.py')
        (self.root / 'baseline.sha256').write_text('0' * 64 + '  ops.py\n')
        self.invoke(PYTHON, '-I', 'ops.py', 'quarterly', 'test', error='failed')
        report, = records.glob('*.failed.json')
        failure = json.loads(report.read_text())
        self.assertIs(failure['publish'], False)
        self.assertEqual(failure['status'], 'Unknown')
        self.assertFalse((records / 'test-quarterly.json').exists())

    def test_disposable_archive(self):
        self.build()
        stage = self.root / 'staging'
        stage.mkdir(mode=0o700)
        script = stage / 'stage.py'
        shutil.copyfile(NEXT / 'staging/stage.py', script)
        cmd = (PYTHON, '-I', script)
        self.invoke(*cmd, 'refresh')
        current = stage / 'current'
        generation = current.resolve(strict=True)
        self.assertEqual(generation.parent, stage)
        self.assertFalse(list(stage.glob('.run-*')))
        self.assertFalse(list(stage.rglob('private-keys-v1.d')))
        monitor = self.invoke(*cmd, 'monitor')
        for edition in ('server', 'desktop'):
            suite = f'mi-{edition}-staging'
            self.assertIn(suite + ': authenticated', monitor)
            log = (current / (suite + '.log')).read_text()
            for result in ('is expired', 'tamper rejected', 'APT authenticated ' + suite):
                self.assertIn(result, log)
        with (stage / '.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.invoke(*cmd, 'refresh', error='lock held')
        package = self.debs / 'mi-linux-core.deb'
        digest = hashlib.sha256(package.read_bytes()).hexdigest()
        self.assertIn(digest, (current / 'SHA256SUMS').read_text())
        package.write_bytes(b'changed')
        self.invoke(*cmd, 'monitor', error='lab input drift')
        package.unlink()
        self.invoke(*cmd, 'refresh', error='unexpected input set')
        self.assertEqual(current.resolve(strict=True), generation)
        self.assertFalse(list(stage.glob('.run-*')))
