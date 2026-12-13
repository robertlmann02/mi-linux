"""Protect completed issue status without closing the separate VM validation gate."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ResolvedIssueStatusTests(unittest.TestCase):
    def test_public_status_surfaces_link_both_completed_issues(self):
        for name in ('README.md', 'ROADMAP.md', 'docs/KNOWN-ISSUES.md',
                     'docs/RELEASE-NOTES-2026-12-12.md', 'docs/RESOLVED-ISSUES.md',
                     'website/known-issues.html', 'website/release-notes.html'):
            with self.subTest(path=name):
                text = (ROOT / name).read_text()
                for marker in ('Status: Resolved', '/mi-linux/issues/1',
                               '/mi-linux/issues/2', '2026-12-12'):
                    self.assertIn(marker, text)
                self.assertIn('pending validation', text.lower())

    def test_resolution_explains_corrections_and_limits(self):
        text = (ROOT / 'docs/RESOLVED-ISSUES.md').read_text()
        for marker in ('0.1.0-23', '0.1.0-9', '226 regular files',
                       '12 refreshed boot/shutdown cases', 'six geometries',
                       'Cause and technical correction', 'Validation and outcome',
                       'one-shot', 'static', 'Pending validation',
                       'has not been retested', 'root cause was not established'):
            self.assertIn(marker, text)

    def test_migration_checklist_is_explicitly_historical(self):
        text = (ROOT / 'docs/WALLPAPER-SYNC-RETIREMENT.md').read_text()
        self.assertIn('Status: Resolved', text)
        self.assertIn('Historical next-ISO checklist', text)
        self.assertIn('unchecked boxes are historical', text)
        self.assertNotIn('## Next ISO action item', text)

    def test_website_keeps_resolutions_outside_vm_pending_section(self):
        text = (ROOT / 'website/known-issues.html').read_text()
        self.assertLess(text.index('id="resolved-issue-2"'),
                        text.index('id="pending-validation"'))


if __name__ == '__main__':
    unittest.main()
