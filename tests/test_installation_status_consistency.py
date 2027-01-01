"""Keep the product README complete and its installation claims consistent."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallationStatusConsistencyTests(unittest.TestCase):
    def section(self, number):
        text = (ROOT / "README.md").read_text()
        match = re.search(
            rf"^## {number}\. .*?(?=^## \d+\. |\Z)", text, re.M | re.S
        )
        if match is None:
            self.fail(f"Missing README section {number}")
        return " ".join(match.group().split())

    def test_landing_explicitly_acknowledges_physical_daily_use(self):
        release = self.section(11)
        self.assertIn("successfully installed on physical hardware", release)
        self.assertIn("used daily by the project maintainer", release)
        self.assertIn("independent inspection", release)

    def test_privacy_and_landing_agree(self):
        privacy = (ROOT / "PRIVACY.md").read_text()
        self.assertIn("successful physical installation and daily use", privacy)
        landing = (ROOT / "README.md").read_text()
        self.assertNotRegex(landing, re.compile(r"maintainer\s+(?:has\s+)?(?:not|never)\s+(?:tested|installed)", re.I))

    def test_historical_vm_result_is_pending_current_image_validation(self):
        release = self.section(11)
        self.assertIn("historical November-image VM desktop transition", release)
        self.assertIn("December 12 image remains pending", release)
        self.assertIn("not a confirmed current failure or verified resolution", release)
        self.assertIn("docs/KNOWN-ISSUES.md", release)
        self.assertIn("original installation media and installer path", release)
        self.assertIn("could not be conclusively established", release)

    def test_four_statuses_and_exact_corrected_components_are_documented(self):
        issues = (ROOT / "docs/KNOWN-ISSUES.md").read_text()
        for status in ("Resolved", "Pending validation", "Known active issue", "Planned improvement"):
            with self.subTest(status=status):
                self.assertIn(f"| {status} |", issues)
        for component in ("mi-linux-default-settings 0.1.0-23", "mi-linux-branding 0.1.0-9", "mi-desktop-settings 0.1.0-2"):
            with self.subTest(component=component):
                self.assertIn(component, issues)
        self.assertIn("be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09", issues)
        self.assertIn("No December 12 retest", issues)
        self.assertIn("Historical November-image record", issues)

    def test_vm_notice_does_not_dominate_product_homepage(self):
        homepage = (ROOT / "website/index.html").read_text()
        self.assertIn('disposable amd64 UEFI virtual machine only', homepage)
        self.assertIn('Turn Secure Boot off in the VM, not on your', homepage)
        self.assertNotRegex(homepage, r"(?i)handoff.{0,20}(?:freeze|failure)")
        self.assertIn('href="release-notes.html"', homepage)
        release = (ROOT / "website/release-notes.html").read_text()
        self.assertIn("Pending validation:", release)
        self.assertIn('href="known-issues.html#pending-validation"', release)

    def test_complete_numbered_readme_and_footer(self):
        text = (ROOT / "README.md").read_text()
        self.assertEqual(
            re.findall(r"^## (\d+)\. ", text, re.M),
            [str(number) for number in range(1, 17)],
        )
        self.assertIn("Thank you for being part of the MI Linux journey.", text)
        self.assertIn("Explore. Experience. Make it yours.", text)
        self.assertTrue(text.rstrip().endswith("</p>"))

    def test_media_and_license_references_preserved(self):
        text = (ROOT / "README.md").read_text()
        paths = (
            ".github/assets/mannindustries-logo.png",
            "docs/assets/installed-desktop-2026-12.png",
            "docs/assets/installed-desktop-demo-2026-12.mp4",
            "LICENSES/MI-OWNED-COMPONENTS-GPL-3.0.txt",
            "LICENSES/BUILD-SCRIPTS-GPL-3.0.txt",
            "LICENSES/DOCUMENTATION-CC-BY-SA-4.0.txt",
            "BRANDING-RIGHTS.md",
        )
        for path in paths:
            with self.subTest(path=path):
                self.assertIn(path, text)
                self.assertTrue((ROOT / path).is_file())
        licensing = self.section(16)
        for term in ("GPL-3.0-only", "GPL-3.0-or-later", "CC BY-SA 4.0", "All Rights Reserved"):
            self.assertIn(term, licensing)
        self.assertIn("does not establish complete corresponding-source coverage", licensing)

    def test_channel_delay_is_distinct_from_release_interval(self):
        updates = self.section(10)
        self.assertIn('January 1, April 1, July 1 and October 1', updates)
        self.assertIn('Urgent security fixes are evaluated separately', updates)
        self.assertIn("six months behind routine Debian Testing changes", updates)
        self.assertIn("quarterly update policy", updates)
        self.assertNotIn("six-month feature update cycle", updates)
        self.assertIn("continued development and validation", updates)

    def test_editions_are_not_founder_downloads(self):
        intro = self.section(1)
        for marker in ('Debian Stable', 'Trixie', 'Debian Testing/Forky',
                       'Public Alpha 1', 'download.html#desktop', 'download.html#server', 'qualify independently',
                       'Enrollment is not open', 'Engineering Preview'):
            self.assertIn(marker, intro)
        self.assertIn('Founder Preview 2026-12-12 only', self.section(8))
        self.assertIn('not a fresh security rebuild', self.section(11))
        self.assertIn('erases the selected USB drive', self.section(9))


if __name__ == "__main__":
    unittest.main()
