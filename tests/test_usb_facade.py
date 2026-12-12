"""Exercise the real writer facade without opening or writing any device."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class UsbFacadeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.directory = self.root / 'directory with spaces'
        self.directory.mkdir()
        for name in ('write-usb.sh', 'usb_safety.py'):
            shutil.copy2(REPO / 'scripts' / name, self.directory / name)
        self.facade = self.directory / 'write-usb.sh'
        self.facade.chmod(0o755)
        self.marker = self.root / 'untrusted-code-ran'

    def run_facade(self, environment, relative=False):
        # No arguments: helper prints usage and exits before any device checks.
        command = ['./write-usb.sh'] if relative else [str(self.facade)]
        return subprocess.run(command, cwd=self.directory if relative else self.root,
                              env=environment, text=True, capture_output=True, timeout=10)

    def assert_safe(self, result):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('Usage: write-usb.sh', result.stderr)
        self.assertFalse(self.marker.exists())

    def test_caller_path_cannot_select_interpreter_or_dirname(self):
        malicious = self.root / 'bin'
        malicious.mkdir()
        for name in ('python3', 'dirname'):
            executable = malicious / name
            executable.write_text('#!/bin/sh\n/usr/bin/touch "' + str(self.marker) + '"\nexit 99\n')
            executable.chmod(0o755)
        self.assert_safe(self.run_facade({'PATH': str(malicious), 'LANG': 'C.UTF-8'}))

    def test_pythonpath_cannot_inject_standard_library_modules(self):
        poison = self.root / 'poison'
        poison.mkdir()
        (poison / 'hashlib.py').write_text('from pathlib import Path\nPath(' + repr(str(self.marker)) + ').touch()\nraise RuntimeError("poison")\n')
        self.assert_safe(self.run_facade({'PATH': '/usr/bin:/bin', 'PYTHONPATH': str(poison),
                                         'PYTHONHOME': str(poison), 'LANG': 'C.UTF-8'}))

    def test_shell_startup_file_and_imported_exec_function_are_ignored(self):
        startup = self.root / 'startup'
        startup.write_text('/usr/bin/touch "' + str(self.marker) + '"\n')
        environment = {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'BASH_ENV': str(startup),
                       'BASH_FUNC_exec%%': '() { /usr/bin/touch "' + str(self.marker) + '"; }'}
        self.assert_safe(self.run_facade(environment))

    def test_relative_facade_and_spaces_preserve_usage(self):
        self.assert_safe(self.run_facade({'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8'}, relative=True))


if __name__ == '__main__':
    unittest.main()
