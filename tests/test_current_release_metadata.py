"""Keep current download identity distinct from the historical source record."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
HASH = 'be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09'
OLD_HASH = '1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b'
TAG = 'v0.1.0-founder-preview-20261212'
ALPHA_TAG = 'v2027.1-alpha1'
RELEASES = 'https://github.com/robertlmann02/mi-linux/releases/tag/'


class CurrentReleaseMetadataTests(unittest.TestCase):
    def test_current_identity_and_verification_guides_agree(self):
        for name in ('README.md', 'website/download.html', 'website/release-notes.html',
                     'docs/GETTING-STARTED.md', 'docs/INSTALL.md',
                     'docs/VERIFY-DOWNLOAD.md', 'docs/KNOWN-ISSUES.md',
                     'docs/RELEASE-NOTES-2026-12-12.md',
                     'docs/CORRESPONDING-SOURCE-2026-12-12.md'):
            text = (ROOT / name).read_text()
            with self.subTest(path=name):
                self.assertIn(HASH, text)
                self.assertIn('3,055,550,464', text)
                self.assertNotIn(OLD_HASH, text)

    def test_current_github_links_have_dated_release_tag(self):
        for name in ('README.md', 'website/download.html', 'website/release-notes.html',
                     'docs/INSTALL.md', 'docs/VERIFY-DOWNLOAD.md'):
            text = (ROOT / name).read_text()
            with self.subTest(path=name):
                tags = re.findall(r'/releases/tag/([^\s)"<>]+)', text)
                expected = {TAG} if name.startswith('docs/') else {TAG, ALPHA_TAG}
                self.assertEqual(set(tags), expected)
                for tag in expected:
                    self.assertIn(RELEASES + tag, text)

    def test_readme_separates_alpha_downloads_from_founder_history(self):
        text = (ROOT / 'README.md').read_text()
        downloads = text.split('## 8. ', 1)[1].split('## 9. ', 1)[0]
        self.assertEqual(re.findall(r'^### (.+)$', downloads, re.M), [
            '8.1 MI Linux Desktop 2027.1', '8.2 MI Linux Server 2027.1',
            '8.3 Download Verification', '8.4 Previous Releases',
        ])
        alpha, previous = downloads.split('### 8.4 Previous Releases')
        self.assertIn(f']({RELEASES}{ALPHA_TAG})', alpha)
        self.assertNotIn('Founder', alpha)
        self.assertNotIn(HASH, alpha)
        for edition in ('desktop', 'server'):
            iso = f'mi-linux-{edition}-2027.1-alpha1-amd64.iso'
            self.assertIn(f'](https://mi-linux.mannindustries.org/downloads/2027.1-alpha1/{edition}/{iso})', alpha)
        self.assertIn(f']({RELEASES}{TAG})', previous)
        self.assertIn(HASH, previous)
        self.assertIn('3,055,550,464', previous)
        for guide in ('docs/INSTALL.md', 'docs/VERIFY-DOWNLOAD.md'):
            self.assertIn(f']({guide})', alpha)
            self.assertIn(f']({guide}#founder)', previous)
            self.assertTrue((ROOT / guide).is_file())

    def test_historical_record_retains_its_image_identity(self):
        for name in ('docs/RELEASE-NOTES-2026-11-05-v3.md',
                     'docs/IMAGE-AUDIT-2026-12-11.md',
                     'docs/CORRESPONDING-SOURCE-2026-11-05-v3.md'):
            self.assertIn(OLD_HASH, (ROOT / name).read_text())

    def test_professional_readme_sections_and_footer_are_retained(self):
        text = (ROOT / 'README.md').read_text()
        headings = re.findall(r'^## (\d+)\.', text, re.M)
        self.assertEqual(headings, [str(n) for n in range(1, 17)])
        self.assertIn('Explore. Experience. Make it yours.', text)
        self.assertIn('docs/assets/installed-desktop-demo-2026-12.mp4', text)
        self.assertIn('.github/assets/mannindustries-logo.png', text)

    def test_release_scope_is_explicit(self):
        text = (ROOT / 'docs/RELEASE-NOTES-2026-12-12.md').read_text()
        for marker in ('offline refresh', 'not a fresh', '1,774',
                       '0.1.0-23', '0.1.0-9', 'no new',
                       '/downloads/releases/2026-12-12/', 'not APT rollout'):
            self.assertIn(marker, text)


if __name__ == '__main__':
    unittest.main()
