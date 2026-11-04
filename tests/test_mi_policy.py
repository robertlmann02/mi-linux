"""Deterministic policy tests; no desktop or privileged services required."""
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src' / 'mi-desktop-policy'))
from mi_desktop_policy import (  # noqa: E402
    DESKTOP_RESET_ALLOWLIST, Plan, RestartObservation, RestartPolicy,
    ResetRequest, UpdateRequest, evaluate_document, plan_desktop_reset,
    plan_restart, plan_update,
)


class UpdateTests(unittest.TestCase):
    def test_manual_choices_and_automatic_security(self):
        for choice, action in [(None, 'prompt_recovery'), ('create', 'create_recovery_first'),
                               ('skip', 'install_updates'), ('cancel', 'cancel')]:
            with self.subTest(choice=choice):
                self.assertEqual(plan_update(UpdateRequest('manual', choice)).action, action)
        self.assertEqual(plan_update(UpdateRequest('security')).action, 'install_updates')
        for choice in ['create', 'skip', 'cancel']:
            self.assertEqual(plan_update(UpdateRequest('security', choice)).action, 'block')

    def test_invalid_requests(self):
        for value in ['automatic', '', None, True, 1, [], {}]:
            self.assertEqual(plan_update(UpdateRequest(value)).reason, 'invalid_input')
        for value in ['', 'yes', False, 1, [], {}]:
            self.assertEqual(plan_update(UpdateRequest('manual', value)).action, 'block')
        self.assertEqual(plan_update(None).action, 'block')


class RestartTests(unittest.TestCase):
    policy = RestartPolicy(idle_threshold_seconds=600, window_start_minute=60,
                           window_end_minute=120)

    def obs(self, **overrides):
        values = dict(pending=True, scheduled=True, local_minute=60,
                      idle_seconds=600, downloads=False, backups=False,
                      installations=False, media_playback=False, inhibitors=())
        values.update(overrides)
        return RestartObservation(**values)

    def test_all_activity_and_gate_combinations(self):
        # 2 pending x 2 scheduled x 3^4 activity x 3 inhibitors = 972 cases.
        for pending, scheduled in itertools.product([False, True], repeat=2):
            for activity in itertools.product([False, True, None], repeat=4):
                for inhibitors in [(), ('backup',), None]:
                    obs = self.obs(pending=pending, scheduled=scheduled,
                                   **dict(zip(['downloads', 'backups', 'installations',
                                              'media_playback'], activity)),
                                   inhibitors=inhibitors)
                    expected = pending and scheduled and all(x is False for x in activity) and inhibitors == ()
                    with self.subTest(observation=obs):
                        self.assertEqual(plan_restart(self.policy, obs).action == 'restart_eligible', expected)

    def test_every_binary_restart_gate_combination(self):
        # All nine gates independently vary; eligibility requires every gate.
        for gates in itertools.product([False, True], repeat=9):
            pending, scheduled, window, idle, downloads, backups, installs, media, inhibitor = gates
            obs = self.obs(pending=pending, scheduled=scheduled,
                           local_minute=60 if window else 120,
                           idle_seconds=600 if idle else 599,
                           downloads=downloads, backups=backups,
                           installations=installs, media_playback=media,
                           inhibitors=('busy',) if inhibitor else ())
            expected = pending and scheduled and window and idle and not any(
                [downloads, backups, installs, media, inhibitor])
            self.assertEqual(plan_restart(self.policy, obs).action == 'restart_eligible', expected)

    def test_window_and_idle_boundaries(self):
        for minute, permitted in [(0, False), (59, False), (60, True),
                                  (119, True), (120, False), (1439, False)]:
            self.assertEqual(plan_restart(self.policy, self.obs(local_minute=minute)).action == 'restart_eligible', permitted)
        for idle, permitted in [(0, False), (599, False), (600, True), (601, True)]:
            self.assertEqual(plan_restart(self.policy, self.obs(idle_seconds=idle)).action == 'restart_eligible', permitted)
        overnight = RestartPolicy(600, 1380, 60)
        for minute, permitted in [(1379, False), (1380, True), (1439, True),
                                  (0, True), (59, True), (60, False)]:
            self.assertEqual(plan_restart(overnight, self.obs(local_minute=minute)).action == 'restart_eligible', permitted)

    def test_unconfigured_policy_blocks(self):
        for policy in [RestartPolicy(), RestartPolicy(600), RestartPolicy(None, 60, 120),
                       RestartPolicy(600, 60), RestartPolicy(600, None, 120)]:
            self.assertEqual(plan_restart(policy, self.obs()).reason, 'restart_policy_unconfigured')

    def test_all_fields_unknown_or_malformed(self):
        fields = ['pending', 'scheduled', 'local_minute', 'idle_seconds', 'downloads',
                  'backups', 'installations', 'media_playback', 'inhibitors']
        for field in fields:
            for bad in [None, 'unknown', {}, [], 1.5, True if field in ['local_minute', 'idle_seconds', 'inhibitors'] else 1]:
                with self.subTest(field=field, bad=bad):
                    self.assertNotEqual(plan_restart(self.policy, self.obs(**{field: bad})).action, 'restart_eligible')
        for field, bad in [('local_minute', -1), ('local_minute', 1440),
                           ('idle_seconds', -1), ('inhibitors', ('',)),
                           ('inhibitors', (False,))]:
            self.assertEqual(plan_restart(self.policy, self.obs(**{field: bad})).action, 'block')
        self.assertEqual(plan_restart(None, self.obs()).action, 'block')
        self.assertEqual(plan_restart(self.policy, None).action, 'block')

    def test_malformed_policy(self):
        for field, bad in itertools.product(['idle_threshold_seconds', 'window_start_minute',
                                            'window_end_minute'], [True, '60', 1.5, -1, [], {}]):
            values = dict(idle_threshold_seconds=600, window_start_minute=60, window_end_minute=120)
            values[field] = bad
            self.assertEqual(plan_restart(RestartPolicy(**values), self.obs()).reason, 'invalid_input')
        for policy in [RestartPolicy(0, 60, 120), RestartPolicy(600, 1440, 120),
                       RestartPolicy(600, 60, 1440), RestartPolicy(600, 60, 60)]:
            self.assertEqual(plan_restart(policy, self.obs()).reason, 'invalid_input')

    def test_specific_deferral_reasons(self):
        cases = [(dict(pending=False), 'no_restart_pending'),
                 (dict(scheduled=False), 'restart_not_scheduled'),
                 (dict(local_minute=120), 'outside_restart_window'),
                 (dict(idle_seconds=599), 'user_not_idle'),
                 (dict(downloads=True), 'downloads_active'),
                 (dict(backups=True), 'backups_active'),
                 (dict(installations=True), 'installations_active'),
                 (dict(media_playback=True), 'media_playback_active'),
                 (dict(inhibitors=('sleep',)), 'restart_inhibited'),
                 (dict(downloads=None), 'activity_unknown')]
        for overrides, reason in cases:
            self.assertEqual(plan_restart(self.policy, self.obs(**overrides)).reason, reason)


class ResetTests(unittest.TestCase):
    def test_explicit_allowlist_and_writability(self):
        for key in sorted(DESKTOP_RESET_ALLOWLIST):
            self.assertEqual(plan_desktop_reset(ResetRequest((key,), ((key, True),))).keys, (key,))
            for writable in [False, None]:
                self.assertEqual(plan_desktop_reset(ResetRequest((key,), ((key, writable),))).action, 'block')

    def test_private_locked_and_non_keys_never_selected(self):
        for key in ['/home/user', 'org.gnome.desktop.privacy::remember-recent-files',
                    'org.gnome.shell::enabled-extensions', 'org.gnome.desktop.interface::gtk-theme',
                    '/', '', None, 1, []]:
            self.assertEqual(plan_desktop_reset(ResetRequest((key,), ((str(key), True),))).action, 'block')
        key = sorted(DESKTOP_RESET_ALLOWLIST)[0]
        for request in [ResetRequest(), ResetRequest((key,), ()),
                        ResetRequest((key, key), ((key, True),)),
                        ResetRequest((key,), ((key, 1),)),
                        ResetRequest((key,), ((key, True), (key, True))),
                        ResetRequest((key,), ((key, True), ('extra', True))),
                        ResetRequest((key, '/home/user'), ((key, True), ('/home/user', True))),
                        ResetRequest([key], ((key, True),)), ResetRequest((key,), None), None]:
            self.assertEqual(plan_desktop_reset(request).action, 'block')


class DocumentAndCliTests(unittest.TestCase):
    def document(self):
        return {'operation': 'restart', 'policy': {'idle_threshold_seconds': 600,
                'window_start_minute': 60, 'window_end_minute': 120},
                'observation': {'pending': True, 'scheduled': True, 'local_minute': 60,
                'idle_seconds': 600, 'downloads': False, 'backups': False,
                'installations': False, 'media_playback': False, 'inhibitors': []}}

    def test_document_paths(self):
        self.assertEqual(evaluate_document(self.document()).action, 'restart_eligible')
        self.assertEqual(evaluate_document({'operation': 'update', 'request': {'kind': 'security'}}).action, 'install_updates')
        self.assertEqual(evaluate_document({'operation': 'update', 'request': {'kind': 'manual'}}).action, 'prompt_recovery')
        key = sorted(DESKTOP_RESET_ALLOWLIST)[0]
        self.assertEqual(evaluate_document({'operation': 'desktop_reset', 'request': {'keys': [key], 'writable': {key: True}}}).action, 'desktop_reset_scope')
        self.assertEqual(evaluate_document({'operation': 'restart', 'policy': {}, 'observation': self.document()['observation']}).reason, 'restart_policy_unconfigured')

    def test_missing_and_extra_fields_fail_closed(self):
        base = self.document()
        for field in base:
            doc = self.document(); del doc[field]
            self.assertEqual(evaluate_document(doc).reason, 'invalid_input')
        for section in ['policy', 'observation']:
            doc = self.document(); doc[section]['surprise'] = True
            self.assertEqual(evaluate_document(doc).reason, 'invalid_input')
        for field in base['observation']:
            doc = self.document(); del doc['observation'][field]
            self.assertEqual(evaluate_document(doc).reason, 'invalid_input')
        for bad in [None, [], 1, 'restart', {}, {'operation': 'reboot'},
                    {'operation': 'update', 'request': {'kind': 'manual', 'extra': True}},
                    {'operation': 'update', 'request': {}},
                    {'operation': 'desktop_reset', 'request': {'keys': [], 'writable': {}}}]:
            self.assertEqual(evaluate_document(bad).action, 'block')

    def run_cli(self, text):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
            path = Path(directory) / 'input.json'; path.write_text(text)
            return subprocess.run([sys.executable, '-m', 'mi_desktop_policy', '--input', str(path)],
                                  env={**os.environ, 'PYTHONPATH': str(ROOT / 'src' / 'mi-desktop-policy'),
                                       'PYTHONDONTWRITEBYTECODE': '1'}, capture_output=True, text=True)

    def test_cli_uses_actual_file(self):
        result = self.run_cli(json.dumps(self.document()))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['action'], 'restart_eligible')
        self.assertNotIn('live', json.loads(result.stdout))
        doc = self.document(); doc['observation']['backups'] = True
        result = self.run_cli(json.dumps(doc))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)['reason'], 'backups_active')

    def test_cli_bad_json_duplicate_keys_and_nonfinite(self):
        for text in ['{', 'null', '{"operation":"update","operation":"restart"}',
                     '{"operation":"update","request":{"kind":"security","choice":NaN}}',
                     '{"operation":"update","request":{"kind":"security","kind":"manual"}}',
                     '[' * 1100 + ']' * 1100]:
            result = self.run_cli(text)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(json.loads(result.stdout)['action'], 'block')

    def test_cli_invalid_encoding_and_size(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as directory:
            path = Path(directory) / 'invalid.json'
            for raw in [b'\xff', b' ' * (1024 * 1024 + 1)]:
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, '-m', 'mi_desktop_policy', '--input', str(path)],
                                        env={**os.environ, 'PYTHONPATH': str(ROOT / 'src' / 'mi-desktop-policy'),
                                             'PYTHONDONTWRITEBYTECODE': '1'}, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)['reason'], 'invalid_input')

    def test_cli_missing_file(self):
        result = subprocess.run([sys.executable, '-m', 'mi_desktop_policy', '--input', '/nonexistent/mi-policy.json'],
                                env={**os.environ, 'PYTHONPATH': str(ROOT / 'src' / 'mi-desktop-policy'),
                                     'PYTHONDONTWRITEBYTECODE': '1'}, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)['reason'], 'invalid_input')


if __name__ == '__main__':
    unittest.main()
