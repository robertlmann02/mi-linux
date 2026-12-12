"""Release wiring regression tests; no apt, live dconf or publisher execution."""
import ast
import hashlib
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'packages/mi-linux-default-settings/defaults/dconf-locks/90-mannpro-gnome-hardening'
LOCK_SHA256 = '7cf9d403dd0fdca66f0e172a8558bc260e47133e55ac2a049c2ee5aef5b4940b'


class SourceIntegrationTests(unittest.TestCase):
    def test_lock_bytes_preserved(self):
        self.assertEqual(hashlib.sha256((ROOT / LOCK).read_bytes()).hexdigest(), LOCK_SHA256)

    def test_iso_and_upgrade_dependency(self):
        packages = (ROOT / 'config/package-lists/mi-linux-base.list.chroot').read_text().splitlines()
        self.assertEqual(packages.count('mi-desktop-settings'), 1)
        control = (ROOT / 'packages/mi-linux-default-settings/debian/control').read_text()
        self.assertIn(' mi-desktop-settings (>= 0.1.0-1),', control)
        changelog = (ROOT / 'packages/mi-linux-default-settings/debian/changelog').read_text()
        self.assertIn('mi-linux-default-settings (0.1.0-17)', changelog)

    def test_both_dconf_priorities_keep_settings_fallback(self):
        for name in ('00-mi-linux-defaults', '90-mannpro-gnome-hardening'):
            text = (ROOT / 'packages/mi-linux-default-settings/defaults/dconf' / name).read_text()
            line = next(x for x in text.splitlines() if x.startswith('favorite-apps='))
            favorites = ast.literal_eval(line.split('=', 1)[1])
            self.assertEqual(favorites.count('mi-desktop-settings.desktop'), 1)
            self.assertIn('gnome-control-center.desktop', favorites)
        control = (ROOT / 'packages/mi-linux-default-settings/debian/control').read_text()
        self.assertIn(' gnome-control-center,', control)

    def test_launcher_and_install_manifest(self):
        launcher = (ROOT / 'packages/mi-desktop-settings/mi-desktop-settings.desktop').read_text()
        self.assertIn('Exec=mi-desktop-settings\n', launcher)
        self.assertTrue(os.access(ROOT / 'src/mi-desktop-settings/mi-desktop-settings', os.X_OK))
        manifest = (ROOT / 'packages/mi-desktop-settings/debian/install').read_text()
        self.assertNotIn('mi-desktop-policy', manifest)
        self.assertNotIn('dconf', manifest)
        self.assertIn('usr/share/applications/', manifest)
        rules = (ROOT / 'packages/mi-desktop-settings/debian/rules').read_text()
        self.assertNotIn('--destdir=.', rules)  # dpkg-genbuildinfo expects ../*.deb

    def test_public_docs_and_proposal_only_scope(self):
        text = (ROOT / 'docs/MI-SETTINGS.md').read_text()
        for phrase in ('two passes', 'Close and reopen', 'not packaged', 'not implemented',
                       'not visual QA', 'all existing desktop'):
            self.assertIn(phrase.lower(), text.lower())
        for root in ('src/mi-desktop-settings', 'src/mi-desktop-policy', 'packages/mi-desktop-settings'):
            for file in (ROOT / root).rglob('*'):
                if file.is_relative_to(ROOT / 'packages/mi-desktop-settings/debian/mi-desktop-settings'):
                    continue  # generated Debian staging tree, not public source
                if file.is_file() and '__pycache__' not in file.parts and file.suffix not in ('.deb', '.pyc'):
                    text = file.read_text()
                    self.assertNotIn('/home/', text)
                    self.assertNotIn('MI-SETTINGS-VERIFICATION.txt', text)
                    self.assertNotIn('MI-DESKTOP-IMPLEMENTATION.md', text)

    def test_updater_new_dependencies_only_on_user_action_without_removals(self):
        path = ROOT / 'src/mi-linux-update-manager/mi-linux-update-manager.py'
        tree = ast.parse(path.read_text())
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'UpdateManager')
        method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'install_updates')
        # Exercise the real method AST without importing GTK or executing apt.
        module = ast.Module(body=[method], type_ignores=[])
        namespace = {}
        exec(compile(module, str(path), 'exec'), namespace)
        receiver = Mock()
        namespace['install_updates'](receiver)
        receiver.run_cmd.assert_called_once()
        args, kwargs = receiver.run_cmd.call_args
        self.assertEqual(args[0], 'Install Available Updates')
        self.assertEqual(kwargs, {'needs_root': True})
        cmd = args[1].split('&&', 1)[1]
        tokens = shlex.split(cmd)
        self.assertIn('--with-new-pkgs', tokens)
        self.assertIn('--no-remove', tokens)
        self.assertEqual(tokens[-1], 'upgrade')
        self.assertNotIn('full-upgrade', tokens)
        self.assertNotIn('dist-upgrade', tokens)
        self.assertIn('DPkg::Lock::Timeout=180', tokens)
        self.assertTrue((ROOT / 'packages/mi-linux-update-manager/debian/changelog').read_text().startswith(
            'mi-linux-update-manager (0.1.0-6)'))


class BuildHelperTests(unittest.TestCase):
    def test_parent_and_nested_layouts_clear_stale_and_keep_third_party(self):
        with tempfile.TemporaryDirectory(prefix='mi-build-test-') as temp:
            root = Path(temp)
            (root / 'scripts').mkdir()
            helper = root / 'scripts/build-local-debs.sh'
            shutil.copy2(ROOT / 'scripts/build-local-debs.sh', helper)
            stage = root / 'config/packages.chroot'
            stage.mkdir(parents=True)
            # A real local metadata fixture, never installed on the host.
            import hashlib
            vendor = root / 'vendor-fixture'
            (vendor / 'DEBIAN').mkdir(parents=True)
            (vendor / 'DEBIAN/control').write_text(
                'Package: onlyoffice-desktopeditors\nVersion: 1.0-fixture\nArchitecture: amd64\nMaintainer: Fixture <fixture@example.invalid>\nDescription: Isolated metadata fixture\n')
            vendor_deb = stage / 'onlyoffice-desktopeditors_amd64.deb'
            subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(vendor), str(vendor_deb)], check=True, capture_output=True, timeout=30)
            vendor_sha256 = hashlib.sha256(vendor_deb.read_bytes()).hexdigest()
            (stage / 'third-party_1_all.deb').write_text('keep')
            for name in ('mi-linux-fixture', 'mi-desktop-settings'):
                (root / 'packages' / name / 'debian').mkdir(parents=True)
                for folder in (root / 'packages', root / 'packages' / name, stage):
                    (folder / f'{name}_0.0-1_all.deb').write_text('stale')
            binaries = root / 'bin'
            binaries.mkdir()
            for name, body in {
                'ar': '#!/bin/sh\nexit 0\n',
                'curl': '#!/bin/sh\nexit 99\n',
                'dpkg-buildpackage': '#!/bin/sh\nset -eu\nname=${PWD##*/}\nif [ "$name" = mi-desktop-settings ]; then dest=.; else dest=..; fi\nprintf fresh > "$dest/${name}_1.0-1_all.deb"\n',
            }.items():
                script = binaries / name
                script.write_text(body)
                script.chmod(0o755)
            result = subprocess.run(['sh', str(helper)], env={**os.environ, 'MI_LINUX_ONLYOFFICE_SHA256': vendor_sha256, 'PATH': str(binaries) + os.pathsep + os.environ['PATH']},
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertFalse(list(root.rglob('*_0.0-1_all.deb')))
            for name in ('mi-linux-fixture', 'mi-desktop-settings'):
                self.assertEqual((stage / f'{name}_1.0-1_all.deb').read_text(), 'fresh')
            self.assertEqual((stage / 'third-party_1_all.deb').read_text(), 'keep')


@unittest.skipUnless(shutil.which('dpkg-deb'), 'dpkg-deb not available')
class PublisherCollectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='mi-publish-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.src = self.root / 'source'
        self.dest = self.root / 'stage'
        self.src.mkdir()
        self.dest.mkdir()
        script = (ROOT / 'scripts/publish-apt-repo.sh').read_text()
        # Load only pure collection/preflight functions, never the publisher.
        self.functions = script.split('stage_deb() {', 1)[1].split('\nsudo mkdir -p', 1)[0]
        self.functions = 'stage_deb() {' + self.functions

    def deb(self, filename, package, architecture='all', description='Fixture'):
        build = self.root / ('build-' + str(len(list(self.root.glob('build-*')))))
        (build / 'DEBIAN').mkdir(parents=True)
        (build / 'DEBIAN/control').write_text(
            f'Package: {package}\nVersion: 1.0-1\nArchitecture: {architecture}\nMaintainer: MI Test <test@example.invalid>\nDescription: {description}\n')
        target = self.src / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['dpkg-deb', '--build', str(build), str(target)], check=True, capture_output=True)
        return target

    def run_functions(self, command):
        return subprocess.run(['bash', '-c', 'set -Eeuo pipefail\n' + self.functions + '\n' + command],
                              env={**os.environ, 'TMPDIR': str(self.root)}, capture_output=True, text=True, timeout=30)

    def collect(self):
        return self.run_functions('copy_debs "" ' + shlex.quote(str(self.src)) + ' ' + shlex.quote(str(self.dest)))

    def test_collects_parent_and_nested_settings_only(self):
        self.deb('mi-linux-fixture_1.0-1_all.deb', 'mi-linux-fixture')
        self.deb('mi-desktop-settings/mi-desktop-settings_1.0-1_all.deb', 'mi-desktop-settings')
        self.deb('third-party_1.0-1_all.deb', 'third-party')
        result = self.collect()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in self.dest.iterdir()),
                         ['mi-desktop-settings_1.0-1_all.deb', 'mi-linux-fixture_1.0-1_all.deb'])

    def test_rejects_unexpected_package_despite_filename(self):
        self.deb('mi-desktop-settings_1.0-1_all.deb', 'unexpected-package')
        result = self.collect()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Refusing unexpected package', result.stderr)

    def test_rejects_unsupported_architecture(self):
        self.deb('mi-linux-fixture_1.0-1_arm64.deb', 'mi-linux-fixture', 'arm64')
        result = self.collect()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('unsupported architecture', result.stderr)

    def test_duplicate_filename_conflict_is_rejected(self):
        self.deb('mi-desktop-settings_1.0-1_all.deb', 'mi-desktop-settings', description='First')
        self.deb('nested/mi-desktop-settings_1.0-1_all.deb', 'mi-desktop-settings', description='Different')
        result = self.collect()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Conflicting artifacts', result.stderr)

    def test_missing_tester_source_is_allowed(self):
        result = self.run_functions('copy_debs "" ' + shlex.quote(str(self.root / 'missing')) + ' ' + shlex.quote(str(self.dest)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_existing_pool_immutable_without_real_sudo(self):
        file = self.deb('mi-desktop-settings_1.0-1_all.deb', 'mi-desktop-settings')
        pool = self.root / 'pool'
        pool.mkdir()
        existing = pool / file.name
        existing.write_text('already published different bytes')
        before = existing.read_bytes()
        result = self.run_functions('sudo() { "$@"; }\ncheck_existing_debs ' + shlex.quote(str(self.src)) + ' ' + shlex.quote(str(pool)))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Refusing to overwrite published artifact', result.stderr)
        self.assertEqual(existing.read_bytes(), before)
        shutil.copyfile(file, existing)
        result = self.run_functions('sudo() { "$@"; }\ncheck_existing_debs ' + shlex.quote(str(self.src)) + ' ' + shlex.quote(str(pool)))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_pool_update_block_is_additive_and_suite_scoped(self):
        script = (ROOT / 'scripts/publish-apt-repo.sh').read_text()
        block = '# Additive publication:' + script.split('# Additive publication:', 1)[1].split('\nif ! sudo GNUPGHOME', 1)[0]
        self.assertNotIn('-delete', script)
        self.assertNotIn('rm -', block)
        for suite in ('forky-founder', 'forky-tester'):
            (self.root / suite).mkdir()
            (self.root / 'repo/pool' / suite / 'main/m/mi-linux').mkdir(parents=True)
        old_tester = self.root / 'repo/pool/forky-tester/main/m/mi-linux/old.deb'
        old_tester.write_bytes(b'preserved tester fixture')
        file = self.deb('mi-desktop-settings_1.0-1_all.deb', 'mi-desktop-settings')
        shutil.copyfile(file, self.root / 'forky-founder' / file.name)
        result = self.run_functions('sudo() { "$@"; }\nREPO=' + shlex.quote(str(self.root / 'repo')) + '\n' + block)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(old_tester.read_bytes(), b'preserved tester fixture')
        self.assertEqual(sorted(p.name for p in old_tester.parent.iterdir()), ['old.deb'])
        installed = self.root / 'repo/pool/forky-founder/main/m/mi-linux' / file.name
        self.assertEqual(installed.read_bytes(), file.read_bytes())


if __name__ == '__main__':
    unittest.main()
