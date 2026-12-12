import ast
import configparser
import hashlib
import io
from pathlib import Path
import shutil
import subprocess
import tarfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVOLUTION = 'org.gnome.Evolution.desktop'
GEARY = 'org.gnome.Geary.desktop'


class EvolutionDefaultTests(unittest.TestCase):
    def test_iso_installs_evolution_not_geary(self):
        packages = (ROOT / 'config/package-lists/mi-linux-base.list.chroot').read_text().splitlines()
        self.assertEqual(packages.count('evolution'), 1)
        self.assertNotIn('geary', packages)

    def test_installed_defaults_prefer_evolution_but_preserve_existing_geary(self):
        control = (ROOT / 'packages/mi-linux-default-settings/debian/control').read_text()
        self.assertIn('\n evolution | geary,', control)
        self.assertNotIn('\n geary,', control)
        header = (ROOT / 'packages/mi-linux-default-settings/debian/changelog').read_text().splitlines()[0]
        self.assertTrue(header.startswith('mi-linux-default-settings ('))
        version = header.partition('(')[2].partition(')')[0]
        self.assertEqual(subprocess.run(['dpkg', '--compare-versions', version, 'ge', '0.1.0-20'],
                                        timeout=10).returncode, 0,
                         'Keep the Evolution/default-policy fix in this or a later source revision')

    def test_every_default_favorite_list_uses_evolution(self):
        paths = [ROOT / 'packages/mi-linux-default-settings/defaults/dconf/00-mi-linux-defaults', ROOT / 'packages/mi-linux-default-settings/defaults/dconf/90-mannpro-gnome-hardening', ROOT / 'config/includes.chroot/etc/dconf/db/local.d/00-mi-linux-defaults']
        for path in paths:
            line = next(l for l in path.read_text().splitlines() if l.startswith('favorite-apps='))
            favorites = ast.literal_eval(line.split('=', 1)[1])
            self.assertEqual(favorites.count(EVOLUTION), 1)
            self.assertNotIn(GEARY, favorites)

    def test_package_and_iso_default_mail_handlers_match(self):
        files = [ROOT / 'packages/mi-linux-default-settings/defaults/xdg/mimeapps.list', ROOT / 'config/includes.chroot/etc/xdg/mimeapps.list']
        for path in files:
            parser = configparser.ConfigParser(interpolation=None)
            parser.read(path)
            for mime in ['x-scheme-handler/mailto', 'message/rfc822']:
                self.assertEqual(parser['Default Applications'][mime].rstrip(';'), EVOLUTION)
        self.assertEqual(files[0].read_bytes(), files[1].read_bytes())
        install = (ROOT / 'packages/mi-linux-default-settings/debian/install').read_text()
        self.assertIn('defaults/xdg/mimeapps.list etc/xdg/', install)

    def test_desktop_policy_locks_unchanged(self):
        path = ROOT / 'packages/mi-linux-default-settings/defaults/dconf-locks/90-mannpro-gnome-hardening'
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), '7cf9d403dd0fdca66f0e172a8558bc260e47133e55ac2a049c2ee5aef5b4940b')

    @unittest.skipUnless(shutil.which('dpkg-deb'), 'Debian package inspection tool required')
    def test_staged_default_package_matches_mail_source(self):
        package = ROOT / 'config/packages.chroot/mi-linux-default-settings_0.1.0-20_all.deb'
        self.assertTrue(package.is_file(), 'Stage the rebuilt defaults package, not an obsolete binary')
        metadata = subprocess.check_output(['dpkg-deb', '-f', str(package), 'Version', 'Depends'], text=True)
        self.assertIn('Version: 0.1.0-20', metadata)
        self.assertIn(' evolution | geary,', metadata)
        self.assertNotIn('geary', [part.strip() for part in metadata.split('Depends:', 1)[1].split(',')])
        payload = subprocess.check_output(['dpkg-deb', '--fsys-tarfile', str(package)])
        with tarfile.open(fileobj=io.BytesIO(payload)) as archive:
            mail_stream = archive.extractfile('./etc/xdg/mimeapps.list')
            assert mail_stream is not None
            self.assertEqual(mail_stream.read(), (ROOT / 'packages/mi-linux-default-settings/defaults/xdg/mimeapps.list').read_bytes())
            lock_stream = archive.extractfile('./etc/dconf/db/local.d/locks/90-mannpro-gnome-hardening')
            assert lock_stream is not None
            self.assertEqual(hashlib.sha256(lock_stream.read()).hexdigest(), '7cf9d403dd0fdca66f0e172a8558bc260e47133e55ac2a049c2ee5aef5b4940b')


if __name__ == '__main__':
    unittest.main()
