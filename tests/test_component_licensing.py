"""Current-component license scope and exact photo exclusion regressions."""
from pathlib import Path
import hashlib
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PHOTO = 'hyundai-ioniq-6-n-3440x1440.jpg'
VERSIONS = {
    'mi-desktop-settings': '0.1.0-2',
    'mi-linux-archive-keyring': '0.1.0-6',
    'mi-linux-branding': '0.1.0-9',
    'mi-linux-default-settings': '0.1.0-23',
    'mi-linux-gaming-meta': '0.1.0-6',
    'mi-linux-gnome-theme': '0.1.0-6',
    'mi-linux-update-manager': '0.1.0-7',
    'mi-linux-wallpapers': '0.1.0-11',
    'mi-linux-welcome': '0.1.0-9',
}


class ComponentLicensingTests(unittest.TestCase):
    def test_current_notices_and_package_versions(self):
        packages = ROOT / 'packages'
        self.assertEqual({p.parent.parent.name for p in packages.glob('*/debian/copyright')}, set(VERSIONS))
        for name, version in VERSIONS.items():
            with self.subTest(package=name):
                directory = packages / name / 'debian'
                self.assertTrue((directory / 'changelog').read_text().startswith(f'{name} ({version})'))
                notice = (directory / 'copyright').read_text()
                self.assertNotIn('LicenseRef-PermissionNotSpecified', notice)
                if name == 'mi-desktop-settings':
                    self.assertIn('License: GPL-3+', notice)
                else:
                    self.assertIn('2026-12-12', notice)
                    self.assertIn('Copyright: 2026 Mann Industries', notice)
                    self.assertIn('License: GPL-3\n', notice)
                    self.assertNotIn('License: GPL-3+', notice)
                    self.assertIn('X-MI-Linux-Release-Blocker: none-in-current-component-scope', notice)

    def test_artwork_is_not_gpl_relicensed(self):
        for package, pattern in [('mi-linux-branding', 'assets/*'),
                                 ('mi-linux-wallpapers', 'assets/mannindustries/mi_linux_*.jpg')]:
            notice = (ROOT / 'packages' / package / 'debian/copyright').read_text()
            stanza = next(p for p in notice.split('\n\n') if p.startswith('Files: ' + pattern + '\n'))
            self.assertIn('License: LicenseRef-MannIndustries-AllRightsReserved', stanza)
            self.assertIn('official MI Linux distribution', stanza)
        notice = (ROOT / 'packages/mi-linux-branding/debian/copyright').read_text()
        stanza = next(p for p in notice.split('\n\n') if p.startswith('Files: assets/plymouth/*\n'))
        self.assertIn('License: GPL-3', stanza)

    def test_only_excluded_photo_is_absent_and_catalog_is_complete(self):
        package = ROOT / 'packages/mi-linux-wallpapers'
        assets = package / 'assets/mannindustries'
        self.assertFalse((assets / PHOTO).exists())
        pictures = list(assets.glob('*.jpg'))
        self.assertEqual(len(pictures), 25)
        self.assertTrue(all(p.name.startswith('mi_linux_') for p in pictures))
        catalog_text = (package / 'background-properties/mi-linux-wallpapers.xml').read_text()
        self.assertNotIn(PHOTO, catalog_text)
        catalog = ET.fromstring(catalog_text)
        names = [Path(e.text or '').name for e in catalog.findall('wallpaper/filename')]
        self.assertEqual(len(names), 25)
        self.assertEqual(set(names), {p.name for p in pictures})
        for p in (ROOT / 'packages/mi-linux-default-settings/defaults').rglob('*'):
            if p.is_file() and '__pycache__' not in str(p):
                text = p.read_text()
                self.assertNotIn(PHOTO, text)
                for name in re.findall(r'/usr/share/backgrounds/mannindustries/([^\s\"\']+)', text):
                    self.assertTrue((assets / name).is_file(), name)

    def test_full_gpl_text_not_a_scope_shortcut(self):
        license_file = ROOT / 'LICENSES/MI-OWNED-COMPONENTS-GPL-3.0.txt'
        text = license_file.read_text()
        self.assertIn('GNU GENERAL PUBLIC LICENSE', text)
        self.assertIn('END OF TERMS AND CONDITIONS', text)
        self.assertGreater(len(text), 30000)
        docs = (ROOT / 'docs/LICENSES-AND-BRANDING.md').read_text()
        self.assertIn('GNU GPL version 3 only', docs)
        self.assertIn('CC BY-SA 4.0', docs)
        self.assertIn('GPL-3-or-later', docs)
        self.assertIn('Third-party software retains its own licenses', docs)


if __name__ == '__main__':
    unittest.main()
