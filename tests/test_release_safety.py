"""Source-only safety regressions. No root, device writes, APT or ISO builds."""
import copy
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / filename)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


usb = load('usb_safety', 'usb_safety.py')
quarterly = load('quarterly', 'mi-linux-quarterly-update.py')
provenance = load('build_provenance', 'build-provenance.py')


class USBSafetyTests(unittest.TestCase):
    def setUp(self):
        self.disk = {'name': 'sdb', 'path': '/dev/sdb', 'type': 'disk', 'size': 8192,
                     'rm': True, 'ro': False, 'maj:min': '8:16', 'mountpoints': [None],
                     'serial': 'fixture', 'children': [{'path': '/dev/sdb1', 'maj:min': '8:17',
                                                       'mountpoints': [None]}]}

    def validate(self, swaps=()):
        return usb.validate_target({'blockdevices': [self.disk]}, '/dev/sdb', 4096, swaps)

    def test_unused_whole_removable_disk(self):
        self.assertEqual(self.validate()['serial'], 'fixture')

    def test_running_root_disk_ancestor_rejected(self):
        self.disk['children'][0]['children'] = [{'path': '/dev/mapper/root', 'mountpoints': ['/']}]
        with self.assertRaisesRegex(ValueError, 'mounted'):
            self.validate()

    def test_every_descendant_mount_rejected(self):
        for mount in ('/boot', '/home', '/run/media/user/USB', '[SWAP]'):
            with self.subTest(mount=mount):
                self.disk['children'][0]['mountpoints'] = [mount]
                with self.assertRaises(ValueError):
                    self.validate()

    def test_active_swap_rejected(self):
        with self.assertRaisesRegex(ValueError, 'swap'):
            self.validate(['8:17'])

    def test_missing_mount_state_rejected(self):
        del self.disk['mountpoints']
        with self.assertRaises(ValueError):
            self.validate()

    def test_nonremovable_readonly_partition_and_undersized_rejected(self):
        for key, value in [('rm', False), ('ro', True), ('type', 'part'), ('size', 1)]:
            with self.subTest(key=key):
                original = copy.deepcopy(self.disk)
                self.disk[key] = value
                with self.assertRaises(ValueError):
                    self.validate()
                self.disk = original

    def test_ambiguous_device_rejected(self):
        with self.assertRaises(ValueError):
            usb.validate_target({'blockdevices': [self.disk, self.disk]}, '/dev/sdb', 1)

    # Descriptor-backed main/write regressions live in test_usb_descriptors.py.


class APTPolicyTests(unittest.TestCase):
    def release(self, payload=b'index'):
        return f'Suite: fixture\nSHA256:\n {hashlib.sha256(payload).hexdigest()} {len(payload)} main/binary-amd64/Packages.gz\nSHA512:\n ignored\n'.encode()

    def test_index_bound_to_release(self):
        self.assertTrue(quarterly.verify_index(self.release(), b'index', 'main/binary-amd64/Packages.gz'))

    def test_modified_index_or_size_rejected(self):
        self.assertFalse(quarterly.verify_index(self.release(), b'INDEX', 'main/binary-amd64/Packages.gz'))
        self.assertFalse(quarterly.verify_index(self.release().replace(b' 5 ', b' 9 '), b'index', 'main/binary-amd64/Packages.gz'))

    def test_duplicate_index_rejected(self):
        release = self.release().split(b'SHA512:')[0]
        release += release.splitlines()[2] + b'\n'
        self.assertFalse(quarterly.verify_index(release, b'index', 'main/binary-amd64/Packages.gz'))

    def test_downloaded_wrong_primary_key_is_rejected(self):
        output = 'pub:::::::::\nfpr:::::::::DEADBEEF:\n'
        with mock.patch.object(quarterly, 'run', return_value={'returncode': 0, 'output': output}):
            with self.assertRaisesRegex(ValueError, 'fingerprint'):
                quarterly.verify_archive_key(Path('fixture.gpg'), Path('fixture-home'))

    def test_downloaded_additional_primary_key_is_rejected(self):
        output = f'pub:::::::::\nfpr:::::::::{quarterly.KEY_FP}:\npub:::::::::\nfpr:::::::::UNREVIEWED:\n'
        with mock.patch.object(quarterly, 'run', return_value={'returncode': 0, 'output': output}):
            with self.assertRaisesRegex(ValueError, 'fingerprint'):
                quarterly.verify_archive_key(Path('fixture.gpg'), Path('fixture-home'))

    def test_isolated_apt_probe_has_strict_update_and_no_host_configuration(self):
        def fake_run(cmd, **kwargs):
            if cmd[0] in ('apt-get', 'apt-cache'):
                config = Path(kwargs['env']['APT_CONFIG'])
                self.assertTrue(config.is_file())
                text = config.read_text()
                self.assertIn('#clear APT::Architectures;', text)
                self.assertIn('Dir::Etc::parts', text)
                self.assertIn('APT::Update::Error-Mode=any', cmd)
            return {'returncode': 100, 'output': 'fixture: no network attempted'}
        with mock.patch.object(quarterly, 'fetch', return_value=b'fixture'), \
             mock.patch.object(quarterly, 'verify_archive_key'), \
             mock.patch.object(quarterly, 'run', side_effect=fake_run):
            result = quarterly.apt_client_check(dt.date(2026, 4, 1), dt.date(2026, 10, 1))
        self.assertFalse(result['update_ok'])
        self.assertFalse(result['uses_expected_founder_snapshot'])

    def test_future_or_nonquarter_dates_fail_before_network(self):
        for date in ('9999-01-01', '2026-02-01', '20261001'):
            with self.subTest(date=date), mock.patch.object(quarterly.sys, 'argv', ['quarterly', '--release-date', date]), \
                 mock.patch.object(quarterly, 'write_report') as write:
                with self.assertRaises(SystemExit):
                    quarterly.main()
                write.assert_not_called()

    def test_metadata_fetch_refuses_non_https_and_unreviewed_origins(self):
        with mock.patch.object(quarterly.urllib.request, 'urlopen') as opening:
            credential_url = 'https://' + ':'.join(('fixture-user', 'fixture-password')) + '@apt.mannindustries.org/key'
            for url in ('file:///etc/passwd', 'http://apt.mannindustries.org/key', 'https://unreviewed.invalid/key', credential_url):
                with self.subTest(url=url), self.assertRaises(ValueError):
                    quarterly.fetch(url)
            opening.assert_not_called()

    def test_six_calendar_months_handles_leap_year(self):
        self.assertEqual(quarterly.subtract_months(dt.date(2024, 8, 31), 6), dt.date(2024, 2, 29))

    def test_global_expiry_exception_absent(self):
        text = (ROOT / 'config/includes.chroot/etc/apt/apt.conf.d/99mi-linux-snapshot-policy').read_text()
        self.assertNotIn('Acquire::Check-Valid-Until "false"', text)

    def test_security_delay_is_separate_and_not_claimed_implemented(self):
        policy = json.loads((ROOT / 'config/update-policy.json').read_text())
        self.assertEqual(policy['feature_channel']['delay_calendar_months'], 6)
        self.assertEqual(policy['security_channel']['delay_calendar_months'], 0)
        self.assertEqual(policy['security_channel']['status'], 'not-implemented')

    def test_publisher_missing_key_stops_before_repository_writes(self):
        with tempfile.TemporaryDirectory() as td:
            bindir = Path(td)
            sudo = bindir / 'sudo'
            sudo.write_text('#!/bin/sh\ncase "$*" in "-n true") exit 0;; *gpg*) exit 2;; *) echo unexpected-write >&2; exit 99;; esac\n')
            sudo.chmod(0o755)
            env = dict(os.environ, PATH=f'{bindir}:' + os.environ['PATH'])
            proc = subprocess.run(['bash', str(ROOT / 'scripts/publish-apt-repo.sh')], env=env, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn('unexpected-write', proc.stderr)


class BuildShellTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ('auto', 'scripts', 'bin'):
            (self.root / name).mkdir()
        shutil.copyfile(ROOT / 'scripts/build-inputs.py', self.root / 'scripts/build-inputs.py')
        for rel in ('config/build-inputs.json', 'config/package-lists/mi-linux-base.list.chroot',
                    'config/includes.chroot/etc/apt/sources.list.d/debian.sources',
                    'packages/mi-linux-default-settings/defaults/apt/sources.list.d/debian.sources'):
            dest = self.root / rel; dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, dest)
        for filename in ('config', 'build'):
            shutil.copyfile(ROOT / 'auto' / filename, self.root / 'auto' / filename)
        self.env = dict(os.environ, PATH=str(self.root / 'bin') + ':' + os.environ['PATH'], SOURCE_DATE_EPOCH='1')
        self.executable('bin/lb', '#!/bin/sh\nprintf "%s\\n" "$@"\nexit "${LB_EXIT:-0}"\n')

    def executable(self, rel, text):
        path = self.root / rel; path.write_text(text); path.chmod(0o755)

    def config(self, *args, **env):
        return subprocess.run(['sh', str(self.root / 'auto/config'), *args], env=dict(self.env, **env), cwd=self.root, capture_output=True, text=True, timeout=10)

    def test_live_only_default(self):
        proc = self.config()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('--debian-installer\nnone', proc.stdout)
        self.assertEqual((self.root / '.build/profile').read_text(), 'live-only\n')

    def test_explicit_stock_graphical_installer_profile(self):
        proc = self.config(MI_LINUX_BUILD_PROFILE='installer')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('--debian-installer\nlive', proc.stdout)
        self.assertIn('--debian-installer-gui\ntrue', proc.stdout)

    def test_failed_reconfiguration_removes_old_profile_marker(self):
        self.assertEqual(self.config().returncode, 0)
        self.env['LB_EXIT'] = '19'
        self.assertEqual(self.config(MI_LINUX_BUILD_PROFILE='installer').returncode, 19)
        self.assertFalse((self.root / '.build/profile').exists())

    def test_clean_is_scoped_to_recipe_and_keeps_receipts(self):
        shutil.copyfile(ROOT / 'auto/clean', self.root / 'auto/clean')
        self.assertEqual(self.config().returncode, 0)
        receipt = self.root / '.build/previous.json'; receipt.write_text('keep')
        self.executable('bin/lb', '#!/bin/sh\npwd\n')
        proc = subprocess.run(['sh', str(self.root / 'auto/clean')], env=self.env, cwd=self.root.parent, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), str(self.root))
        self.assertFalse((self.root / '.build/profile').exists())
        self.assertEqual(receipt.read_text(), 'keep')

    def test_native_live_build_configuration_pins_every_mirror_without_building(self):
        if not Path('/usr/bin/lb').is_file():
            self.skipTest('Native live-build unavailable')
        shutil.copytree(ROOT / 'config/live-build', self.root / 'config/live-build')
        env = dict(self.env, PATH='/usr/sbin:/usr/bin:/sbin:/bin')
        proc = subprocess.run(['sh', str(self.root / 'auto/config')], cwd=self.root, env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        generated = '\n'.join((self.root / 'config' / name).read_text() for name in ('bootstrap', 'chroot', 'binary', 'common'))
        assignments = dict(__import__('re').findall(r'^(LB_[A-Z_]+)="([^"\n]*)"', generated, __import__('re').M))
        for key, value in assignments.items():
            if 'MIRROR' in key and value:
                self.assertTrue(value.startswith('https://snapshot.debian.org/archive/'), (key, value))
                self.assertIn('/20260401T000000Z/', value)
        self.assertEqual(assignments['LB_APT_SECURE'], 'true')
        self.assertEqual(assignments['LB_DEBIAN_INSTALLER'], 'none')
        inputs = load('generated_build_inputs', 'build-inputs.py')
        inputs.verify_generated(self.root, inputs.load_policy(self.root), 'live-only')
        binary = self.root / 'config/bootstrap'
        binary.write_text(binary.read_text().replace('20260401T000000Z', '20260701T000000Z'))
        with self.assertRaises(ValueError):
            inputs.verify_generated(self.root, inputs.load_policy(self.root), 'live-only')
        installer = subprocess.run(['sh', str(self.root / 'auto/config')], cwd=self.root, env=dict(env, MI_LINUX_BUILD_PROFILE='installer'), capture_output=True, text=True, timeout=30)
        self.assertEqual(installer.returncode, 0, installer.stdout + installer.stderr)
        inputs.verify_generated(self.root, inputs.load_policy(self.root), 'installer')
        self.assertNotIn('Check-Valid-Until=false', generated)

    def test_unknown_profile_and_override_rejected(self):
        self.assertEqual(self.config(MI_LINUX_BUILD_PROFILE='oops').returncode, 2)
        self.assertEqual(self.config('--debian-installer=live').returncode, 2)

    def test_builder_exit_status_preserved_and_recorded(self):
        self.assertEqual(self.config().returncode, 0)
        (self.root / 'scripts/build-inputs.py').write_text('# Isolated build-policy dependency fixture\n')
        self.executable('scripts/build-local-debs.sh', '#!/bin/sh\nexit 0\n')
        (self.root / 'scripts/build-provenance.py').write_text('import sys\nfrom pathlib import Path\nPath(sys.argv[3]).write_text("fixture dependency")\n')
        proc = subprocess.run(['bash', str(self.root / 'auto/build')], env=dict(self.env, LB_EXIT='17'), cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 17, proc.stderr)
        runs = list((self.root / '.build').glob('run.*'))
        self.assertEqual(len(runs), 1)
        self.assertEqual((runs[0] / 'exit-status').read_text(), '17\n')
        self.assertFalse((runs[0] / 'after.json').exists())

    def test_logger_failure_is_not_silently_successful(self):
        self.assertEqual(self.config().returncode, 0)
        (self.root / 'scripts/build-inputs.py').write_text('# Isolated build-policy dependency fixture\n')
        self.executable('scripts/build-local-debs.sh', '#!/bin/sh\nexit 0\n')
        (self.root / 'scripts/build-provenance.py').write_text('')
        self.executable('bin/tee', '#!/bin/sh\ncat >/dev/null\nexit 23\n')
        proc = subprocess.run(['bash', str(self.root / 'auto/build')], env=self.env, cwd=self.root, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 23, proc.stderr)

    def test_provenance_hashes_uncommitted_inputs_and_manifest_outputs(self):
        source = self.root / 'new-source.py'; source.write_text('print("fixture")\n')
        package = self.root / 'config/packages.chroot/vendor.deb'
        package.parent.mkdir(parents=True); package.write_bytes(b'fixture deb bytes')
        output = self.root / 'image.iso'; output.write_bytes(b'fixture ISO bytes')
        def command(*args):
            if args[:2] == ('git', 'ls-files'):
                return 'new-source.py\0missing-source\0'
            if args == ('git', 'rev-parse', 'HEAD'):
                return 'a' * 40
            if args[:2] == ('git', 'status'):
                return '?? new-source.py'
            return 'fixture identity/version'
        with mock.patch.object(provenance, 'ROOT', self.root), mock.patch.object(provenance, 'command', side_effect=command):
            result = provenance.record('after', 'live-only')
        self.assertEqual(result['tracked_file_sha256']['new-source.py'], hashlib.sha256(source.read_bytes()).hexdigest())
        self.assertEqual(result['tracked_file_sha256']['missing-source'], {'missing': True})
        self.assertEqual(result['local_deb_inputs'][0]['sha256'], hashlib.sha256(package.read_bytes()).hexdigest())
        self.assertEqual(result['output_sha256']['image.iso'], hashlib.sha256(output.read_bytes()).hexdigest())
        self.assertIn('NOT established', result['reproducibility'])

    def test_runtime_source_drift_and_mirror_overrides_fail_closed(self):
        self.assertEqual(self.config('--mirror-bootstrap=https://deb.debian.org/debian').returncode, 2)
        path = self.root / 'packages/mi-linux-default-settings/defaults/apt/sources.list.d/debian.sources'
        path.write_text(path.read_text().replace('20260401T000000Z', '20260701T000000Z'))
        self.assertNotEqual(self.config().returncode, 0)
        self.assertFalse((self.root / '.build/profile').exists())

    def test_publisher_run_uses_literal_argv_not_command_text(self):
        script = (ROOT / 'scripts/publish-mi-linux-r2.sh').read_text()
        function = 'run() {' + script.split('run() {', 1)[1].split('\nneed_file()', 1)[0]
        marker = self.root / 'should-not-exist'
        payload = "quoted'; touch " + str(marker) + '; #'
        env = dict(self.env, PAYLOAD=payload)
        proc = subprocess.run(['bash', '-c', function + '\nDRY_RUN=0\nrun printf "%s" "$PAYLOAD"'], env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.endswith(payload))
        self.assertFalse(marker.exists())

    def test_publisher_dry_run_never_rewrites_website(self):
        image = self.root / "quoted'image.iso"; image.write_bytes(b'isolated fixture, not a bootable image')
        for algorithm in ('sha256', 'sha512'):
            image.with_suffix(image.suffix + '.' + algorithm).write_text(hashlib.new(algorithm, image.read_bytes()).hexdigest() + '  ' + image.name + '\n')
        image.with_suffix(image.suffix + '.sig').write_text('signature fixture; never published')
        website = self.root / 'website'; website.mkdir()
        page = website / 'index.html'; page.write_text('https://downloads.example.com/mi-linux/founder-preview')
        env = dict(self.env, MI_LINUX_ISO=str(image), MI_LINUX_WEBSITE_DIR=str(website), UPDATE_WEBSITE='1', MI_LINUX_R2_PUBLIC_BASE='https://example.invalid')
        proc = subprocess.run(['bash', str(ROOT / 'scripts/publish-mi-linux-r2.sh'), '--dry-run'], cwd=self.root, env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(page.read_text(), 'https://downloads.example.com/mi-linux/founder-preview')
        self.assertEqual(list(website.iterdir()), [page])

    def test_vendor_pin_required_before_deleting_existing_artifacts(self):
        shutil.copyfile(ROOT / 'scripts/build-local-debs.sh', self.root / 'scripts/build-local-debs.sh')
        (self.root / 'packages').mkdir(exist_ok=True)
        saved = self.root / 'packages/mi-linux-fixture.deb'; saved.write_text('preserve')
        env = dict(self.env); env.pop('MI_LINUX_ONLYOFFICE_SHA256', None)
        proc = subprocess.run(['sh', str(self.root / 'scripts/build-local-debs.sh')], env=env, capture_output=True, timeout=10)
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(saved.read_text(), 'preserve')

    def test_validate_tree_is_nonmutating_and_uses_bash_for_bash(self):
        shutil.copyfile(ROOT / 'scripts/validate-source-tree.py', self.root / 'scripts/validate-source-tree.py')
        cache = self.root / '__pycache__/preserved.pyc'; cache.parent.mkdir(); cache.write_bytes(b'keep')
        shell = self.root / 'bash-script'; shell.write_text('#!/bin/bash\nx=(one two)\n')
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True, timeout=10)
        subprocess.run(['git', '-C', str(self.root), 'add', 'bash-script'], check=True, timeout=10)
        proc = subprocess.run(['python3', str(self.root / 'scripts/validate-source-tree.py')], capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(cache.read_bytes(), b'keep')


class BuildInputCouplingTests(unittest.TestCase):
    def setUp(self):
        self.inputs = load('build_inputs', 'build-inputs.py')

    def test_reviewed_snapshot_matches_both_runtime_payloads(self):
        policy = self.inputs.load_policy(ROOT)
        self.assertEqual(policy['snapshot_date'], '2026-04-01')
        self.assertEqual(policy['release_date'], '2026-10-01')

    def test_supported_profiles_do_not_stage_legacy_installer_payload(self):
        active = ROOT / 'config/includes.chroot'
        legacy = ROOT / 'config/profiles/legacy-calamares'
        self.assertFalse((active / 'etc/calamares').exists())
        self.assertFalse((active / 'usr/bin/calamares-install-debian').exists())
        self.assertFalse((active / 'etc/skel/Desktop/Install MI Linux.desktop').exists())
        self.assertTrue((legacy / 'includes.chroot/etc/calamares/settings.conf').is_file())
        self.assertTrue((legacy / 'includes.chroot/etc/skel/Desktop/Install MI Linux.desktop').is_file())
        self.assertIn('calamares-settings-debian', (legacy / 'package-lists/legacy-installer.list.chroot').read_text())
        self.inputs.load_policy(ROOT)

    def test_scope_migration_changes_only_exact_factory_policy(self):
        import importlib.machinery
        import importlib.util
        loader = importlib.machinery.SourceFileLoader('scope_expiry', str(ROOT / 'packages/mi-linux-default-settings/defaults/sbin/mi-linux-scope-snapshot-expiry'))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        assert spec is not None
        scope = importlib.util.module_from_spec(spec); loader.exec_module(scope)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); path = root / 'etc/apt/apt.conf.d/99mi-linux-snapshot-policy'; path.parent.mkdir(parents=True)
            path.write_bytes(scope.LEGACY)
            self.assertTrue(scope.migrate(root))
            self.assertEqual(path.read_bytes(), scope.REPLACEMENT)
            custom = scope.LEGACY + b'// Administrator override; preserve\n'
            path.write_bytes(custom)
            self.assertFalse(scope.migrate(root))
            self.assertEqual(path.read_bytes(), custom)

    def test_generator_reconciles_only_reviewed_snapshots(self):
        with tempfile.TemporaryDirectory() as td:
            apt = Path(td); (apt / 'sources.list.d').mkdir()
            source = apt / 'sources.list'
            source.write_text('deb https://deb.debian.org/debian forky main\n')
            with self.assertRaises(ValueError):
                self.inputs.reconcile(apt, self.inputs.load_policy(ROOT))
            self.assertIn('deb.debian.org', source.read_text())

    def test_actual_upstream_generator_initial_and_binary_with_installed_policy(self):
        generator = Path('/usr/share/live/build/functions/sourcelist.sh')
        if not generator.is_file():
            self.skipTest('Native live-build generator is unavailable')
        policy = self.inputs.load_policy(ROOT)
        mirror, security = self.inputs.mirrors(policy)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); apt = root / 'chroot/etc/apt'; (apt / 'sources.list.d').mkdir(parents=True)
            env = dict(os.environ, LIVE_BUILD=str(ROOT / 'config/live-build'), LB_MODE='debian', LB_DERIVATIVE='false', LB_SECURITY='true', LB_UPDATES='true',
                       LB_PROPOSED_UPDATES='false', LB_BACKPORTS='false', LB_APT_SOURCE_ARCHIVES='false',
                       LB_PARENT_ARCHIVE_AREAS='main contrib non-free non-free-firmware')
            for phase in ('CHROOT', 'BINARY'):
                for prefix in ('LB_PARENT_', 'LB_'):
                    env[prefix + 'MIRROR_' + phase] = mirror
                    env[prefix + 'MIRROR_' + phase + '_SECURITY'] = security
                    env[prefix + 'DISTRIBUTION_' + phase] = 'forky'
            for phase in ('chroot', 'binary'):
                subprocess.run(['sh', '-c', f'. "{ROOT}/config/live-build/scripts/build.sh"; Create_apt_sources_list {phase} binary'], cwd=root, env=env, check=True, timeout=10)
                if phase == 'chroot':
                    self.assertIn('[check-valid-until=no signed-by=/usr/share/keyrings/debian-archive-keyring.gpg]', (apt / 'sources.list').read_text())
                    (apt / 'sources.list').rename(apt / 'sources.list.d/zz-sources.list')
                    shutil.copyfile(ROOT / 'config/includes.chroot/etc/apt/sources.list.d/debian.sources', apt / 'sources.list.d/debian.sources')
                else:
                    self.assertFalse((apt / 'sources.list').exists())
                    self.assertFalse((apt / 'sources.list.d/zz-sources.list').exists())
                    self.assertTrue((apt / 'sources.list.d/debian.sources').is_file())


class SecurityScannerTests(unittest.TestCase):
    def setUp(self):
        self.scanner = load('security_scanner', '../config/includes.chroot/usr/lib/mi-linux/security_scan.py')
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'home/user/Downloads').mkdir(parents=True)

    def test_detection_only_drops_privilege_and_retains_alert_status(self):
        calls = []
        def runner(cmd, **kwargs):
            calls.append((cmd, kwargs)); kwargs['stdout'].write(b'fixture: infection alert\n')
            return subprocess.CompletedProcess(cmd, 1)
        with mock.patch.object(self.scanner.pwd, 'getpwnam', return_value=mock.Mock(pw_uid=1234, pw_gid=1234)):
            code, log = self.scanner.scan('quick', self.root, runner=runner, owner=os.getuid())
        self.assertEqual(code, 1)
        cmd, kwargs = calls[0]
        self.assertEqual(kwargs['user'], 1234)
        self.assertEqual(kwargs['extra_groups'], [])
        self.assertIn('--follow-file-symlinks=0', cmd)
        self.assertFalse(any('--move' in arg or '--remove' in arg for arg in cmd))
        self.assertEqual(log.parent.stat().st_mode & 0o777, 0o700)
        self.assertEqual(log.stat().st_mode & 0o777, 0o600)
        self.assertIn('infection alert', log.read_text())
        self.assertFalse((self.root / 'var/quarantine').exists())

    def test_symlinked_log_parent_is_rejected_without_touching_target(self):
        (self.root / 'var').mkdir(); external = self.root / 'external'; external.mkdir()
        (self.root / 'var/log').symlink_to(external, target_is_directory=True)
        with self.assertRaises((OSError, ValueError)):
            self.scanner.scan('quick', self.root, owner=os.getuid())
        self.assertEqual(list(external.iterdir()), [])

    def test_world_writable_log_directory_is_not_repaired_or_used(self):
        logs = self.root / 'var/log/mi-linux-security'; logs.mkdir(parents=True); logs.chmod(0o777)
        with self.assertRaises(ValueError):
            self.scanner.scan('quick', self.root, owner=os.getuid())
        self.assertEqual(logs.stat().st_mode & 0o777, 0o777)
        self.assertEqual(list(logs.iterdir()), [])

    def test_rootkit_command_error_is_not_swallowed(self):
        def runner(cmd, **kwargs):
            kwargs['stdout'].write(b'fixture checker failure\n')
            return subprocess.CompletedProcess(cmd, 2)
        status, log = self.scanner.scan('rootkit', self.root, runner=runner, owner=os.getuid())
        self.assertEqual(status, 2)
        self.assertIn('checker failure', log.read_text())


if __name__ == '__main__':
    unittest.main()