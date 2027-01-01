# SPDX-License-Identifier: GPL-3.0-only
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

NEXT = Path(__file__).resolve().parents[1]


class Wiring(unittest.TestCase):
    def test_nested_lint_failure_stops_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'ci').mkdir()
            shutil.copyfile(NEXT / 'ci/check.sh', root / 'ci/check.sh')
            (root / 'test.py').touch()
            (root / 'installer').mkdir()
            (root / 'installer/config.py').write_text('print(missing_name)\n')
            result = subprocess.run(['bash', 'ci/check.sh'], cwd=root, text=True,
                                    capture_output=True, timeout=20)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('F821', result.stdout)
            self.assertIn('installer/config.py', result.stdout)

    def test_read_only_job_runs_local_gate(self):
        workflow = NEXT.parent / '.github/workflows/quality-next.yml'
        self.assertTrue(workflow.is_file(), 'dedicated next quality workflow missing')
        spec = yaml.load(workflow.read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(spec['permissions'], {'contents': 'read'})
        self.assertEqual(set(spec['on']), {'push', 'pull_request', 'workflow_dispatch'})
        steps = spec['jobs']['next']['steps']
        self.assertEqual(steps[0]['with']['persist-credentials'], 'false')
        self.assertEqual(steps[-1]['run'], 'bash next/ci/check.sh')
        self.assertTrue((NEXT / 'ci/check.sh').is_file())
