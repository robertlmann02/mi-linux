"""Application regressions. Synthetic children only; never apt, sudo or live GI."""
import ast
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


runtime = load('application_runtime_test', 'src/mi-linux-update-manager/mi_app_runtime.py')
core = load('application_core_test', 'src/mi-desktop-settings/mi_settings_core.py')


def app_methods(relative, name, namespace=None):
    """Exercise actual methods without importing GTK or creating a desktop."""
    path = ROOT / relative
    tree = ast.parse(path.read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)
    cls.bases = []
    globals_ = {'subprocess': subprocess, 'shutil': runtime.shutil, 're': __import__('re'),
                'shlex': __import__('shlex'), 'CommandTask': runtime.CommandTask,
                'APP_PACKAGES': runtime.APP_PACKAGES, 'APT_UPDATE': runtime.APT_UPDATE,
                'APT_LIST': runtime.APT_LIST, 'GLib': Mock()}
    globals_.update(namespace or {})
    exec(compile(ast.Module(body=[cls], type_ignores=[]), str(path), 'exec'), globals_)
    return globals_[name], globals_


UPDATER, UP_GLOBALS = app_methods('src/mi-linux-update-manager/mi-linux-update-manager.py', 'UpdateManager')
WELCOME, WELCOME_GLOBALS = app_methods('src/mi-linux-welcome/mi-linux-welcome.py', 'Welcome')


class RuntimeSafetyTests(unittest.TestCase):
    def test_catalog_rejects_options_and_shell_payload(self):
        for label in ('--allow-unauthenticated', 'Git; touch sentinel', '$(id)', 'unknown'):
            with self.assertRaises(ValueError):
                runtime.install_plan(label)

    def test_every_catalog_install_is_fixed_no_removal(self):
        for label, packages in runtime.APP_PACKAGES.items():
            plan = runtime.install_plan(label)
            self.assertEqual(plan[0], runtime.APT_UPDATE)
            self.assertEqual(plan[1][-len(packages):], list(packages))
            self.assertIn('--no-remove', plan[1])
            self.assertEqual(plan[1][0], '/usr/bin/apt-get')
            self.assertTrue(all(not p.startswith('-') for p in packages))

    def test_refresh_rejects_partial_success(self):
        self.assertIn('APT::Update::Error-Mode=any', runtime.APT_UPDATE)

    def test_no_active_package_service_is_stopped(self):
        source = (ROOT / 'src/mi-linux-update-manager/mi-linux-update-manager.py').read_text()
        self.assertNotIn('systemctl stop', source)
        self.assertNotIn('killall', source)
        self.assertNotIn('pkill', source)

    def test_low_disk_space_blocks_all_commands(self):
        task = runtime.CommandTask([runtime.APT_UPDATE], needs_root=True)
        with patch.object(runtime.shutil, 'disk_usage', return_value=Mock(free=1)), patch.object(task, 'run_one') as run:
            task.run()
        run.assert_not_called()
        self.assertEqual(task.rc, 1)
        self.assertIn('free space', task.output)

    def test_disk_probe_failure_is_explicit(self):
        task = runtime.CommandTask([runtime.APT_UPDATE], needs_root=True)
        with patch.object(runtime.shutil, 'disk_usage', side_effect=OSError('fixture disk failure')), patch.object(task, 'run_one') as run:
            task.run()
        run.assert_not_called()
        self.assertIn('fixture disk failure', task.output)
        self.assertTrue(task.done)

    def test_failed_refresh_never_starts_install(self):
        task = runtime.CommandTask(runtime.install_plan('Git'), needs_root=True)
        with patch.object(runtime, 'disk_preflight'), patch.object(runtime, 'privilege_prefix', return_value=['fixed-auth']), patch.object(task, 'run_one', return_value=100) as run:
            task.run()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(task.rc, 100)
        self.assertTrue(task.done)

    def test_authentication_failure_never_starts_second_command(self):
        task = runtime.CommandTask(runtime.install_plan('Git'), needs_root=True)
        with patch.object(runtime, 'disk_preflight'), patch.object(runtime, 'privilege_prefix', return_value=['fixed-auth']), patch.object(task, 'run_one', return_value=126) as run:
            task.run()
        self.assertEqual(run.call_count, 1)
        self.assertEqual(task.rc, 126)

    def test_spawn_failure_releases_job(self):
        task = runtime.CommandTask([['/nonexistent-mi-fixture-executable']])
        task.run()
        self.assertTrue(task.done)
        self.assertNotEqual(task.rc, 0)
        self.assertIn('Could not complete', task.output)

    def test_output_is_bounded_without_newlines_and_final_bytes_drained(self):
        task = runtime.CommandTask([[sys.executable, '-c',
            "import os; os.write(1, b'x' * 400000); os.write(1, b'FINAL')"]])
        task.run()
        self.assertEqual(task.rc, 0)
        self.assertLessEqual(len(task.output), runtime.OUTPUT_LIMIT)
        self.assertTrue(task.truncated)
        self.assertTrue(task.output.endswith('FINAL'))

    def test_closed_stdout_child_still_times_out_instead_of_waiting_forever(self):
        task = runtime.CommandTask([[sys.executable, '-c',
            'import os,time; os.close(1); os.close(2); time.sleep(2)']], readonly_timeout=0.05)
        task.run()
        self.assertEqual(task.rc, 124)
        self.assertIn('timed out', task.output)

    def test_non_utf8_child_does_not_crash(self):
        task = runtime.CommandTask([[sys.executable, '-c', "import os; os.write(1, b'\\xff')"]])
        task.run()
        self.assertEqual(task.rc, 0)
        self.assertIn('\ufffd', task.output)

    def test_read_only_timeout_is_explicit(self):
        task = runtime.CommandTask([['fixture']])
        proc = Mock()
        proc.stdout.fileno.return_value = 1
        proc.__enter__ = Mock(return_value=proc)
        proc.__exit__ = Mock(return_value=False)
        selector = Mock()
        selector.__enter__ = Mock(return_value=selector)
        selector.__exit__ = Mock(return_value=False)
        with patch.object(runtime.subprocess, 'Popen', return_value=proc), patch.object(runtime.os, 'set_blocking'), patch.object(runtime.selectors, 'DefaultSelector', return_value=selector), patch.object(runtime.time, 'monotonic', side_effect=[0, 46]):
            self.assertEqual(task.run_one(['fixture']), 124)
        proc.kill.assert_called_once()
        self.assertIn('timed out', task.output)

    def test_privileged_task_never_uses_readonly_kill_timeout(self):
        task = runtime.CommandTask([['fixture']], needs_root=True)
        proc = Mock()
        proc.stdout.fileno.return_value = 1
        proc.poll.return_value = 0
        proc.wait.return_value = 0
        proc.__enter__ = Mock(return_value=proc)
        proc.__exit__ = Mock(return_value=False)
        selector = Mock()
        selector.__enter__ = Mock(return_value=selector)
        selector.__exit__ = Mock(return_value=False)
        with patch.object(runtime.subprocess, 'Popen', return_value=proc), patch.object(runtime.os, 'set_blocking'), patch.object(runtime.os, 'read', return_value=b''), patch.object(runtime.selectors, 'DefaultSelector', return_value=selector), patch.object(runtime.time, 'monotonic', side_effect=[0, 999999]):
            self.assertEqual(task.run_one(['fixture']), 0)
        proc.kill.assert_not_called()
        self.assertEqual(proc.__enter__.call_count, 1)

    def test_privilege_environment_drops_loader_and_apt_injection(self):
        with patch.dict(os.environ, {'PATH': '/untrusted', 'LD_PRELOAD': '/untrusted/inject.so',
                                    'APT_CONFIG': '/untrusted/apt.conf', 'PYTHONPATH': '/untrusted',
                                    'DBUS_SESSION_BUS_ADDRESS': 'unix:path=neutral-test-bus'}):
            env = runtime.command_environment()
        self.assertEqual(env['PATH'], runtime.SAFE_PATH)
        self.assertEqual(env['DBUS_SESSION_BUS_ADDRESS'], 'unix:path=neutral-test-bus')
        for key in ('LD_PRELOAD', 'APT_CONFIG', 'PYTHONPATH'):
            self.assertNotIn(key, env)

    def test_privilege_commands_use_absolute_paths_and_empty_environment(self):
        with patch.object(runtime.os, 'geteuid', return_value=1000), patch.object(runtime.os.path, 'isfile', return_value=True), patch.object(runtime.subprocess, 'run', return_value=Mock(returncode=0)) as run:
            prefix = runtime.privilege_prefix()
        self.assertEqual(run.call_args.args[0], ['/usr/bin/sudo', '-n', '/usr/bin/true'])
        self.assertEqual(prefix[:4], ['/usr/bin/sudo', '-n', '/usr/bin/env', '-i'])

    def test_auth_tool_missing_is_not_success(self):
        with patch.object(runtime.os, 'geteuid', return_value=1000), patch.object(runtime.os.path, 'isfile', return_value=False):
            with self.assertRaisesRegex(RuntimeError, 'unavailable'):
                runtime.privilege_prefix()


class UpdateFeedbackTests(unittest.TestCase):
    def result(self, label, rc, output):
        return UPDATER.friendly_result(Mock(current_label=label), rc, output)

    def test_initial_cache_not_claimed_current(self):
        self.assertIn('cached', self.result('Initial status', 0, 'Listing...'))
        self.assertNotIn('up to date', self.result('Initial status', 0, 'Listing...'))

    def test_unavailable_snapshot_clears_previous_success_status(self):
        receiver = Mock()
        with patch.dict(UP_GLOBALS, {'have': lambda _: False}):
            UPDATER.create_snapshot(receiver)
        receiver.status.set_text.assert_called_once()
        self.assertIn('No snapshot was created', receiver.status.set_text.call_args.args[0])
        receiver.run_cmd.assert_not_called()

    def test_cached_available_updates_are_explicitly_cached(self):
        self.assertIn('Cached', self.result('Initial status', 0, 'package [upgradable from: 1]'))

    def test_failed_check_not_claimed_success(self):
        self.assertIn('did not finish', self.result('Check for Updates', 100, 'network failed'))

    def test_lock_message_preserves_active_operation(self):
        result = self.result('Install Available Updates', 100, 'Could not get lock')
        self.assertIn('Wait for it to finish', result)
        self.assertIn('Do not stop', result)

    def test_nonzero_held_back_count_not_all_success(self):
        self.assertIn('held back', self.result('Install Available Updates', 0,
            '2 upgraded, 0 newly installed, 0 to remove and 3 not upgraded.'))

    def test_zero_not_upgraded_not_misclassified_as_held_back(self):
        result = self.result('Install Available Updates', 0,
            '0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.')
        self.assertNotIn('held back', result)

    def test_cancelled_authentication(self):
        self.assertIn('cancelled', self.result('Install Available Updates', 126, ''))

    def test_snapshot_does_not_promise_recoverability(self):
        self.assertIn('Verify', self.result('Create Timeshift Snapshot', 0, 'created'))

    def test_close_during_task_is_blocked(self):
        receiver = Mock(proc=object())
        self.assertTrue(UPDATER.on_close_request(receiver))
        receiver.status.set_text.assert_called_once()

    def test_close_when_idle_is_allowed(self):
        self.assertFalse(UPDATER.on_close_request(Mock(proc=None)))

    def test_spawn_failure_restores_controls(self):
        receiver = Mock(proc=None)
        with patch.dict(UP_GLOBALS, {'CommandTask': Mock(side_effect=OSError('fixture launch'))}):
            UPDATER.run_cmd(receiver, 'Check for Updates', [runtime.APT_LIST])
        self.assertIsNone(receiver.proc)
        receiver.set_busy.assert_called_with(False)

    def test_completed_poll_releases_controls(self):
        receiver = Mock()
        receiver.proc.snapshot.return_value = ('done', False, True, 0)
        receiver.friendly_result.return_value = 'Task complete'
        self.assertFalse(UPDATER.on_poll(receiver))
        self.assertIsNone(receiver.proc)
        receiver.set_busy.assert_called_once_with(False)
        receiver.status.set_text.assert_called_once_with('Task complete')

    def test_truncated_completion_does_not_claim_all_updates_installed(self):
        receiver = Mock()
        receiver.proc.snapshot.return_value = ('tail', True, True, 0)
        receiver.friendly_result.return_value = 'Updates were installed successfully.'
        UPDATER.on_poll(receiver)
        self.assertIn('earlier output was omitted', receiver.status.set_text.call_args.args[0])

    def test_running_poll_keeps_controls_busy(self):
        receiver = Mock()
        task = receiver.proc
        task.snapshot.return_value = ('working', False, False, None)
        self.assertTrue(UPDATER.on_poll(receiver))
        self.assertIs(receiver.proc, task)
        receiver.set_busy.assert_not_called()

    def test_install_preserves_dependency_additions_without_removals(self):
        receiver = Mock()
        UPDATER.install_updates(receiver)
        command = receiver.run_cmd.call_args.args[1]
        upgrade = __import__('shlex').split(command.split('&&')[1])
        self.assertIn('--with-new-pkgs', upgrade)
        self.assertIn('--no-remove', upgrade)
        self.assertEqual(upgrade[-1], 'upgrade')


class WelcomeSafetyTests(unittest.TestCase):
    def test_invalid_package_selection_never_launches(self):
        receiver = Mock()
        with patch.object(subprocess, 'Popen') as spawn:
            WELCOME.install_apt(receiver, 'Git', ['git; touch sentinel'])
        spawn.assert_not_called()
        self.assertIn('unsupported', receiver.set_status.call_args.args[0])

    def test_catalog_install_launch_is_shell_free_and_not_reported_installed(self):
        receiver = Mock()
        with patch.object(subprocess, 'Popen') as spawn:
            WELCOME.install_apt(receiver, 'Git', ['git'])
        self.assertEqual(spawn.call_args.args[0], ['/usr/bin/mi-linux-update-manager', '--install-app', 'Git'])
        self.assertNotIn('shell', spawn.call_args.kwargs)
        self.assertIn('launch requested', receiver.set_status.call_args.args[0])

    def test_installer_launch_error_is_displayed(self):
        receiver = Mock()
        with patch.object(subprocess, 'Popen', side_effect=FileNotFoundError('fixture unavailable')):
            WELCOME.install_apt(receiver, 'Git', ['git'])
        self.assertIn('Could not open', receiver.set_status.call_args.args[0])

    def test_startup_write_error_is_displayed_and_reverts_control(self):
        receiver = Mock(_saving_startup=False)
        button = Mock()
        button.get_active.return_value = False
        with patch.dict(WELCOME_GLOBALS, {'set_welcome_autostart': Mock(side_effect=OSError('fixture readonly')), 'welcome_autostart_enabled': lambda: True}):
            WELCOME.on_startup_toggled(receiver, button)
        button.set_active.assert_called_once_with(True)
        self.assertIn('Could not save', receiver.set_status.call_args.args[0])

    def test_atomic_startup_write_failure_preserves_existing_preference(self):
        tree = ast.parse((ROOT / 'src/mi-linux-welcome/mi-linux-welcome.py').read_text())
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in
                     ('autostart_override_path', 'set_welcome_autostart')]
        namespace = {'os': os, 'Path': Path}
        exec(compile(ast.Module(body=functions, type_ignores=[]), '<welcome-functions>', 'exec'), namespace)
        with tempfile.TemporaryDirectory(prefix='mi-welcome-neutral-') as home, patch.dict(os.environ, {'HOME': home, 'XDG_CONFIG_HOME': home + '/config'}):
            override = namespace['autostart_override_path']()
            override.parent.mkdir(parents=True)
            override.write_text('existing preference')
            with patch.object(os, 'replace', side_effect=OSError('fixture failed replace')):
                with self.assertRaises(OSError):
                    namespace['set_welcome_autostart'](False)
            self.assertEqual(override.read_text(), 'existing preference')
            self.assertEqual(list(override.parent.iterdir()), [override])

    def test_autostart_roundtrip_uses_only_isolated_home(self):
        tree = ast.parse((ROOT / 'src/mi-linux-welcome/mi-linux-welcome.py').read_text())
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in
                     ('autostart_override_path', 'welcome_autostart_enabled', 'set_welcome_autostart')]
        namespace = {'os': os, 'Path': Path}
        exec(compile(ast.Module(body=functions, type_ignores=[]), '<welcome-functions>', 'exec'), namespace)
        with tempfile.TemporaryDirectory(prefix='mi-welcome-neutral-') as home, patch.dict(os.environ, {'HOME': home, 'XDG_CONFIG_HOME': home + '/config'}):
            namespace['set_welcome_autostart'](False)
            self.assertFalse(namespace['welcome_autostart_enabled']())
            namespace['set_welcome_autostart'](True)
            self.assertTrue(namespace['welcome_autostart_enabled']())
            self.assertFalse(namespace['autostart_override_path']().exists())


class SettingsHardeningTests(unittest.TestCase):
    def test_settings_commands_resolve_from_trusted_path(self):
        completed = subprocess.CompletedProcess(['/usr/bin/tool'], 0, 'fixture', '')
        with patch.dict(os.environ, {'PATH': '/untrusted'}), patch.object(core.shutil, 'which', return_value='/usr/bin/tool') as which, patch.object(core, '_run_bounded', return_value=(completed, False)) as run:
            result = core.command(['tool', 'fixed-argument'])
        which.assert_called_once_with('tool', path=core.SAFE_PATH)
        run.assert_called_once_with(['/usr/bin/tool', 'fixed-argument'], 4)
        self.assertEqual(result['command'], ['tool', 'fixed-argument'])

    def test_settings_child_environment_drops_custom_apt_config(self):
        real_spawn = subprocess.Popen
        captured = []
        def spawn(*args, **kwargs):
            captured.append(kwargs['env'])
            return real_spawn(*args, **kwargs)
        with patch.dict(os.environ, {'APT_CONFIG': '/untrusted/apt.conf', 'PATH': '/untrusted'}), patch.object(core.subprocess, 'Popen', side_effect=spawn):
            result = core.command([sys.executable, '-c', "print('neutral observation')"])
        self.assertTrue(result['ok'])
        self.assertEqual(captured[0]['PATH'], core.SAFE_PATH)
        self.assertNotIn('APT_CONFIG', captured[0])

    def test_actual_synthetic_output_memory_is_bounded(self):
        result = core.command([sys.executable, '-c', "import os; os.write(1, b'x'*300000); os.write(2,b'y'*100000)"])
        self.assertTrue(result['ok'])
        self.assertTrue(result['truncated'])
        self.assertLessEqual(len(result['stdout']), 24000)
        self.assertLessEqual(len(result['stderr']), 4000)

    def test_actual_synthetic_timeout_is_explicit(self):
        result = core.command([sys.executable, '-c', 'import time; time.sleep(2)'], timeout=0.05)
        self.assertFalse(result['ok'])
        self.assertIn('timed out', result['error'])

    def test_actual_synthetic_nonzero_preserves_stderr(self):
        result = core.command([sys.executable, '-c', "import sys; sys.stderr.write('fixture error'); sys.exit(3)"])
        self.assertFalse(result['ok'])
        self.assertEqual(result['returncode'], 3)
        self.assertEqual(result['stderr'], 'fixture error')

    def test_malformed_volume_is_unavailable_not_crash(self):
        for text in ('Volume: .', 'Volume: 1.2.3', 'Volume: NaN', 'Volume: inf'):
            self.assertIsNone(core.volume_percent({'ok': True, 'command': ['wpctl'], 'stdout': text}))

    def test_volume_readback_failure_not_success(self):
        with patch.object(core, 'volume_observation', side_effect=[{'ok': True, 'command': ['wpctl']}, {'ok': False, 'command': ['wpctl'], 'error': 'fixture lost server'}]), patch.object(core, 'command', return_value={'ok': True}):
            with self.assertRaisesRegex(RuntimeError, 'could not be verified'):
                core.set_volume(40)

    def test_large_text_file_read_is_bounded_and_marked(self):
        with tempfile.TemporaryDirectory(prefix='mi-settings-neutral-') as home:
            path = Path(home) / 'fixture.txt'
            path.write_text('z' * 50000)
            result = core.read_text(path)
        self.assertEqual(len(result['text']), 24000)
        self.assertTrue(result['truncated'])

    def test_diagnostic_failure_returns_nonzero_without_traceback(self):
        with patch.dict(sys.modules, {'mi_settings_core': core}):
            cli = load('settings_cli_hardening_test', 'src/mi-desktop-settings/mi-desktop-settings.py')
        with patch.object(cli, 'diagnose', side_effect=OSError('fixture failure')), patch('builtins.print') as output:
            self.assertEqual(cli.main(['--diagnose']), 1)
        self.assertIn('Could not collect', output.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
