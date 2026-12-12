#!/usr/bin/env python3
"""Detection-only scanning; never move/delete files from attacker-owned trees."""
import datetime as dt
import os
from pathlib import Path
import pwd
import stat
import subprocess
import sys
import uuid


def private_log_directory(root, owner=0):
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for index, component in enumerate(('var', 'log', 'mi-linux-security')):
            try:
                os.mkdir(component, mode=0o700, dir_fd=fd)
            except FileExistsError:
                pass
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            info = os.fstat(child)
            final = index == 2
            if info.st_uid != owner or info.st_mode & 0o022 or (final and stat.S_IMODE(info.st_mode) != 0o700):
                os.close(child)
                raise ValueError('Unsafe log ownership/permissions; not modifying existing paths')
            os.close(fd); fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def scan(mode, root=Path('/'), *, runner=subprocess.run, owner=0):
    if mode not in ('quick', 'full', 'rootkit'):
        raise ValueError('Usage: mi-linux-security-scan {quick|full|rootkit}')
    root = Path(root)
    directory = private_log_directory(root, owner)
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    name = f'{mode}-{stamp}-{uuid.uuid4().hex}.log'
    path = root / 'var/log/mi-linux-security' / name
    try:
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
    finally:
        os.close(directory)
    with os.fdopen(fd, 'wb', buffering=0) as log:
        log.write(b'Detection-only: alerts do not quarantine/delete files. Inaccessible paths and command failures are not clean-scan results.\n')
        options = {'stdin': subprocess.DEVNULL, 'stdout': log, 'stderr': subprocess.STDOUT,
                   'cwd': '/', 'env': {'PATH': '/usr/sbin:/usr/bin:/sbin:/bin', 'HOME': '/nonexistent', 'LC_ALL': 'C'},
                   'check': False, 'timeout': 21600 if mode == 'full' else 3600}
        try:
            if mode == 'rootkit':
                statuses = []
                for command in (['/usr/bin/rkhunter', '--check', '--sk', '--nocolors'], ['/usr/sbin/chkrootkit']):
                    log.write(('Command: ' + ' '.join(command) + '\n').encode())
                    result = runner(command, **options)
                    statuses.append(result.returncode)
                status = 2 if any(code not in (0, 1) for code in statuses) else max(statuses)
            else:
                account = pwd.getpwnam('clamav')
                if account.pw_uid == 0 or account.pw_gid == 0:
                    raise ValueError('Refusing root scanner account')
                options.update(user=account.pw_uid, group=account.pw_gid, extra_groups=[])
                if mode == 'quick':
                    candidates = [p for pattern in ('home/*/Downloads', 'home/*/Desktop', 'home/*/Documents') for p in root.glob(pattern)]
                    candidates += [root / 'media', root / 'run/media']
                else:
                    candidates = [root / rel for rel in ('home', 'media', 'run/media', 'mnt')]
                targets = [str(p) for p in candidates if p.is_dir() and not p.is_symlink()]
                if not targets:
                    raise ValueError('No eligible scan directories; no clean-scan claim')
                command = ['/usr/bin/nice', '-n', '15', '/usr/bin/ionice', '-c3', '/usr/bin/clamscan',
                           '--infected', '--recursive=yes', '--cross-fs=no', '--follow-dir-symlinks=0', '--follow-file-symlinks=0']
                if mode == 'full':
                    command += ['--exclude-dir=^/home/[^/]+/.cache', '--exclude-dir=^/home/[^/]+/.steam', '--exclude-dir=^/home/[^/]+/.local/share/Steam']
                result = runner(command + ['--', *targets], **options)
                status = result.returncode if result.returncode in (0, 1) else 2
        except (OSError, KeyError, ValueError, subprocess.SubprocessError) as error:
            log.write(f'Scan incomplete: {error}\n'.encode('utf-8', 'replace'))
            status = 2
        log.write(f'Exit status: {status} (0=no alerts reported, 1=alerts/warnings, 2=incomplete/error)\n'.encode())
    return status, path


def main():
    if len(sys.argv) > 2:
        raise ValueError('Usage: mi-linux-security-scan {quick|full|rootkit}')
    if os.geteuid() != 0:
        raise ValueError('Root wrapper is required for protected logs and rootkit checks; ClamAV runs unprivileged')
    status, log = scan(sys.argv[1] if len(sys.argv) == 2 else 'quick')
    print(log)
    return status


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2)
