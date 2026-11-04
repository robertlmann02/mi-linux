"""GI-free unit tests for MI Settings safety gates and actual CLI entry point."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'src/mi-desktop-settings'
sys.path.insert(0, str(SOURCE))
import mi_settings_core as core


class SettingsGateTests(unittest.TestCase):
    def settings(self):
        fake = Mock()
        fake.is_writable.return_value = True
        fake.range_check.return_value = True
        fake.set_value.return_value = True
        fake.get_value.return_value = 'read-back'
        return fake

    def test_locked_never_sets(self):
        settings = self.settings()
        settings.is_writable.return_value = False
        with self.assertRaises(PermissionError):
            core.guarded_write(settings, 'key', 'value')
        settings.set_value.assert_not_called()

    def test_smoke_never_even_checks_backend(self):
        settings = self.settings()
        with self.assertRaises(PermissionError):
            core.guarded_write(settings, 'key', 'value', smoke=True)
        self.assertEqual(settings.mock_calls, [])

    def test_rechecks_writability_on_every_write(self):
        settings = self.settings()
        self.assertEqual(core.guarded_write(settings, 'key', 'value'), 'read-back')
        settings.is_writable.return_value = False
        with self.assertRaises(PermissionError):
            core.guarded_write(settings, 'key', 'value')
        self.assertEqual(settings.set_value.call_count, 1)

    def test_policy_change_between_validation_and_write(self):
        settings = self.settings()
        settings.is_writable.side_effect = [True, False]
        with self.assertRaises(PermissionError):
            core.guarded_write(settings, 'key', 'value')
        settings.set_value.assert_not_called()

    def test_invalid_range_never_sets(self):
        settings = self.settings()
        settings.range_check.return_value = False
        with self.assertRaises(ValueError):
            core.guarded_write(settings, 'key', 'value')
        settings.set_value.assert_not_called()

    def test_backend_rejection_not_reported_as_success(self):
        settings = self.settings()
        settings.set_value.return_value = False
        with self.assertRaises(PermissionError):
            core.guarded_write(settings, 'key', 'value')
        settings.get_value.assert_not_called()


class ObservationTests(unittest.TestCase):
    def test_missing_command_is_explicit(self):
        with patch.object(core.shutil, 'which', return_value=None):
            result = core.command(['missing'])
        self.assertFalse(result['ok'])
        self.assertFalse(result['available'])

    def test_timeout_is_explicit(self):
        with patch.object(core.shutil, 'which', return_value='/bin/tool'), patch.object(core.subprocess, 'run', side_effect=subprocess.TimeoutExpired('tool', 4)):
            result = core.command(['tool'])
        self.assertFalse(result['ok'])
        self.assertIn('timed out', result['error'])

    def test_nonzero_preserves_stderr(self):
        completed = subprocess.CompletedProcess(['tool'], 1, '', 'failure')
        with patch.object(core.shutil, 'which', return_value='/bin/tool'), patch.object(core.subprocess, 'run', return_value=completed) as run:
            result = core.command(['tool'])
        self.assertFalse(result['ok'])
        self.assertEqual(result['stderr'], 'failure')
        self.assertNotIn('shell', run.call_args.kwargs)
        self.assertEqual(run.call_args.kwargs['timeout'], 4)

    def test_missing_file_is_not_invented(self):
        result = core.read_text('/nonexistent-mi-settings-test-path')
        self.assertFalse(result['ok'])
        self.assertNotIn('text', result)

    def test_read_only_command_allowlist(self):
        calls = []
        def observe(argv, **_):
            calls.append(argv)
            return {'ok': False, 'available': False, 'command': argv, 'error': 'test unavailable'}
        with patch.object(core, 'command', side_effect=observe):
            data = core.diagnose()
        self.assertEqual(data['accounts']['uid'], os.getuid())
        self.assertEqual(data['format_version'], 1)
        allowed = {'gsettings': {'get', 'writable'}, 'nmcli': {'-t'}, 'rfkill': {'--json'},
                   'gdbus': {'call'}, 'wpctl': {'get-volume'}, 'pactl': {'get-sink-volume'},
                   'apt': {'list'}, 'systemctl': {'is-enabled'}, 'apt-config': {'shell'},
                   'lspci': {'-nnk'}, 'lsblk': {'--json'}}
        for argv in calls:
            self.assertIn(argv[0], allowed)
            self.assertIn(argv[1], allowed[argv[0]])
        json.dumps(data)

    def test_render_failed_command_never_reports_good_status(self):
        self.assertEqual(core.render({'command': ['missing'], 'ok': False, 'error': 'not found'}), 'Unavailable: not found')

    def test_categories_cover_full_initial_scope(self):
        self.assertEqual(len(core.CATEGORIES), 12)
        self.assertEqual(len(set(core.CATEGORIES)), 12)
        self.assertTrue({'Updates', 'Drivers', 'Recovery', 'Bluetooth'} <= set(core.CATEGORIES))

    def test_diagnose_entry_point_without_gi_or_display(self):
        spec = importlib.util.spec_from_file_location('mi_settings_cli', SOURCE / 'mi-desktop-settings.py')
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'gi': None}):
            spec.loader.exec_module(module)
            with patch.object(module, 'diagnose', return_value={'real_observation_test_double': True}), patch('builtins.print') as output:
                self.assertEqual(module.main(['--diagnose']), 0)
        self.assertEqual(json.loads(output.call_args.args[0]), {'real_observation_test_double': True})


class VolumeTests(unittest.TestCase):
    def test_smoke_volume_never_calls_command(self):
        with patch.object(core, 'command') as command:
            with self.assertRaises(PermissionError):
                core.set_volume(50, smoke=True)
        command.assert_not_called()

    def test_invalid_volume_never_calls_command(self):
        with patch.object(core, 'command') as command:
            for value in (-1, 101, float('nan'), float('inf'), '50', True):
                with self.assertRaises(ValueError):
                    core.set_volume(value)
        command.assert_not_called()

    def test_volume_server_rechecked_before_write(self):
        unavailable = {'command': ['wpctl'], 'ok': False, 'error': 'no server'}
        with patch.object(core, 'volume_observation', return_value=unavailable), patch.object(core, 'command') as command:
            with self.assertRaises(RuntimeError):
                core.set_volume(40)
        command.assert_not_called()

    def test_wpctl_write_then_readback(self):
        observation = {'command': ['wpctl'], 'ok': True, 'stdout': 'Volume: 0.40'}
        with patch.object(core, 'volume_observation', return_value=observation) as observe, patch.object(core, 'command', return_value={'ok': True}) as command:
            self.assertEqual(core.set_volume(40), observation)
        self.assertEqual(observe.call_count, 2)
        command.assert_called_once_with(['wpctl', 'set-volume', '@DEFAULT_AUDIO_SINK@', '0.40'])

    def test_parse_output(self):
        self.assertEqual(core.volume_percent({'ok': True, 'command': ['wpctl'], 'stdout': 'Volume: 0.54 [MUTED]'}), 54)
        self.assertEqual(core.volume_percent({'ok': True, 'command': ['pactl'], 'stdout': 'Volume: front-left: 32768 / 50% / -18.06 dB'}), 50)
        self.assertIsNone(core.volume_percent({'ok': False}))
        self.assertIsNone(core.volume_percent({'ok': True, 'command': ['wpctl'], 'stdout': 'invalid'}))


if __name__ == '__main__':
    unittest.main()
