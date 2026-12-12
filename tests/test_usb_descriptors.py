"""Descriptor regressions: actual writes ONLY to temporary regular files.

Only metadata and the block flush ioctl are mocked. No device is opened.
"""
from contextlib import ExitStack
import errno
import hashlib
import importlib.util
import io
import os
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('usb_descriptor_fixture', ROOT / 'scripts/usb_safety.py')
assert spec is not None and spec.loader is not None
usb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(usb)


class USBDescriptorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.image = self.root / 'image.iso'
        self.target = self.root / 'target'
        self.payload = b'fixture image\x00' * 109
        self.image.write_bytes(self.payload)
        self.target.write_bytes(b'X' * 8192)
        self.original_bytes = self.target.read_bytes()
        self.target_inode = self.target.stat().st_ino
        self.checksum = hashlib.sha256(self.payload).hexdigest()
        self.identity = {'path': str(self.target), 'maj:min': '8:16', 'serial': 'fixture', 'size': 8192}
        self.real_open, self.real_stat, self.real_fstat = os.open, os.stat, os.fstat
        self.opens = []
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)

    def metadata(self, info):
        if info.st_ino != self.target_inode:
            return info
        fields = {name: getattr(info, name) for name in dir(info) if name.startswith('st_')}
        fields.update(st_mode=stat.S_IFBLK | 0o600, st_rdev=os.makedev(8, 16))
        return SimpleNamespace(**fields)

    def fake_open(self, path, flags, *args, **kwargs):
        # Hard test boundary: no non-fixture pathname may reach real os.open.
        if not Path(path).is_relative_to(self.root):
            raise AssertionError(f'Attempted non-fixture open: {path}')
        self.opens.append((str(path), flags))
        return self.real_open(path, flags, *args, **kwargs)

    def fixture(self, confirmation=None, inspect=None):
        self.stack.enter_context(mock.patch.object(usb.os, 'open', side_effect=self.fake_open))
        self.stack.enter_context(mock.patch.object(usb.os, 'stat', side_effect=lambda *a, **kw: self.metadata(self.real_stat(*a, **kw))))
        self.stack.enter_context(mock.patch.object(usb.os, 'fstat', side_effect=lambda fd: self.metadata(self.real_fstat(fd))))
        self.stack.enter_context(mock.patch.object(usb.os, 'geteuid', return_value=0))
        self.stack.enter_context(mock.patch.object(usb, 'inspect', side_effect=inspect, return_value=self.identity))
        self.flush = self.stack.enter_context(mock.patch.object(usb.fcntl, 'ioctl', return_value=0))
        self.stack.enter_context(mock.patch.object(usb.sys.stdin, 'isatty', return_value=True))
        self.stack.enter_context(mock.patch('builtins.input', side_effect=confirmation or (lambda: f'ERASE {self.target} {self.checksum}')))
        self.output = self.stack.enter_context(mock.patch('sys.stdout', new_callable=io.StringIO))

    def main(self):
        return usb.main([str(self.image), str(self.target)])

    def no_success(self):
        self.assertNotIn('USB read-back verified:', self.output.getvalue())

    def test_success_pins_descriptors_and_preserves_target_tail(self):
        self.fixture()
        self.assertEqual(self.main(), 0)
        self.assertEqual(self.target.read_bytes(), self.payload + self.original_bytes[len(self.payload):])
        self.assertIn('USB read-back verified:', self.output.getvalue())
        self.assertEqual(len(self.opens), 2)
        target_flags = self.opens[1][1]
        for flag in (os.O_EXCL, os.O_NOFOLLOW, os.O_CLOEXEC):
            self.assertTrue(target_flags & flag)
        self.assertFalse(target_flags & (os.O_CREAT | os.O_TRUNC))
        self.assertEqual(self.flush.call_args.args[1], usb.BLKFLSBUF)

    def test_no_exact_confirmation_never_writes(self):
        self.fixture(confirmation=lambda: 'yes')
        with self.assertRaisesRegex(ValueError, 'interactive'):
            self.main()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)
        self.flush.assert_not_called()
        self.no_success()

    def test_noninteractive_confirmation_never_writes(self):
        self.fixture()
        with mock.patch.object(usb.sys.stdin, 'isatty', return_value=False), mock.patch('builtins.input') as prompt:
            with self.assertRaisesRegex(ValueError, 'interactive'):
                self.main()
            prompt.assert_not_called()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)

    def test_replacement_at_confirmation_aborts_before_write(self):
        def confirm():
            self.target.rename(self.root / 'old-target')
            self.target.write_bytes(b'replacement')
            return f'ERASE {self.target} {self.checksum}'
        self.fixture(confirmation=confirm)
        with self.assertRaisesRegex(ValueError, 'identity changed'):
            self.main()
        self.assertEqual(self.target.read_bytes(), b'replacement')
        self.assertEqual((self.root / 'old-target').read_bytes(), self.original_bytes)
        self.no_success()

    def test_replacement_after_last_check_cannot_retarget_write_or_readback(self):
        real_write = usb.write_and_verify
        def race(image_fd, target_fd, size, checksum):
            self.target.rename(self.root / 'pinned-target')
            self.target.write_bytes(b'UNTOUCHED replacement')
            # The helper must write AND verify through the old fd. Reopening
            # the replacement for read-back would fail the helper checksum.
            real_write(image_fd, target_fd, size, checksum)
        self.fixture()
        with mock.patch.object(usb, 'write_and_verify', side_effect=race):
            with self.assertRaisesRegex(ValueError, 'identity changed'):
                self.main()
        self.assertEqual(self.target.read_bytes(), b'UNTOUCHED replacement')
        self.assertEqual((self.root / 'pinned-target').read_bytes()[:len(self.payload)], self.payload)
        self.no_success()

    def test_image_inode_replacement_same_bytes_aborts(self):
        def confirm():
            self.image.rename(self.root / 'old-image')
            self.image.write_bytes(self.payload)
            return f'ERASE {self.target} {self.checksum}'
        self.fixture(confirmation=confirm)
        with self.assertRaisesRegex(ValueError, 'Source image changed'):
            self.main()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)

    def test_image_inplace_mutation_same_size_aborts(self):
        def confirm():
            self.image.write_bytes(b'Z' * len(self.payload))
            return f'ERASE {self.target} {self.checksum}'
        self.fixture(confirmation=confirm)
        with self.assertRaisesRegex(ValueError, 'Source image changed'):
            self.main()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)

    def test_postwrite_image_mutation_never_claims_success(self):
        real_write = usb.write_and_verify
        def change(*args):
            real_write(*args)
            self.image.write_bytes(b'Z' * len(self.payload))
        self.fixture()
        with mock.patch.object(usb, 'write_and_verify', side_effect=change):
            with self.assertRaisesRegex(ValueError, 'Source image changed'):
                self.main()
        self.no_success()

    def test_postwrite_inventory_check_mandatory(self):
        self.fixture(inspect=[self.identity, self.identity, dict(self.identity, serial='new')])
        with self.assertRaisesRegex(ValueError, 'during write'):
            self.main()
        self.flush.assert_called_once()
        self.no_success()

    def test_image_symlink_rejected(self):
        other = self.root / 'real.iso'
        self.image.rename(other)
        self.image.symlink_to(other)
        self.fixture()
        with self.assertRaises(OSError):
            self.main()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)

    def test_fifo_image_rejected_without_blocking(self):
        self.image.unlink()
        os.mkfifo(self.image)
        self.fixture()
        with self.assertRaisesRegex(ValueError, 'regular image'):
            self.main()
        self.assertEqual(len(self.opens), 1)

    def test_regular_or_special_target_rejected_without_open(self):
        for special in (False, True):
            with self.subTest(fifo=special):
                self.target.unlink()
                if special:
                    os.mkfifo(self.target)
                else:
                    self.target.write_bytes(b'ordinary file')
                with mock.patch.object(usb.os, 'geteuid', return_value=0), mock.patch.object(usb.os, 'open') as opened:
                    with self.assertRaisesRegex(ValueError, 'block-device'):
                        self.main()
                    opened.assert_not_called()

    def test_target_symlink_swap_at_open_fails_closed(self):
        self.fixture()
        def race(path, flags, *args, **kwargs):
            if str(path) == str(self.target):
                self.target.rename(self.root / 'old-target')
                self.target.symlink_to(self.image)
            return self.fake_open(path, flags, *args, **kwargs)
        with mock.patch.object(usb.os, 'open', side_effect=race):
            with self.assertRaises(OSError):
                self.main()
        self.assertEqual(self.image.read_bytes(), self.payload)

    def test_busy_exclusive_open_aborts(self):
        self.fixture()
        def busy(path, flags, *args, **kwargs):
            if str(path) == str(self.target):
                raise OSError(errno.EBUSY, 'fixture mounted')
            return self.fake_open(path, flags, *args, **kwargs)
        with mock.patch.object(usb.os, 'open', side_effect=busy):
            with self.assertRaises(OSError):
                self.main()
        self.no_success()

    def test_major_minor_mismatch_aborts(self):
        self.fixture()
        self.identity['maj:min'] = '8:32'
        with self.assertRaisesRegex(ValueError, 'identity changed'):
            self.main()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)

    def test_write_flush_and_readback_errors_never_claim_success(self):
        self.fixture()
        cases = [('pwrite', OSError('fixture write failure')), ('fsync', OSError('fixture sync failure')),
                 ('pwrite', 0)]
        for name, result in cases:
            with self.subTest(operation=name, result=str(result)):
                failure = (mock.patch.object(usb.os, name, side_effect=result)
                           if isinstance(result, Exception)
                           else mock.patch.object(usb.os, name, return_value=result))
                with failure:
                    with self.assertRaises(OSError):
                        self.main()
                self.no_success()
        self.flush.side_effect = OSError('fixture flush failure')
        with self.assertRaises(OSError):
            self.main()
        self.no_success()
        self.flush.side_effect = lambda fd, request: os.pwrite(fd, b'!', 0)
        with self.assertRaisesRegex(ValueError, 'read-back checksum mismatch'):
            self.main()
        self.no_success()

    def test_partial_writes_are_completed(self):
        self.fixture()
        real_write = os.pwrite
        with mock.patch.object(usb.os, 'pwrite', side_effect=lambda fd, data, offset: real_write(fd, data[:13], offset)):
            self.assertEqual(self.main(), 0)
        self.assertEqual(self.target.read_bytes()[:len(self.payload)], self.payload)

    def test_source_path_swap_during_write_does_not_reopen_image(self):
        real_write = usb.write_and_verify
        def race(image_fd, target_fd, size, checksum):
            self.image.rename(self.root / 'pinned-image')
            self.image.write_bytes(b'Z' * len(self.payload))
            real_write(image_fd, target_fd, size, checksum)
        self.fixture()
        with mock.patch.object(usb, 'write_and_verify', side_effect=race):
            with self.assertRaisesRegex(ValueError, 'Source image changed'):
                self.main()
        self.assertEqual(self.target.read_bytes()[:len(self.payload)], self.payload)
        self.no_success()

    def test_inventory_change_after_confirmation_never_writes(self):
        self.fixture(inspect=[self.identity, dict(self.identity, serial='new')])
        with self.assertRaisesRegex(ValueError, 'after confirmation'):
            self.main()
        self.assertEqual(self.target.read_bytes(), self.original_bytes)
        self.flush.assert_not_called()

    def test_target_inode_swap_between_stat_and_open_never_writes(self):
        self.fixture()
        def race(path, flags, *args, **kwargs):
            if str(path) == str(self.target):
                self.target.rename(self.root / 'old-target')
                self.target.write_bytes(b'UNTOUCHED replacement')
            return self.fake_open(path, flags, *args, **kwargs)
        with mock.patch.object(usb.os, 'open', side_effect=race):
            with self.assertRaisesRegex(ValueError, 'identity changed'):
                self.main()
        self.assertEqual(self.target.read_bytes(), b'UNTOUCHED replacement')
        self.no_success()

    def test_nonroot_aborts_before_any_open(self):
        with mock.patch.object(usb.os, 'geteuid', return_value=1000), mock.patch.object(usb.os, 'open') as opened:
            with self.assertRaisesRegex(ValueError, 'root'):
                self.main()
            opened.assert_not_called()

    def test_system_executable_ignores_inherited_path(self):
        with mock.patch.dict(os.environ, PATH=str(self.root)), \
             mock.patch.object(usb.shutil, 'which', return_value='/usr/bin/lsblk') as which, \
             mock.patch.object(usb.subprocess, 'run') as run:
            usb.run('lsblk', '--json')
        which.assert_called_once_with('lsblk', path=usb.SAFE_PATH)
        self.assertEqual(run.call_args.args[0], ('/usr/bin/lsblk', '--json'))
        self.assertEqual(run.call_args.kwargs['env']['PATH'], usb.SAFE_PATH)


if __name__ == '__main__':
    unittest.main()
