"""Keep the landing page consistent with documented physical installation use."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallationStatusConsistencyTests(unittest.TestCase):
    def test_landing_explicitly_acknowledges_physical_daily_use(self):
        text = (ROOT / "README.md").read_text()
        opening = text.split("## 1. Overview", 1)[0]
        self.assertRegex(opening, r"maintainer has successfully installed MI Linux on\s+physical hardware and uses it daily")
        row = next(line for line in text.splitlines() if line.startswith("| Physical reference |"))
        self.assertIn("used daily by the maintainer", row)

    def test_privacy_and_landing_agree(self):
        privacy = (ROOT / "PRIVACY.md").read_text()
        self.assertIn("successful physical installation and daily use", privacy)
        landing = (ROOT / "README.md").read_text()
        self.assertNotRegex(landing, re.compile(r"maintainer\s+(?:has\s+)?(?:not|never)\s+(?:tested|installed)", re.I))

    def test_vm_failure_stays_separate(self):
        text = (ROOT / "README.md").read_text()
        self.assertIn("separate tested VM configuration", text)
        self.assertIn("not evidence that physical installations are broken", text)
        self.assertIn("Exact original installation-media provenance was not recovered", text)


if __name__ == "__main__":
    unittest.main()
