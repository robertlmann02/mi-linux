"""Read-only presentation tests; no GTK session or host mutations required."""
import ast
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('settings_presentation_core', ROOT / 'src/mi-desktop-settings/mi_settings_core.py')
core = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(core)


def command(stdout='', *, ok=True, **extra):
    return {'command': ['fixture'], 'available': True, 'ok': ok,
            'returncode': 0 if ok else 1, 'stdout': stdout, 'stderr': '', **extra}


class SummaryTests(unittest.TestCase):
    def summary(self, key, value):
        return core.observation_summary(key, value)

    def test_recovery_tool_presence_does_not_establish_recovery_point(self):
        value = {'tools': {'timeshift': True, 'snapper': False, 'btrfs': True},
                 'filesystems': command('{"blockdevices": []}')}
        text = self.summary('recovery', value)
        self.assertIn('Timeshift: found', text)
        self.assertIn('Snapper: not found', text)
        self.assertIn('Recovery points: not verified', text)
        self.assertNotIn('"blockdevices"', text)
        self.assertNotIn('safe', text.lower())
        self.assertNotIn('configured', text.lower())

    def test_recovery_storage_error_is_visible(self):
        value = {'tools': {}, 'filesystems': command(ok=False, stderr='Permission denied')}
        text = self.summary('recovery', value)
        self.assertIn('Permission denied', text)
        self.assertIn('Timeshift: not observed', text)

    def test_missing_command_is_unavailable_not_empty_success(self):
        text = self.summary('network', {'available': False, 'ok': False,
                                       'command': ['fixture'], 'error': 'Command not installed'})
        self.assertIn('Unavailable', text)
        self.assertIn('Command not installed', text)

    def test_command_error_preserves_actual_error_and_exit_status(self):
        text = self.summary('displays', command(ok=False, stderr='No desktop session', returncode=3))
        self.assertIn('No desktop session', text)
        self.assertIn('3', text)

    def test_success_without_output_is_explicit(self):
        self.assertIn('no output', self.summary('drivers', command()).lower())

    def test_nested_unknown_data_is_not_expanded(self):
        value = {}
        value['nested'] = value
        text = self.summary('unknown', value)
        self.assertIn('Technical details', text)
        self.assertLessEqual(len(text), 1200)

    def test_nested_tools_are_unknown_not_truthy_presence(self):
        value = {'tools': {'timeshift': {'huge': ['nested'] * 10000}, 'snapper': 'false'},
                 'filesystems': command('observed text')}
        text = self.summary('recovery', value)
        self.assertIn('Timeshift: not observed', text)
        self.assertIn('Snapper: not observed', text)
        self.assertNotIn('huge', text)

    def test_long_error_and_newlines_are_bounded(self):
        text = self.summary('bluetooth', command(ok=False, stderr=('problem\n' * 100000)))
        self.assertLessEqual(len(text), 1200)
        self.assertIn('problem', text)
        self.assertLessEqual(text.count('\n'), 5)

    def test_updates_describe_cache_and_actual_disabled_service(self):
        value = {'cached_upgrades': command('Listing...'), 'reboot_required': False,
                 'automatic_security_service': command('disabled', ok=False),
                 'automatic_updates_config': command('')}
        text = self.summary('updates', value)
        self.assertIn('cached', text.lower())
        self.assertIn('disabled', text)
        self.assertIn('not present', text)
        self.assertIn('does not prove', text)

    def test_account_uses_actual_observed_identity(self):
        text = self.summary('accounts', {'username': 'neutral', 'display_name': 'Neutral Account', 'uid': 1234})
        self.assertIn('neutral', text)
        self.assertIn('Neutral Account', text)
        self.assertIn('1234', text)

    def test_sound_normal_volume_and_mute(self):
        text = self.summary('sound', command('Volume: 0.42 [MUTED]', command=['wpctl']))
        self.assertIn('42%', text)
        self.assertIn('muted', text.lower())

    def test_sound_above_limit_not_falsely_reported_as_exact_100_percent(self):
        text = self.summary('sound', command('Volume: 1.50', command=['wpctl']))
        self.assertIn('above 100%', text)
        self.assertNotIn('volume: 100%', text.lower())

    def test_system_has_actual_os_kernel_and_architecture(self):
        value = {'kernel': 'fixture-kernel', 'architecture': 'fixture-arch',
                 'os_release': {'ok': True, 'text': 'PRETTY_NAME="Neutral OS"\n'}}
        text = self.summary('system', value)
        self.assertIn('Neutral OS', text)
        self.assertIn('fixture-kernel', text)
        self.assertIn('fixture-arch', text)

    def test_truncated_report_is_not_presented_as_complete(self):
        self.assertIn('truncated', self.summary('network', command('eth0:ethernet:connected', truncated=True)))

    def test_render_observation_api_remains_unchanged(self):
        value = {'nested': {'tools': [True, False]}}
        self.assertEqual(core.render(value), json.dumps(value, indent=2, ensure_ascii=False))
        self.assertEqual(core.render(command('actual text')), 'actual text')


class WidgetWiringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = ROOT / 'src/mi-desktop-settings/mi-desktop-settings.py'
        tree = ast.parse(source.read_text())
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
        app = next(n for n in main.body if isinstance(n, ast.ClassDef) and n.name == 'SettingsApp')
        methods = [n for n in app.body if isinstance(n, ast.FunctionDef) and n.name in ('observation', 'update_observation')]
        cls.gtk = Mock()
        namespace = {'Gtk': cls.gtk, 'Pango': Mock(), 'json': json,
                     'observation_summary': core.observation_summary}
        definition = ast.ClassDef(name='PresentationApp', bases=[], keywords=[], body=methods, decorator_list=[])
        ast.fix_missing_locations(definition)
        exec(compile(ast.Module(body=[definition], type_ignores=[]), str(source), 'exec'), namespace)
        cls.app = namespace['PresentationApp']

    def test_details_are_closed_and_exact_raw_json_is_retained(self):
        self.gtk.reset_mock()
        app = self.app()
        app.label = Mock(return_value=Mock())
        app.status_views = {}
        app.detail_views = {}
        app.observation(Mock(), 'recovery')
        self.gtk.Expander.assert_called_once_with(label='Technical details')
        self.gtk.Expander.return_value.set_expanded.assert_called_once_with(False)
        value = {'tools': {'timeshift': True}, 'filesystems': command('{"blockdevices": []}')}
        app.update_observation('recovery', value)
        self.assertEqual(app.detail_views['recovery'].set_text.call_args.args[0],
                         json.dumps(value, indent=2, ensure_ascii=False))
        self.assertNotIn('{', app.status_views['recovery'].set_text.call_args.args[0])
        self.gtk.TextView.return_value.set_editable.assert_called_once_with(False)

    def test_summary_does_not_mutate_observation(self):
        value = {'tools': {'timeshift': False}, 'filesystems': command('actual output')}
        before = json.dumps(value, sort_keys=True)
        core.observation_summary('recovery', value)
        self.assertEqual(json.dumps(value, sort_keys=True), before)


if __name__ == '__main__':
    unittest.main()
