#!/usr/bin/env python3
"""Conservative whole-device writer. Importable checks never write devices."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys


SAFE_PATH = '/usr/sbin:/usr/bin:/sbin:/bin'
CHUNK = 4 * 1024 * 1024
BLKFLSBUF = 0x1261  # Linux _IO(0x12, 97), operates on the pinned device only.


def run(*args, **kwargs):
    executable = shutil.which(args[0], path=SAFE_PATH)
    if executable is None:
        raise ValueError(f'Required system executable unavailable: {args[0]}')
    return subprocess.run((executable, *args[1:]), check=True, timeout=3600,
                          env=dict(os.environ, PATH=SAFE_PATH), **kwargs)


def digest_fd(fd, size):
    h = hashlib.sha256()
    offset = 0
    while offset < size:
        chunk = os.pread(fd, min(CHUNK, size - offset), offset)
        if not chunk:
            raise ValueError('Unexpected EOF during image/device verification')
        h.update(chunk)
        offset += len(chunk)
    return h.hexdigest()


def digest(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError('Require a regular image')
        return digest_fd(fd, info.st_size)
    finally:
        os.close(fd)


def inode_identity(info):
    return info.st_dev, info.st_ino, info.st_rdev, stat.S_IFMT(info.st_mode)


def image_identity(info):
    return inode_identity(info), info.st_size, info.st_mtime_ns, info.st_ctime_ns


def check_image(image, fd, original, checksum):
    if (image_identity(os.fstat(fd)) != image_identity(original)
            or image_identity(os.stat(image, follow_symlinks=False)) != image_identity(original)
            or digest_fd(fd, original.st_size) != checksum):
        raise ValueError('Source image changed')


def check_target(target, fd, original, identity):
    info = os.fstat(fd)
    if (not stat.S_ISBLK(info.st_mode)
            or inode_identity(info) != inode_identity(original)
            or inode_identity(os.stat(target, follow_symlinks=False)) != inode_identity(original)
            or f'{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}' != identity['maj:min']):
        raise ValueError('Target descriptor/path identity changed')


def write_and_verify(image_fd, target_fd, size, checksum):
    """Never reopen either pathname, including for cache flush and read-back."""
    offset = 0
    while offset < size:
        chunk = os.pread(image_fd, min(CHUNK, size - offset), offset)
        if not chunk:
            raise ValueError('Source image truncated during write')
        written = 0
        while written < len(chunk):
            count = os.pwrite(target_fd, chunk[written:], offset + written)
            if count <= 0:
                raise OSError('Zero-length device write')
            written += count
        offset += len(chunk)
    os.fsync(target_fd)
    # Invalidate the exact device's buffer cache before full-length read-back.
    # Failure is fatal: do not claim verification using an unflushed cache.
    fcntl.ioctl(target_fd, BLKFLSBUF)
    if digest_fd(target_fd, size) != checksum:
        raise ValueError('USB read-back checksum mismatch')


def validate_target(inventory, target, image_size, swaps=()):
    """Fail closed on mounted descendants (including running-system ancestors)."""
    candidates = []
    def walk(nodes):
        for node in nodes:
            if node.get('path') == target:
                candidates.append(node)
            walk(node.get('children', []))
    walk(inventory['blockdevices'])
    if len(candidates) != 1:
        raise ValueError('Target must resolve to exactly one whole disk')
    disk = candidates[0]
    if disk.get('type') != 'disk' or disk.get('rm') not in (True, 1) or disk.get('ro') not in (False, 0):
        raise ValueError('Target must be a writable removable whole disk')
    if image_size <= 0 or int(disk['size']) < image_size:
        raise ValueError('Image is empty or larger than the target')
    def unused(node):
        if 'mountpoints' not in node or any(node['mountpoints'] or []):
            raise ValueError('Target or descendant mounted, or mount state unavailable')
        if node.get('maj:min') in swaps:
            raise ValueError('Target or descendant is active swap')
        for child in node.get('children', []):
            unused(child)
    unused(disk)
    return {k: disk.get(k) for k in ('path', 'maj:min', 'size', 'model', 'serial', 'tran', 'rm', 'ro', 'type')}


def inspect(target, size):
    result = run('lsblk', '--json', '--tree', '--bytes', '--output',
                 'NAME,PATH,TYPE,SIZE,RM,RO,MAJ:MIN,MOUNTPOINTS,MODEL,SERIAL,TRAN',
                 stdout=subprocess.PIPE, text=True)
    swaps = []
    # /proc/swaps includes swapfiles. Mounted backing filesystems are already
    # excluded above; stat block swap paths separately without trusting names.
    for line in Path('/proc/swaps').read_text().splitlines()[1:]:
        source = Path(line.split()[0])
        info = source.stat()
        if stat.S_ISBLK(info.st_mode):
            swaps.append(f'{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}')
    return validate_target(json.loads(result.stdout), target, size, swaps)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print('Usage: write-usb.sh image.iso /dev/disk/by-id/DEVICE', file=sys.stderr)
        return 2
    if os.geteuid() != 0:
        raise ValueError('Run as root after identifying the removable target')
    # Images must not be symlinks; a stable by-id target is resolved once only.
    image = Path(os.path.abspath(argv[0]))
    target = str(Path(argv[1]).resolve(strict=True))
    original_target = os.stat(target, follow_symlinks=False)
    if not stat.S_ISBLK(original_target.st_mode):
        raise ValueError('Require a block-device target')
    image_fd = os.open(image, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        original_image = os.fstat(image_fd)
        if not stat.S_ISREG(original_image.st_mode):
            raise ValueError('Require a regular image')
        size = original_image.st_size
        identity = inspect(target, size)
        # Linux O_EXCL holds an exclusive block-device claim, rejecting mounted
        # or busy devices. No create/truncate flags and no automatic unmount.
        target_fd = os.open(target, os.O_RDWR | os.O_EXCL | os.O_NOFOLLOW
                            | os.O_NONBLOCK | os.O_CLOEXEC)
        try:
            check_target(target, target_fd, original_target, identity)
            checksum = digest_fd(image_fd, size)
            check_image(image, image_fd, original_image, checksum)
            print(json.dumps({'image': str(image), 'sha256': checksum, 'bytes': size, 'target': identity}, indent=2))
            expected = f'ERASE {target} {checksum}'
            print(f'All target filesystems must already be unmounted. Type exactly: {expected}')
            if not sys.stdin.isatty() or input() != expected:
                raise ValueError('Exact interactive target/hash confirmation required')
            if inspect(target, size) != identity:
                raise ValueError('Target identity changed after confirmation')
            check_target(target, target_fd, original_target, identity)
            check_image(image, image_fd, original_image, checksum)
            write_and_verify(image_fd, target_fd, size, checksum)
            if inspect(target, size) != identity:
                raise ValueError('Target identity/mount state changed during write')
            check_target(target, target_fd, original_target, identity)
            check_image(image, image_fd, original_image, checksum)
            print(f'USB read-back verified: {checksum} ({size} bytes). Physical boot not tested.')
            return 0
        finally:
            os.close(target_fd)
    finally:
        os.close(image_fd)


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f'Refusing/unverified USB operation: {error}', file=sys.stderr)
        raise SystemExit(1)