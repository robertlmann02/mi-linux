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
        release = self.section(4)
        self.assertIn("successfully installed on physical hardware", release)
        self.assertIn("used daily by the project maintainer", release)
        self.assertIn("independent inspection", release)

    def test_privacy_and_landing_agree(self):
        privacy = (ROOT / "PRIVACY.md").read_text()
        self.assertIn("successful physical installation and daily use", privacy)
        landing = (ROOT / "README.md").read_text()
        self.assertNotRegex(landing, re.compile(r"maintainer\s+(?:has\s+)?(?:not|never)\s+(?:tested|installed)", re.I))

    def test_vm_failure_stays_separate(self):
        release = self.section(4)
        self.assertIn("tested virtual machine configuration", release)
        self.assertIn("distinct from the successful physical hardware experience", release)
        self.assertIn("original installation media and installer path", release)
        self.assertIn("could not be conclusively established", release)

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
        updates = self.section(11)
        self.assertIn("six months behind routine Debian Testing changes", updates)
        self.assertIn("quarterly update policy", updates)
        self.assertNotIn("six-month feature update cycle", updates)
        self.assertIn("continued development and validation", updates)


if __name__ == "__main__":
    unittest.main()
