"""Actual configuration facade regressions; external policy/lb tools are stubs."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class ConfigurationReadinessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'auto').mkdir()
        (self.root / '.build').mkdir()
        self.tools = self.root / 'tools'
        self.tools.mkdir()
        shutil.copy2(REPO / 'auto/config', self.root / 'auto/config')
        self.marker = self.root / '.build/profile'
        self.marker.write_text('installer\n')
        self.tool('python3', 'printf "20260401T000000Z\\n"\n')
        self.tool('lb', 'exit 0\n')

    def tool(self, name, body):
        path = self.tools / name
        path.write_text('#!/bin/sh\n' + body)
        path.chmod(0o755)

    def configure(self, profile='live-only', args=()):
        return subprocess.run(['/bin/sh', str(self.root / 'auto/config'), *args],
                              env={'PATH': str(self.tools) + ':/usr/bin:/bin',
                                   'MI_LINUX_BUILD_PROFILE': profile, 'LANG': 'C.UTF-8'},
                              text=True, capture_output=True, timeout=10)

    def test_unknown_profile_invalidates_previous_ready_state(self):
        result = self.configure('unknown-profile')
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.marker.exists())

    def test_forbidden_mirror_override_invalidates_previous_state(self):
        result = self.configure(args=('--mirror-bootstrap', 'https://example.invalid/'))
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.marker.exists())

    def test_failed_policy_read_invalidates_previous_state(self):
        self.tool('python3', 'exit 19\n')
        result = self.configure()
        self.assertEqual(result.returncode, 19)
        self.assertFalse(self.marker.exists())

    def test_failed_native_configuration_cannot_reuse_previous_state(self):
        self.tool('lb', 'exit 11\n')
        result = self.configure()
        self.assertEqual(result.returncode, 11)
        self.assertFalse(self.marker.exists())

    def test_success_writes_only_selected_profile(self):
        result = self.configure('live-only')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.marker.read_text(), 'live-only\n')


if __name__ == '__main__':
    unittest.main()
