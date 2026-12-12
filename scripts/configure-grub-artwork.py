#!/usr/bin/python3
"""Keep the original boot artwork proportional at GRUB's selected output size."""
from pathlib import Path
import re
import sys


def configure(grub):
    theme = grub / 'live-theme/theme.txt'
    if not theme.is_file():
        raise ValueError('existing live GRUB theme is required')
    properties = {
        'desktop-image': '"../splash.png"',
        'desktop-image-scale-method': '"padding"',
        'desktop-image-h-align': '"center"',
        'desktop-image-v-align': '"center"',
        'desktop-color': '"#031224"',
    }
    lines = [line for line in theme.read_text().splitlines()
             if line.split(':', 1)[0].strip() not in properties]
    theme.write_text(''.join(f'{key}: {value}\n' for key, value in properties.items())
                     + '\n'.join(lines) + '\n')
    for name in ('grub.cfg', 'config.cfg'):
        path = grub / name
        if not path.is_file():
            continue
        text = re.sub(r'(?m)^(\s*)set gfxmode=.*$', r'\1set gfxmode=auto', path.read_text())
        text = re.sub(r'(?m)^background_image /boot/grub/splash.png$',
                      'set theme=/boot/grub/live-theme/theme.txt', text)
        path.write_text(text)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: configure-grub-artwork.py GRUB_DIRECTORY')
    configure(Path(sys.argv[1]))
