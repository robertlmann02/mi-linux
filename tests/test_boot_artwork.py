"""Original-artwork source and native boot-menu checks, not guest boot proof."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'packages/mi-linux-branding/assets'
THEME = ASSETS / 'plymouth'
OVERLAY = ROOT / 'config/includes.chroot/usr/share/plymouth/themes/mi-linux'
HOOK = ROOT / 'config/hooks/normal/9000-mi-linux-boot-branding.hook.binary'
HASHES = {
    'mi-linux-boot-splash.png': '1a8dcdc53aed6e23beb846778d864b0194059da3f9a7a409b319e987e99dc1c6',
    'mi-linux-shutdown-splash.png': '3fb16709a0a94738f01fa32dce0f6fcd2cbbe6f399c8ccd133a069caed340659',
}


class BootArtworkTests(unittest.TestCase):
    def test_original_hashes_and_dimensions(self):
        for name, expected in HASHES.items():
            self.assertEqual(hashlib.sha256((ASSETS / name).read_bytes()).hexdigest(), expected)
            result = subprocess.check_output(['identify', '-format', '%wx%h', str(ASSETS / name)], text=True)
            self.assertEqual(result, '3440x1440')

    def test_mode_branch_source_contract(self):
        # Inspect the complete literal branch; this is not a Plymouth runtime test.
        script = (THEME / 'mi-linux.script').read_text()
        branch = re.search(r'mode = Plymouth.GetMode\(\);\s*if \(mode == "boot"\) \{\s*source_image = Image\("([^"]+)"\);\s*\} else \{\s*source_image = Image\("([^"]+)"\);\s*\}', script)
        self.assertIsNotNone(branch)
        assert branch is not None
        for mode in ('boot', 'shutdown', 'reboot', 'updates', ''):
            selected = branch.group(1 if mode == 'boot' else 2)
            self.assertEqual(selected, 'mi-linux-boot-splash.png' if mode == 'boot' else 'mi-linux-shutdown-splash.png')
        self.assertEqual(script.count('Image("'), 2)
        self.assertIn('if (height_scale < scale) scale = height_scale;', script)
        self.assertIn('(Window.GetWidth() - splash.GetWidth()) / 2', script)
        self.assertIn('(Window.GetHeight() - splash.GetHeight()) / 2', script)
        self.assertIn('cached_fit_width', script)
        self.assertIn('while (Window.GetWidth(index))', script)
        self.assertLess(script.index('if (width == cached_width'), script.index('splash = scaled_splash_image();'))

    def test_overlay_package_mapping_and_ownership(self):
        install = (ASSETS.parent / 'debian/install').read_text().splitlines()
        for name in ('mi-linux.script', 'mi-linux.plymouth'):
            self.assertEqual((THEME / name).read_bytes(), (OVERLAY / name).read_bytes())
            self.assertIn(f'assets/plymouth/{name} usr/share/plymouth/themes/mi-linux/', install)
        for name in HASHES:
            self.assertEqual((ASSETS / name).read_bytes(), (OVERLAY / name).read_bytes())
            self.assertIn(f'assets/{name} usr/share/plymouth/themes/mi-linux/', install)
        descriptor = (THEME / 'mi-linux.plymouth').read_text()
        self.assertIn('ImageDir=/usr/share/plymouth/themes/mi-linux', descriptor)
        self.assertIn('ScriptFile=/usr/share/plymouth/themes/mi-linux/mi-linux.script', descriptor)
        other = ROOT / 'packages/mi-linux-gnome-theme'
        for p in other.rglob('*'):
            if p.is_file() and p.name in ('install', 'rules'):
                self.assertNotIn('plymouth', p.read_text())
        self.assertTrue((ASSETS.parent / 'debian/changelog').read_text().startswith('mi-linux-branding (0.1.0-9)'))

    def test_native_menu_hook_and_idempotence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'packages/mi-linux-branding/assets'
            source.mkdir(parents=True)
            shutil.copy2(ASSETS / 'mi-linux-boot-splash.png', source)
            (root / 'scripts').mkdir()
            shutil.copy2(ROOT / 'scripts/configure-grub-artwork.py', root / 'scripts')
            grub = root / 'binary/boot/grub'
            isolinux = root / 'binary/isolinux'
            grub.mkdir(parents=True)
            isolinux.mkdir(parents=True)
            (grub / 'live-theme').mkdir()
            (grub / 'live-theme/theme.txt').write_text('desktop-image: \"../splash.png\"\n+ boot_menu { left = 10% }\n')
            (grub / 'config.cfg').write_text('set gfxmode=800x600\n')
            (grub / 'grub.cfg').write_text('menuentry "Live system (amd64)" {\n echo test\n}\n')
            (isolinux / 'isolinux.cfg').write_text('timeout 0\n')
            for _ in range(2):
                subprocess.run(['sh', str(HOOK)], cwd=root, check=True, capture_output=True, timeout=30)
            for target in (grub, isolinux):
                self.assertEqual(hashlib.sha256((target / 'mi-linux-boot-original.png').read_bytes()).hexdigest(), HASHES['mi-linux-boot-splash.png'])
                expected = '3440x1440' if target == grub else '640x480'
                self.assertEqual(subprocess.check_output(['identify', '-format', '%wx%h', str(target / 'splash.png')], text=True), expected)
            cfg = (grub / 'grub.cfg').read_text()
            self.assertEqual(cfg.count('MI Linux Founder Preview boot menu'), 1)
            self.assertIn('set gfxmode=auto', cfg)
            self.assertEqual((grub / 'config.cfg').read_text(), 'set gfxmode=auto\n')
            self.assertIn('desktop-image-scale-method: \"padding\"', (grub / 'live-theme/theme.txt').read_text())
            subprocess.run(['grub-script-check', str(grub / 'grub.cfg')], check=True, timeout=10)
            self.assertIn('timeout 50', (isolinux / 'isolinux.cfg').read_text())

    def test_menu_missing_or_tampered_art_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'binary').mkdir()
            p = subprocess.run(['sh', str(HOOK)], cwd=root, capture_output=True, timeout=10)
            self.assertNotEqual(p.returncode, 0)
            source = root / 'packages/mi-linux-branding/assets'
            source.mkdir(parents=True)
            (source / 'mi-linux-boot-splash.png').write_bytes(b'unapproved')
            p = subprocess.run(['sh', str(HOOK)], cwd=root, capture_output=True, timeout=10)
            self.assertNotEqual(p.returncode, 0)


if __name__ == '__main__':
    unittest.main()
