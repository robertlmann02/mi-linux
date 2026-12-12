"""Opaque surface defaults, without changing artwork or installer profiles."""
from pathlib import Path
import configparser
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = ROOT / 'packages/mi-linux-default-settings/defaults'


def keyfile(path):
    parser = configparser.ConfigParser(interpolation=None)
    parser.read(path)
    return parser


class OpaqueDesktopDefaults(unittest.TestCase):
    def test_gtk_surface_alpha_is_one_without_color_changes(self):
        for version in ('3.0', '4.0'):
            css = (DEFAULTS / f'skel/.config/gtk-{version}/gtk.css').read_text()
            self.assertIn('rgba(23, 20, 33, 1.0)', css)
            self.assertNotIn('0.82', css)
            self.assertIn('#f6f5f4', css)

    def test_blur_removed_from_every_enabled_default(self):
        for path in (DEFAULTS / 'dconf/00-mi-linux-defaults',
                     DEFAULTS / 'dconf/90-mannpro-gnome-hardening',
                     ROOT / 'config/includes.chroot/etc/dconf/db/local.d/00-mi-linux-defaults'):
            enabled = keyfile(path)['org/gnome/shell']['enabled-extensions']
            self.assertNotIn('blur-my-shell@aunetx', enabled)
            self.assertIn('ding@rastersoft.com', enabled)
            self.assertIn('arcmenu@arcmenu.com', enabled)

    def test_panel_preview_and_window_peek_do_not_transmit_background(self):
        p = keyfile(DEFAULTS / 'dconf/90-mannpro-gnome-hardening')
        panel = p['org/gnome/shell/extensions/dash-to-panel']
        self.assertEqual(panel['trans-panel-opacity'], '1.0')
        self.assertEqual(panel['trans-use-custom-opacity'], 'true')
        self.assertEqual(panel['trans-use-dynamic-opacity'], 'false')
        self.assertEqual(panel['trans-use-custom-gradient'], 'false')
        self.assertEqual(panel['preview-custom-opacity'], '100')
        self.assertEqual(panel['peek-mode-opacity'], '255')
        self.assertEqual(p['org/gnome/shell/extensions/blur-my-shell/panel']['blur'], 'false')

    def test_menu_surface_colors_opaque_but_decorative_alpha_preserved(self):
        p = keyfile(DEFAULTS / 'dconf/90-mannpro-gnome-hardening')
        menu = p['org/gnome/shell/extensions/arcmenu']
        for name, rgb in [('menu-background-color', '20,20,22'),
                          ('menu-item-hover-bg-color', '21,83,158'),
                          ('menu-item-active-bg-color', '25,98,163')]:
            self.assertEqual(menu[name], f'"rgba({rgb},1.0)"')
        self.assertEqual(menu['menu-border-color'], '"rgba(255,255,255,0.18)"')
        self.assertEqual(menu['menu-separator-color'], '"rgba(255,255,255,0.1)"')
        self.assertEqual(menu['menu-layout'], '"Windows"')
        self.assertEqual(p['org/gnome/desktop/interface']['gtk-theme'], '"Adwaita-dark"')

    def test_legacy_delivery_is_syntax_valid_without_activating_profile(self):
        legacy = ROOT / 'config/profiles/legacy-calamares/includes.chroot'
        helper = legacy / 'usr/bin/add-calamares-desktop-icon'
        subprocess.run(['/bin/sh', '-n', str(helper)], check=True, timeout=5)
        text = helper.read_text()
        self.assertIn('metadata::trusted true', text)
        self.assertIn('"$DESKTOP/Install MI Linux.desktop"', text)
        app = keyfile(legacy / 'etc/skel/Desktop/Install MI Linux.desktop')['Desktop Entry']
        self.assertEqual(app['Exec'], 'calamares-install-debian')
        self.assertEqual(app['TryExec'], 'calamares-install-debian')
        autostart = keyfile(legacy / 'etc/xdg/autostart/calamares-desktop-icon.desktop')['Desktop Entry']
        self.assertEqual(autostart['Exec'], 'add-calamares-desktop-icon')
        self.assertNotIn('X-GNOME-Autostart-Phase', autostart)
        self.assertFalse((ROOT / 'config/includes.chroot/usr/bin/add-calamares-desktop-icon').exists())


if __name__ == '__main__':
    unittest.main()
