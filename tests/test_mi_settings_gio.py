"""Optional real Gio schema/backend check in an isolated memory subprocess."""
from pathlib import Path
import os
import subprocess
import sys
import unittest


class GioMemoryIntegrationTests(unittest.TestCase):
    def test_real_gio_variant_write_readback_and_smoke_block_in_memory(self):
        source = Path(__file__).resolve().parents[1] / 'src/mi-desktop-settings'
        probe = r'''
import sys
try:
    from gi.repository import Gio, GLib
except ImportError:
    raise SystemExit(77)
sys.path.insert(0, sys.argv[1])
from mi_settings_core import guarded_write
source = Gio.SettingsSchemaSource.get_default()
schema = source.lookup('org.gnome.desktop.interface', True) if source else None
if schema is None or not schema.has_key('color-scheme'):
    raise SystemExit(77)
s = Gio.Settings.new_full(schema, None, None)
assert s.is_writable('color-scheme')
value = GLib.Variant('s', 'prefer-dark')
assert guarded_write(s, 'color-scheme', value).unpack() == 'prefer-dark'
try:
    guarded_write(s, 'color-scheme', GLib.Variant('s', 'default'), smoke=True)
except PermissionError:
    pass
else:
    raise AssertionError('smoke gate allowed mutation')
assert s.get_string('color-scheme') == 'prefer-dark'
print('Real Gio memory backend: read/write/readback and smoke mutation block passed')
'''
        result = subprocess.run([sys.executable, '-c', probe, str(source)],
                                env={**os.environ, 'GSETTINGS_BACKEND': 'memory'},
                                capture_output=True, text=True, timeout=15)
        if result.returncode == 77:
            self.skipTest('Gio or org.gnome.desktop.interface schema not installed')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('smoke mutation block passed', result.stdout)


if __name__ == '__main__':
    unittest.main()
