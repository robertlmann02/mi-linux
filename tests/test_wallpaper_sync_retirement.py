"""Safe offline migration tests; never contact a physical desktop or user bus."""
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

REPO = Path(__file__).resolve().parents[1]
PKG = REPO / 'packages/mi-linux-default-settings'
LOADER = importlib.machinery.SourceFileLoader('retire_sync', str(PKG / 'defaults/sbin/mi-linux-retire-wallpaper-sync'))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
assert SPEC is not None
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)


class Retirement(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def put(self, relative, value='legacy'):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
        return path

    def test_all_legacy_locations_and_privileges_removed(self):
        self.put('etc/passwd', 'testuser:x:1000:1000:Test:/home/testuser:/bin/sh\n')
        directories = [*MODULE.SYSTEM_DIRS, 'home/testuser/.config/systemd/user', 'root/.config/systemd/user', 'etc/skel/.config/systemd/user']
        targets = []
        for directory in directories:
            for unit in MODULE.UNITS:
                for suffix in MODULE.SUFFIXES:
                    targets.append(self.put(directory + '/' + unit + suffix))
                activation = self.root / directory / 'default.target.wants' / unit
                activation.parent.mkdir(exist_ok=True)
                activation.symlink_to('../' + unit)
                targets.append(activation)
        for relative in ('etc/sudoers.d/mi-linux-wallpaper-sync', 'etc/polkit-1/rules.d/50-mi-linux-wallpaper-sync.rules', 'usr/share/polkit-1/actions/org.mi-linux-wallpaper-sync.policy', 'usr/bin/mi-linux-wallpaper-sync-user', 'usr/lib/mi-linux/mi-linux-wallpaper-sync-root', 'usr/lib/mi-linux/mi-linux-gdm-wallpaper-theme', 'etc/xdg/autostart/mi-linux-wallpaper-sync.desktop', 'home/testuser/.config/autostart/mi-linux-wallpaper-sync.desktop'):
            targets.append(self.put(relative))
        retained = [self.put(x, 'preserve me') for x in ('etc/dconf/db/gdm.d/99-mi-linux-wallpaper-sync', 'var/lib/mi-linux/wallpaper-sync/current-wallpaper.jpg', 'usr/share/gnome-shell/gnome-shell-theme.gresource', 'etc/systemd/user/unrelated.timer', 'etc/sudoers.d/unrelated', 'etc/xdg/autostart/mi-linux-welcome.desktop', 'home/testuser/.config/dconf/user')]
        manager = Mock()
        MODULE.retire(self.root, manager)
        MODULE.retire(self.root, manager)
        self.assertTrue(all(not x.exists() and not x.is_symlink() for x in targets))
        self.assertTrue(all(x.read_text() == 'preserve me' for x in retained))
        manager.assert_not_called()

    def test_upgrade_preserves_existing_and_deleted_policy_without_dconf(self):
        self.put('etc/dconf/db/local.d/90-mannpro-gnome-hardening', 'existing policy')
        self.put('etc/dconf/db/gdm.d/99-mi-linux-wallpaper-sync', 'existing login art')
        self.put('etc/xdg/mimeapps.list', 'existing mail handlers')
        self.put('etc/dconf/db/local', 'compiled database')
        env = dict(os.environ, DPKG_ROOT=str(self.root))
        subprocess.run(['sh', str(PKG / 'debian/preinst'), 'upgrade', '0.1.0-17', '0.1.0-20'], env=env, check=True)
        # Simulate unpack replacing conffiles and restoring a deliberately deleted one.
        self.put('etc/dconf/db/local.d/90-mannpro-gnome-hardening', 'new package policy')
        self.put('etc/xdg/mimeapps.list', 'new package mail handlers')
        missing = self.put('etc/apt/sources.list.d/debian.sources', 'new package sources')
        target = self.root / 'usr/lib/mi-linux/mi-linux-retire-wallpaper-sync'
        target.parent.mkdir(parents=True)
        shutil.copy2(PKG / 'defaults/sbin/mi-linux-retire-wallpaper-sync', target)
        for _ in range(2):
            subprocess.run(['sh', str(PKG / 'debian/postinst'), 'configure', '0.1.0-17'], env=env, check=True)
        self.assertEqual((self.root / 'etc/dconf/db/local.d/90-mannpro-gnome-hardening').read_text(), 'existing policy')
        self.assertEqual((self.root / 'etc/xdg/mimeapps.list').read_text(), 'existing mail handlers')
        self.assertEqual((self.root / 'etc/dconf/db/gdm.d/99-mi-linux-wallpaper-sync').read_text(), 'existing login art')
        self.assertEqual((self.root / 'etc/dconf/db/local').read_text(), 'compiled database')
        self.assertFalse(missing.exists())
        self.assertFalse((self.root / 'var/lib/mi-linux/sync-retirement-upgrade').exists())

    def test_runtime_command_only_addresses_exact_retired_units(self):
        with patch.object(MODULE.subprocess, 'run') as run:
            MODULE.run_manager(1000, 'testuser', ['stop', *MODULE.UNITS])
        command = run.call_args.args[0]
        self.assertIn('XDG_RUNTIME_DIR=/run/user/1000', command)
        self.assertEqual(command[-4:], ['stop', *MODULE.UNITS])
        self.assertEqual(run.call_args.kwargs['timeout'], 25)
        self.assertNotIn('restart', command)

    def test_package_no_longer_ships_activation_or_elevated_sync(self):
        for relative in ('defaults/bin/mi-linux-wallpaper-sync-user', 'defaults/sbin/mi-linux-wallpaper-sync-root', 'defaults/sbin/mi-linux-gdm-wallpaper-theme', 'defaults/sudoers/mi-linux-wallpaper-sync'):
            self.assertFalse((PKG / relative).exists())
        self.assertFalse(list((PKG / 'defaults/systemd').rglob('mi-linux-wallpaper-sync.*')))
        self.assertIn('evolution | geary', (PKG / 'debian/control').read_text())


if __name__ == '__main__':
    unittest.main()
