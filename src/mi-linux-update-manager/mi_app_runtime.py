"""Shell-free, bounded command execution for Mann Industries applications.

Only read-only children may be terminated on timeout. Package operations retain
APT/dpkg's own locks and are never killed, including when a window is closed.
"""
import os
import selectors
import shutil
import subprocess
import threading
import time

OUTPUT_LIMIT = 128 * 1024
SAFE_PATH = '/usr/sbin:/usr/bin:/sbin:/bin'
APT_OPTIONS = ['-o', 'DPkg::Lock::Timeout=180', '-o', 'Acquire::Retries=1',
               '-o', 'Acquire::http::Timeout=30', '-o', 'Acquire::https::Timeout=30']
APT_UPDATE = ['/usr/bin/apt-get', *APT_OPTIONS, '-o', 'APT::Update::Error-Mode=any', 'update']
APT_LIST = ['/usr/bin/apt', 'list', '--upgradable']
APT_UPGRADE = ['/usr/bin/apt-get', *APT_OPTIONS, '-o', 'Dpkg::Options::=--force-confdef',
               '-o', 'Dpkg::Options::=--force-confold', '-y', '--with-new-pkgs', '--no-remove', 'upgrade']

APT_APPS = {
    'Gaming': [('Steam', ['steam-installer', 'steam-devices']), ('Lutris', ['lutris']),
               ('GameMode + MangoHud', ['gamemode', 'mangohud']), ('OBS Studio', ['obs-studio'])],
    'Windows Apps': [('Bottles', ['bottles']), ('Wine + Winetricks', ['wine', 'winetricks']),
                     ('PlayOnLinux', ['playonlinux'])],
    'Creative Tools': [('GIMP', ['gimp']), ('Inkscape', ['inkscape']), ('Krita', ['krita']),
                       ('Blender', ['blender']), ('Kdenlive', ['kdenlive']), ('Audacity', ['audacity'])],
    'Developer Tools': [('Git', ['git']), ('Podman', ['podman']),
                        ('Docker tools', ['docker.io', 'docker-compose-plugin']),
                        ('Python tooling', ['python3-venv', 'pipx']), ('Node.js tooling', ['nodejs', 'npm'])],
    'Android Apps / Waydroid': [('Waydroid', ['waydroid'])],
}
NVIDIA_PACKAGES = ['nvidia-driver', 'nvidia-settings', 'firmware-misc-nonfree']
APP_PACKAGES = {label: tuple(packages) for apps in APT_APPS.values() for label, packages in apps}
APP_PACKAGES['NVIDIA Driver'] = tuple(NVIDIA_PACKAGES)


def install_plan(label):
    """The CLI accepts a catalog label, never arbitrary packages or options."""
    if label not in APP_PACKAGES:
        raise ValueError('This application is not in the supported catalog.')
    return [APT_UPDATE, ['/usr/bin/apt-get', *APT_OPTIONS, '-y', '--no-remove',
                         'install', *APP_PACKAGES[label]]]


def command_environment():
    """Keep desktop authentication context, not executable-loader/APT overrides."""
    allowed = ('DISPLAY', 'WAYLAND_DISPLAY', 'XAUTHORITY', 'XDG_RUNTIME_DIR',
               'DBUS_SESSION_BUS_ADDRESS', 'XDG_SESSION_ID', 'XDG_SESSION_TYPE')
    return {**{key: os.environ[key] for key in allowed if key in os.environ},
            'PATH': SAFE_PATH, 'LC_ALL': 'C', 'DEBIAN_FRONTEND': 'noninteractive'}


def privilege_prefix():
    """Never elevate a shell or resolve privileged executables from user PATH."""
    if os.geteuid() == 0:
        return ['/usr/bin/env', '-i', 'PATH=' + SAFE_PATH, 'LC_ALL=C', 'DEBIAN_FRONTEND=noninteractive']
    if os.path.isfile('/usr/bin/sudo'):
        try:
            result = subprocess.run(['/usr/bin/sudo', '-n', '/usr/bin/true'],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    timeout=5, env=command_environment())
            if result.returncode == 0:
                return ['/usr/bin/sudo', '-n', '/usr/bin/env', '-i', 'PATH=' + SAFE_PATH,
                        'LC_ALL=C', 'DEBIAN_FRONTEND=noninteractive']
        except (OSError, subprocess.TimeoutExpired):
            pass
    if os.path.isfile('/usr/bin/pkexec'):
        return ['/usr/bin/pkexec', '/usr/bin/env', '-i', 'PATH=' + SAFE_PATH,
                'LC_ALL=C', 'DEBIAN_FRONTEND=noninteractive']
    raise RuntimeError('Administrator authentication is unavailable. Install or configure sudo or polkit.')


def disk_preflight():
    """Conservative minimum, not a claim that the complete transaction will fit."""
    for path in ('/', '/var/lib/apt/lists', '/var/cache/apt/archives'):
        free = shutil.disk_usage(path).free
        if free < 512 * 1024 * 1024:
            raise RuntimeError('At least 512 MiB of free space is required on ' + path +
                               '. Free space and try again; the selected packages may need more.')


class CommandTask:
    """One sequential job; bounded retained output even for newline-free output."""
    def __init__(self, plan, *, needs_root=False, readonly_timeout=45):
        self.plan = [list(argv) for argv in plan]
        self.needs_root = needs_root
        self.readonly_timeout = readonly_timeout
        self.output = ''
        self.truncated = False
        self.done = False
        self.rc = None
        self.lock = threading.Lock()

    def append(self, text):
        with self.lock:
            self.output += text
            if len(self.output) > OUTPUT_LIMIT:
                self.truncated = True
                self.output = self.output[-OUTPUT_LIMIT:]

    def snapshot(self):
        with self.lock:
            return self.output, self.truncated, self.done, self.rc

    def start(self):
        threading.Thread(target=self.run, daemon=True).start()
        return self

    def run(self):
        rc = 1
        try:
            if self.needs_root:
                disk_preflight()
            prefix = privilege_prefix() if self.needs_root else []
            for argv in self.plan:
                self.append('\n$ ' + ' '.join(argv) + '\n')
                rc = self.run_one(prefix + argv)
                if rc != 0:
                    break
        except Exception as exc:
            self.append('\nCould not complete this task: ' + str(exc) + '\n')
            rc = 1
        finally:
            with self.lock:
                self.rc = rc
                self.done = True

    def run_one(self, argv):
        env = command_environment()
        with subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, env=env) as proc:
            assert proc.stdout is not None
            os.set_blocking(proc.stdout.fileno(), False)
            started = time.monotonic()
            with selectors.DefaultSelector() as selector:
                selector.register(proc.stdout, selectors.EVENT_READ)
                eof = False
                while True:
                    if not self.needs_root and time.monotonic() - started > self.readonly_timeout:
                        proc.kill()  # This branch is forbidden for package/snapshot jobs.
                        proc.wait()
                        self.append('\nStatus request timed out. No package operation was stopped.\n')
                        return 124
                    ready = selector.select(0.2)
                    if eof:
                        if proc.poll() is not None:
                            break
                        time.sleep(0.05)
                        continue
                    if ready or proc.poll() is not None:
                        try:
                            chunk = os.read(proc.stdout.fileno(), 8192)
                        except BlockingIOError:
                            chunk = None
                        if chunk:
                            self.append(chunk.decode('utf-8', errors='replace'))
                        elif chunk == b'':
                            eof = True
                            selector.unregister(proc.stdout)
                        elif proc.poll() is not None:
                            break
            return proc.wait()
