#!/usr/bin/env python3
"""GTK/GNOME MI Linux Update Manager for Founder Preview."""
import argparse
import re
import shlex
import shutil
import subprocess

from mi_app_runtime import (APT_LIST, APT_UPDATE, APT_UPGRADE, APP_PACKAGES, SAFE_PATH,
                            CommandTask, install_plan)

import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk, GLib, Gio

APP_ID = 'org.mannindustries.MILinuxUpdateManager'


def have(cmd):
    return shutil.which(cmd, path=SAFE_PATH) is not None


class UpdateManager(Gtk.Application):
    def __init__(self, install_app=None):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.NON_UNIQUE)
        self.install_app = install_app
        self.win = None
        self.proc = None
        self.buttons = []
        self.current_label = ''
        self.current_output = []

    def do_activate(self):
        if self.win is not None:
            self.win.present()
            return
        win = self.win = Gtk.ApplicationWindow(application=self)
        win.connect('close-request', self.on_close_request)
        win.set_title('MI Linux Update Manager')
        win.set_default_size(860, 620)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        outer.set_margin_top(18)
        outer.set_margin_bottom(18)
        outer.set_margin_start(18)
        outer.set_margin_end(18)

        title = Gtk.Label(label='MI Linux Updates · Mann Industries')
        title.add_css_class('title-1')
        title.set_xalign(0)
        outer.append(title)

        subtitle = Gtk.Label(
            label=(
                'Updates use the APT sources configured on this system.\n'
                'Automatic security updates depend on your installed configuration. Check status below.\n'
                'System updates: run here when you are ready. A Timeshift snapshot is recommended first.'
            )
        )
        subtitle.set_xalign(0)
        subtitle.set_wrap(True)
        outer.append(subtitle)

        grid = Gtk.Grid(column_spacing=10, row_spacing=10)
        actions = [
            ('Check for Updates', self.check_updates),
            ('Create Timeshift Snapshot', self.create_snapshot),
            ('Install Available Updates', self.install_updates),
            ('Show Security / Timer Status', self.security_status),
            ('Open GNOME Software Updates', self.open_gnome_software),
        ]
        for idx, (text, callback) in enumerate(actions):
            btn = Gtk.Button(label=text)
            btn.connect('clicked', callback)
            btn.set_hexpand(True)
            grid.attach(btn, idx % 2, idx // 2, 1, 1)
            self.buttons.append(btn)
        outer.append(grid)

        self.status = Gtk.Label(label='Ready.')
        self.status.set_xalign(0)
        self.status.set_wrap(True)
        outer.append(self.status)

        self.output = Gtk.TextView()
        self.output.set_editable(False)
        self.output.set_monospace(True)
        self.output.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.buffer = self.output.get_buffer()

        scroller = Gtk.ScrolledWindow()
        scroller.set_hexpand(True)
        scroller.set_vexpand(True)
        scroller.set_child(self.output)
        outer.append(scroller)

        win.set_child(outer)
        win.present()
        if self.install_app:
            label = 'Install ' + self.install_app
            self.run_cmd(label, install_plan(self.install_app), needs_root=True)
        else:
            self.run_cmd('Initial status', [APT_LIST], needs_root=False)

    def set_busy(self, busy):
        for button in self.buttons:
            button.set_sensitive(not busy)

    def on_close_request(self, *_):
        if self.proc is not None:
            self.status.set_text('A task is still running. Wait for it to finish; package operations must not be interrupted.')
            return True
        return False

    def run_cmd(self, label, cmd, needs_root=False):
        if self.proc is not None:
            self.status.set_text('A task is already running. Please wait for it to finish.')
            return
        # Legacy fixed command strings are parsed, NEVER executed by a shell.
        plan = [shlex.split(part) for part in cmd.split('&&')] if isinstance(cmd, str) else cmd
        self.current_label = label
        self.buffer.set_text(label + '\n')
        self.status.set_text('Running: ' + label + '. Administrator authentication may be required.')
        self.set_busy(True)
        try:
            self.proc = CommandTask(plan, needs_root=needs_root).start()
            GLib.timeout_add(250, self.on_poll)
        except Exception as exc:
            self.proc = None
            self.status.set_text('Could not start this task: ' + str(exc))
            self.set_busy(False)

    def on_poll(self):
        if self.proc is None:
            return False
        output, truncated, done, rc = self.proc.snapshot()
        prefix = '[Earlier output omitted to keep the display bounded.]\n' if truncated else ''
        self.buffer.set_text(prefix + output)
        if not done:
            return True
        message = self.friendly_result(rc, output)
        if truncated and rc == 0:
            message = 'The task returned success, but earlier output was omitted. Review package or recovery status before assuming all requested changes are complete.'
        end = self.buffer.get_end_iter()
        self.buffer.insert(end, '\n' + message + '\n')
        self.status.set_text(message)
        self.proc = None
        self.set_busy(False)
        return False

    def friendly_result(self, rc, output):
        """Return a plain-English result instead of exposing shell exit codes."""
        text = output.lower()
        if rc in (126, 127):
            return 'Administrator authentication was cancelled, denied, or unavailable. No success is assumed; review the details.'
        if rc != 0:
            if 'no space left' in text or 'free space' in text:
                return 'This task could not finish because disk space is insufficient. Free space and try again; review the details.'
            if 'could not get lock' in text or 'unable to acquire' in text or 'lock was held' in text:
                return 'Another package operation holds the lock. Wait for it to finish, then try again. Do not stop it or remove lock files.'
            if self.current_label == 'Create Timeshift Snapshot':
                return 'The snapshot did not complete. Please try again or check Timeshift.'
            if self.current_label == 'Install Available Updates':
                if 'permission denied' in text or 'are you root' in text or 'could not open lock file' in text:
                    return 'The update tool did not get administrator permission. Please try again after signing in as an administrator.'
                if 'could not get lock' in text or 'unable to acquire the dpkg frontend lock' in text:
                    return 'Another package operation holds the lock. Wait for it to finish, then try again. Do not stop it or remove lock files.'
                return 'The updates did not install. Please review the details above.'
            if self.current_label == 'Check for Updates':
                return 'The update check did not finish. Please review the details above.'
            return 'That task did not complete. Please review the details above.'

        if self.current_label in ('Initial status', 'Check for Updates'):
            if 'upgradable from:' in text:
                return ('Cached package metadata lists available updates. Check for updates to refresh it.'
                        if self.current_label == 'Initial status' else
                        'Updates are listed for the configured sources. You can install them when you are ready.')
            return ('No upgrades are listed in the cached package metadata. This does not verify current security coverage.'
                    if self.current_label == 'Initial status' else
                    'Package lists refreshed. No upgrades are listed for the configured sources.')
        if self.current_label == 'Install Available Updates':
            if 'kept back' in text or re.search(r'\b[1-9][0-9]* not upgraded', text):
                return 'The update task completed, but some packages were held back. Review the details before assuming all updates are installed.'
            if '0 upgraded, 0 newly installed, 0 to remove' in text:
                return 'No packages needed installation from the configured sources. This does not verify current security coverage.'
            if 'upgraded,' in text or 'setting up ' in text or 'installing new version' in text:
                return 'Updates were installed successfully.'
            return 'The update install finished successfully.'
        if self.current_label == 'Create Timeshift Snapshot':
            return 'Timeshift reported successful completion. Verify the recovery point in Timeshift before relying on it.'
        if self.current_label == 'Security / Timer Status':
            return 'Service and timer observations loaded. These do not verify firewall rules, successful security updates, or protection coverage.'
        return 'Done successfully.'

    def check_updates(self, *_):
        self.run_cmd(
            'Check for Updates',
            [APT_UPDATE, APT_LIST],
            needs_root=True,
        )

    def create_snapshot(self, *_):
        if not have('timeshift'):
            message = 'Timeshift is not installed or is unavailable. No snapshot was created.'
            self.buffer.set_text(message + '\n')
            self.status.set_text(message)
            return
        self.run_cmd(
            'Create Timeshift Snapshot',
            [['/usr/bin/timeshift', '--create', '--comments', 'MI Linux pre-update snapshot', '--tags', 'D']],
            needs_root=True,
        )

    def install_updates(self, *_):
        self.run_cmd(
            'Install Available Updates',
            '/usr/bin/apt-get -o DPkg::Lock::Timeout=180 '
            '-o Acquire::Retries=1 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 '
            '-o APT::Update::Error-Mode=any update && '
            '/usr/bin/apt-get -o Acquire::Retries=1 -o Acquire::http::Timeout=30 '
            '-o Acquire::https::Timeout=30 '
            '-o DPkg::Lock::Timeout=180 '
            '-o Dpkg::Options::=--force-confdef '
            '-o Dpkg::Options::=--force-confold '
            '-y --with-new-pkgs --no-remove upgrade',
            needs_root=True,
        )

    def security_status(self, *_):
        self.run_cmd(
            'Security / Timer Status',
            [['/usr/bin/systemctl', 'show', 'ufw.service', 'unattended-upgrades.service',
              'apt-daily.timer', 'apt-daily-upgrade.timer', '--no-pager',
              '--property=Id,LoadState,ActiveState,UnitFileState'],
             ['/usr/bin/systemctl', 'list-timers', 'apt-*', 'mi-linux-*', '--no-pager']],
            needs_root=False,
        )

    def open_gnome_software(self, *_):
        try:
            subprocess.Popen(['/usr/bin/gnome-software', '--mode=updates'], stdin=subprocess.DEVNULL)
            self.status.set_text('Requested GNOME Software updates. Check the application for its status.')
        except OSError as exc:
            self.status.set_text('Could not open GNOME Software: ' + str(exc))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install-app', choices=sorted(APP_PACKAGES))
    args = parser.parse_args()
    app = UpdateManager(install_app=args.install_app)
    app.run([])
