"""MI Settings support layer. Standard library only; diagnostics never mutate."""
import json
import math
import os
from pathlib import Path
import platform
import pwd
import re
import shutil
import subprocess
from datetime import datetime, timezone

CATEGORIES = ('Appearance', 'Background', 'Taskbar', 'Sound', 'Network', 'Bluetooth',
              'Displays', 'Accounts', 'Updates', 'Drivers', 'Recovery', 'About')
INTERFACE = 'org.gnome.desktop.interface'
BACKGROUND = 'org.gnome.desktop.background'
PANEL = 'org.gnome.shell.extensions.dash-to-panel'
SETTING_KEYS = {INTERFACE: ('color-scheme', 'gtk-theme', 'icon-theme'),
                BACKGROUND: ('picture-uri', 'picture-uri-dark', 'picture-options'),
                PANEL: ('panel-size', 'panel-position')}


def command(argv, timeout=4):
    """Bounded, shell-free observation; preserve errors, never invent success."""
    if not shutil.which(argv[0]):
        return {'available': False, 'ok': False, 'error': 'Command not installed', 'command': argv}
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                                env={**os.environ, 'LC_ALL': 'C'})
        return {'available': True, 'ok': result.returncode == 0, 'command': argv,
                'returncode': result.returncode, 'stdout': result.stdout[:24000].strip(),
                'stderr': result.stderr[:4000].strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'available': True, 'ok': False, 'command': argv, 'error': str(exc)}


def read_text(path):
    try:
        return {'ok': True, 'text': Path(path).read_text()[:24000]}
    except (OSError, UnicodeError) as exc:
        return {'ok': False, 'error': str(exc)}


def setting_observations():
    result = {}
    for schema, keys in SETTING_KEYS.items():
        for key in keys:
            result[f'{schema}/{key}'] = {
                'value': command(['gsettings', 'get', schema, key]),
                'writable': command(['gsettings', 'writable', schema, key])}
    return result


def diagnose():
    """Real local observations only. No refresh/install/reset, network requests or GI."""
    account = pwd.getpwuid(os.getuid())
    apt_lists = Path('/var/lib/apt/lists')
    try:
        indexes = [p.stat().st_mtime for p in apt_lists.glob('*InRelease')]
        cache = {'ok': True, 'inrelease_files': len(indexes),
                 'newest_inrelease_mtime': max(indexes) if indexes else None}
    except OSError as exc:
        cache = {'ok': False, 'error': str(exc)}
    return {
        'format_version': 1, 'observed_at': datetime.now(timezone.utc).isoformat(),
        'scope': 'Local read-only observations; cached apt data may be stale. Contains local account/device information.',
        'system': {'kernel': platform.release(), 'architecture': platform.machine(), 'os_release': read_text('/etc/os-release')},
        'settings': setting_observations(),
        'network': command(['nmcli', '-t', '-f', 'DEVICE,TYPE,STATE', 'device', 'status']),
        'bluetooth': command(['rfkill', '--json']),
        'displays': command(['gdbus', 'call', '--session', '--dest', 'org.gnome.Mutter.DisplayConfig',
                             '--object-path', '/org/gnome/Mutter/DisplayConfig', '--method', 'org.gnome.Mutter.DisplayConfig.GetCurrentState']),
        'sound': volume_observation(),
        'accounts': {'uid': account.pw_uid, 'username': account.pw_name,
                     'display_name': account.pw_gecos.split(',')[0]},
        'updates': {'cached_upgrades': command(['apt', 'list', '--upgradable']),
                    'cache': cache, 'reboot_required': Path('/run/reboot-required').exists(),
                    'automatic_security_service': command(['systemctl', 'is-enabled', 'unattended-upgrades.service']),
                    'automatic_updates_config': command(['apt-config', 'shell',
                        'UpdatePackageLists', 'APT::Periodic::Update-Package-Lists',
                        'UnattendedUpgrade', 'APT::Periodic::Unattended-Upgrade',
                        'AutomaticReboot', 'Unattended-Upgrade::Automatic-Reboot'])},
        'drivers': command(['lspci', '-nnk']),
        'recovery': {'filesystems': command(['lsblk', '--json', '-o', 'NAME,FSTYPE,MOUNTPOINTS']),
                     'tools': {t: bool(shutil.which(t)) for t in ('timeshift', 'snapper', 'btrfs')},
                     'note': 'Tool presence is not proof of a configured recovery point. Snapshot listing, creation, rollback and desktop reset are not implemented.'}}


def volume_observation():
    if shutil.which('wpctl'):
        return command(['wpctl', 'get-volume', '@DEFAULT_AUDIO_SINK@'])
    return command(['pactl', 'get-sink-volume', '@DEFAULT_SINK@'])


def volume_percent(observation):
    if not observation.get('ok'):
        return None
    text = observation.get('stdout', '')
    if observation.get('command', [''])[0] == 'wpctl':
        match = re.search(r'Volume:\s*([0-9.]+)', text)
        return min(100, round(float(match[1]) * 100)) if match else None
    match = re.search(r'(\d+)%', text)
    return min(100, int(match[1])) if match else None


def set_volume(percent, *, smoke=False):
    if smoke:
        raise PermissionError('Smoke test prohibits all mutations')
    if isinstance(percent, bool) or not isinstance(percent, (float, int)) or not math.isfinite(percent) or not 0 <= percent <= 100:
        raise ValueError('Volume must be between 0 and 100')
    # Re-observe server availability immediately before mutation; no elevated helper.
    observation = volume_observation()
    if not observation.get('ok'):
        raise RuntimeError('Audio service unavailable: ' + render(observation))
    tool = observation['command'][0]
    argv = ([tool, 'set-volume', '@DEFAULT_AUDIO_SINK@', f'{percent / 100:.2f}']
            if tool == 'wpctl' else [tool, 'set-sink-volume', '@DEFAULT_SINK@', f'{percent:.0f}%'])
    result = command(argv)
    if not result.get('ok'):
        raise RuntimeError(render(result))
    return volume_observation()


def guarded_write(settings, key, value, *, smoke=False):
    """Single write gate: check policy again on EVERY invocation, then validate."""
    if smoke:
        raise PermissionError('Smoke test prohibits all mutations')
    if not settings.is_writable(key):
        raise PermissionError('Locked by administrator / MI Desktop policy. Locks are preserved.')
    if not settings.range_check(key, value):
        raise ValueError('Value is outside the installed schema range')
    # Check again immediately before the call; backend still enforces races.
    if not settings.is_writable(key) or not settings.set_value(key, value):
        raise PermissionError('Setting could not be written; policy may have changed')
    return settings.get_value(key)


def render(value):
    if isinstance(value, dict) and 'command' in value:
        if not value.get('ok'):
            return 'Unavailable: ' + (value.get('error') or value.get('stderr') or f"exit {value.get('returncode')}")
        return value.get('stdout') or '(No output)'
    return json.dumps(value, indent=2, ensure_ascii=False)
