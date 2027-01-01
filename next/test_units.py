import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name('units.py').resolve()


class UnitsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def generate(self, *args):
        return subprocess.run([sys.executable, '-I', str(SCRIPT), *args],
                              cwd=self.root, capture_output=True, text=True)

    def test_import_does_not_generate(self):
        code = 'import runpy; runpy.run_path(' + repr(str(SCRIPT)) + ')'
        subprocess.run([sys.executable, '-I', '-c', code], cwd=self.root, check=True)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_defaults(self):
        for _ in range(2):
            result = self.generate()
            self.assertEqual(result.returncode, 0, result.stderr)
        root = self.root / 'generated-units'
        self.assertEqual(len(list(root.iterdir())), 6)
        service = (root / 'mi-next@.service').read_text()
        self.assertIn('WorkingDirectory=%h/mi-linux/next\n', service)
        self.assertNotIn('ExecStopPost', service)
        for mode in ('daily', 'weekly', 'monthly', 'quarterly', 'advisory'):
            text = (root / f'mi-next-{mode}.timer').read_text()
            self.assertIn(f'Unit=mi-next@{mode}.service\n', text)
            self.assertIn('Persistent=true\n', text)
            self.assertIn('WantedBy=timers.target\n', text)

    def test_reject_unsafe_paths_before_writing(self):
        for flag in ('--workdir', '--alert-script'):
            for value in ('relative', '/a/../b', '/x %i', '/x\nExecStart=/bin/false', '/$HOME', '/%n'):
                with self.subTest(flag=flag, value=value):
                    self.assertNotEqual(self.generate(flag, value).returncode, 0)
                    self.assertFalse((self.root / 'generated-units').exists())

    def test_conflict_does_not_write_partial_set(self):
        root = self.root / 'generated-units'
        root.mkdir()
        conflict = root / 'mi-next-weekly.timer'
        conflict.write_text('preserve')
        self.assertNotEqual(self.generate().returncode, 0)
        self.assertEqual(list(root.iterdir()), [conflict])
        self.assertEqual(conflict.read_text(), 'preserve')

    def test_custom_paths(self):
        result = self.generate('--workdir', '/srv/review', '--output', 'out',
                               '--alert-script', '%h/bin/notify.py')
        self.assertEqual(result.returncode, 0, result.stderr)
        service = self.root / 'out/mi-next@.service'
        self.assertTrue(service.exists())
        text = service.read_text()
        self.assertIn('WorkingDirectory=/srv/review\n', text)
        self.assertIn('ExecStart=/usr/bin/python3 -I /srv/review/ops.py %i\n', text)
        self.assertIn('ExecStopPost=/usr/bin/python3 -I %h/bin/notify.py %i\n', text)
