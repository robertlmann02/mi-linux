"""MI Settings support layer. Standard library only; diagnostics never mutate."""
import json
import math
import os
from pathlib import Path
import platform
import pwd
import re
import shutil
import selectors
import time
import subprocess
from datetime import datetime, timezone

SAFE_PATH = '/usr/sbin:/usr/bin:/sbin:/bin'

CATEGORIES = ('Appearance', 'Background', 'Taskbar', 'Sound', 'Network', 'Bluetooth',
              'Displays', 'Accounts', 'Updates', 'Drivers', 'Recovery', 'About')
INTERFACE = 'org.gnome.desktop.interface'
BACKGROUND = 'org.gnome.desktop.background'
PANEL = 'org.gnome.shell.extensions.dash-to-panel'
SETTING_KEYS = {INTERFACE: ('color-scheme', 'gtk-theme', 'icon-theme'),
                BACKGROUND: ('picture-uri', 'picture-uri-dark', 'picture-options'),
                PANEL: ('panel-size', 'panel-position')}


def _run_bounded(argv, timeout):
    """Drain both pipes in fixed chunks; limits bound memory, not just rendering."""
    chunks = {'stdout': bytearray(), 'stderr': bytearray()}
    limits = {'stdout': 24000, 'stderr': 4000}
    truncated = False
    env = {**os.environ, 'LC_ALL': 'C', 'PATH': SAFE_PATH}
    env.pop('APT_CONFIG', None)
    with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          stdin=subprocess.DEVNULL, env=env) as proc:
        assert proc.stdout is not None and proc.stderr is not None
        started = time.monotonic()
        with selectors.DefaultSelector() as selector:
            for name, stream in (('stdout', proc.stdout), ('stderr', proc.stderr)):
                os.set_blocking(stream.fileno(), False)
                selector.register(stream, selectors.EVENT_READ, name)
            while selector.get_map() or proc.poll() is None:
                if time.monotonic() - started > timeout:
                    proc.kill()
                    proc.wait()
                    raise subprocess.TimeoutExpired(argv, timeout)
                for key, _ in selector.select(0.1):
                    try:
                        data = os.read(key.fd, 8192)
                    except BlockingIOError:
                        continue
                    if not data:
                        selector.unregister(key.fileobj)
                        continue
                    room = limits[key.data] - len(chunks[key.data])
                    chunks[key.data].extend(data[:room])
                    truncated = truncated or len(data) > room
        rc = proc.wait()
    return subprocess.CompletedProcess(argv, rc,
        chunks['stdout'].decode('utf-8', errors='replace'),
        chunks['stderr'].decode('utf-8', errors='replace')), truncated


def command(argv, timeout=4):
    """Bounded, shell-free observation; preserve errors, never invent success."""
    executable = shutil.which(argv[0], path=SAFE_PATH)
    if not executable:
        return {'available': False, 'ok': False, 'error': 'Command not installed', 'command': argv}
    try:
        result, truncated = _run_bounded([executable, *argv[1:]], timeout)
        return {'available': True, 'ok': result.returncode == 0, 'command': argv,
                'returncode': result.returncode, 'stdout': result.stdout.strip(),
                'stderr': result.stderr.strip(), 'truncated': truncated}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'available': True, 'ok': False, 'command': argv, 'error': str(exc)}


def read_text(path):
    try:
        with Path(path).open(encoding='utf-8') as stream:
            text = stream.read(24001)
        return {'ok': True, 'text': text[:24000], 'truncated': len(text) > 24000}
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
                     'tools': {t: bool(shutil.which(t, path=SAFE_PATH)) for t in ('timeshift', 'snapper', 'btrfs')},
                     'note': 'Tool presence is not proof of a configured recovery point. Snapshot listing, creation, rollback and desktop reset are not implemented.'}}


def volume_observation():
    if shutil.which('wpctl', path=SAFE_PATH):
        return command(['wpctl', 'get-volume', '@DEFAULT_AUDIO_SINK@'])
    return command(['pactl', 'get-sink-volume', '@DEFAULT_SINK@'])


def volume_percent(observation):
    if not observation.get('ok'):
        return None
    text = observation.get('stdout', '')
    if observation.get('command', [''])[0] == 'wpctl':
        match = re.search(r'Volume:\s*(\d+(?:\.\d+)?)(?=\s|$)', text)
        if not match:
            return None
        value = float(match[1])
        return round(min(1.0, value) * 100) if math.isfinite(value) else None
    match = re.search(r'(\d+)%', text)
    return min(100, int(match[1])) if match and len(match[1]) <= 9 else None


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
    actual = volume_observation()
    if not actual.get('ok') or volume_percent(actual) is None:
        raise RuntimeError('Volume change was requested, but could not be verified: ' + render(actual))
    return actual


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


def _summary_text(value, fallback='not observed', limit=160):
    """Bound work before normalization; never stringify nested diagnostic data."""
    if not isinstance(value, str) or not value:
        return fallback
    text = ' '.join(value[:limit].split())
    return text + ('…' if len(value) > limit else '') if text else fallback


def _summary_report(value, collected):
    if not isinstance(value, dict):
        return 'Not observed.'
    if value.get('ok') is not True or value.get('available') is False:
        detail = next((_summary_text(value.get(key), '') for key in ('error', 'stderr', 'stdout')
                       if isinstance(value.get(key), str) and value[key][:160].strip()), '')
        code = value.get('returncode')
        status = f' (exit {code})' if type(code) is int and code.bit_length() <= 32 else ''
        return 'Unavailable' + status + ': ' + (detail or 'No status could be read.')
    result = collected if _summary_text(value.get('stdout'), '') else 'Completed with no output reported.'
    return result + (' The report is truncated.' if value.get('truncated') is True else '')


def observation_summary(key, value):
    """Concise GUI-only descriptions. No probes, recursive traversal or mutations.

    Raw observations and render()/--diagnose retain their existing contracts.
    Only known shallow fields are read; unknown/nested values are not expanded.
    """
    data = value if isinstance(value, dict) else {}
    if data.get('ok') is False or data.get('available') is False:
        return _summary_report(data, '')
    if key == 'recovery':
        tools = data.get('tools') if isinstance(data.get('tools'), dict) else {}
        found = [name + ': ' + ('found' if tools.get(tool) is True else
                 'not found' if tools.get(tool) is False else 'not observed')
                 for tool, name in (('timeshift', 'Timeshift'), ('snapper', 'Snapper'), ('btrfs', 'Btrfs'))]
        lines = ['Recovery points: not verified by this page.', '; '.join(found) + '.',
                 'Storage information: ' + _summary_report(data.get('filesystems'), 'Filesystem report collected.'),
                 'Finding a tool does not establish a usable recovery point.']
    elif key == 'updates':
        restart = ('present' if data.get('reboot_required') is True else
                   'not present' if data.get('reboot_required') is False else 'not observed')
        lines = ['Package listing (cached; may be out of date): ' + _summary_report(
                     data.get('cached_upgrades'), 'Listing collected.'),
                 'System restart request: ' + restart + '.',
                 'Automatic security service: ' + _summary_report(data.get('automatic_security_service'),
                     'Reported state: ' + _summary_text((data.get('automatic_security_service') or {}).get('stdout'))
                     if isinstance(data.get('automatic_security_service'), dict) else 'State read.'),
                 'Automatic update settings: ' + _summary_report(data.get('automatic_updates_config'), 'Local settings read.'),
                 'Service or configuration presence does not prove updates are being delivered.']
        cache = data.get('cache')
        if isinstance(cache, dict) and cache.get('ok') is False:
            lines.insert(1, 'Package cache: ' + _summary_report(cache, ''))
    elif key == 'accounts':
        uid = data.get('uid')
        identity = _summary_text(data.get('username'))
        display = _summary_text(data.get('display_name'), '')
        lines = ['Current account: ' + identity + (' — ' + display if display else '') + '.',
                 'User ID: ' + (str(uid) if type(uid) is int and uid.bit_length() <= 64 else 'not observed') + '.']
    elif key == 'system':
        release = data.get('os_release')
        os_name = 'name not reported'
        if isinstance(release, dict) and release.get('ok') is True:
            text = release.get('text')
            if isinstance(text, str):
                for line in text[:24000].splitlines():
                    if line.startswith('PRETTY_NAME='):
                        os_name = _summary_text(line[12:].strip('\"\''))
                        break
        elif isinstance(release, dict):
            os_name = _summary_report(release, '')
        lines = ['Operating system: ' + os_name, 'Kernel: ' + _summary_text(data.get('kernel')),
                 'Architecture: ' + _summary_text(data.get('architecture'))]
    else:
        descriptions = {'network': 'Device status report collected.',
                        'bluetooth': 'Radio block report collected; pairing status is not checked here.',
                        'displays': 'Display information read from this desktop session.',
                        'drivers': 'PCI device and driver report collected; compatibility has not been assessed.',
                        'sound': 'Output volume report collected.'}
        if key not in descriptions:
            return 'Local observation available in Technical details.' if value is not None else 'Not observed.'
        lines = [_summary_report(data, descriptions[key])]
        if key == 'sound' and data.get('ok') is True:
            raw = data.get('stdout')
            text = raw[:24000] if isinstance(raw, str) else ''
            command = data.get('command')
            probe = {'ok': True, 'stdout': text,
                     'command': command[:1] if isinstance(command, list) and command else ['']}
            percent = volume_percent(probe)
            high = re.search(r'Volume:\s*(\d+(?:\.\d+)?)(?=\s|$)', text)
            pulse = re.search(r'(\d+)%', text)
            above = (high and float(high[1]) > 1) or (pulse and len(pulse[1]) <= 9 and int(pulse[1]) > 100)
            if above:
                lines[0] = 'Reported output volume is above 100%; see Technical details for its value.'
            elif percent is not None:
                lines[0] = f'Output volume: {percent}%.' + (' Output is muted.' if '[MUTED]' in text else '')
            if data.get('truncated') is True and 'truncated' not in lines[0]:
                lines.append('The report is truncated.')
    return '\n'.join(lines)[:1200]


def render(value):
    if isinstance(value, dict) and 'command' in value:
        if not value.get('ok'):
            return 'Unavailable: ' + (value.get('error') or value.get('stderr') or f"exit {value.get('returncode')}")
        text = value.get('stdout') or '(No output)'
        return text + ('\n[Output truncated]' if value.get('truncated') else '')
    return json.dumps(value, indent=2, ensure_ascii=False)