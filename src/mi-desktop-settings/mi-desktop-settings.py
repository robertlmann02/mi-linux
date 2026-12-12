#!/usr/bin/env python3
"""Unified MI Settings initial vertical slice; --diagnose needs neither GI nor a display."""
import argparse
import json
from pathlib import Path
import sys
import threading

from mi_settings_core import (BACKGROUND, CATEGORIES, INTERFACE, PANEL, diagnose,
                              guarded_write, observation_summary, set_volume, volume_percent)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--diagnose', action='store_true', help='Print read-only local observations as JSON (may contain local identity)')
    parser.add_argument('--smoke-test', action='store_true', help='Build every page; prohibit mutations and exit after observations')
    args = parser.parse_args(argv)
    if args.diagnose:
        try:
            print(json.dumps(diagnose(), indent=2, ensure_ascii=False))
            return 0
        except Exception as exc:
            print('Could not collect local diagnostics: ' + str(exc), file=sys.stderr)
            return 1
    try:
        import gi
        gi.require_version('Gtk', '4.0')
        from gi.repository import Gtk, Gio, GLib, Gdk, Pango
    except (ImportError, ValueError) as exc:
        print(f'MI Settings requires GTK4 and python3-gi: {exc}. Use --diagnose without GTK.', file=sys.stderr)
        return 2

    class SettingsApp(Gtk.Application):
        def __init__(self):
            super().__init__(application_id='org.mannindustries.MISettings', flags=Gio.ApplicationFlags.NON_UNIQUE)
            self.settings = []
            self.status_views = {}
            self.detail_views = {}
            self.refreshers = []
            self.exit_status = 0
            self.constructed = []
            self.loading = False

        def label(self, text, css=None):
            item = Gtk.Label(label=text, xalign=0, wrap=True, selectable=True)
            if css:
                item.add_css_class(css)
            return item

        def do_activate(self):
            self.win = Gtk.ApplicationWindow(application=self, title='MI Settings', default_width=1060, default_height=740)
            header = Gtk.HeaderBar()
            header.set_title_widget(self.label('MI Settings · Mann Industries', 'heading'))
            self.win.set_titlebar(header)
            self.refresh_button = Gtk.Button(label='Refresh status')
            self.refresh_button.connect('clicked', lambda _b: self.refresh())
            header.pack_end(self.refresh_button)
            outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            self.message = self.label('Manage supported desktop preferences and view local status. Administrator policy locks are preserved; unavailable actions are disabled.')
            self.message.set_margin_start(16)
            self.message.set_margin_end(16)
            self.message.set_margin_top(10)
            self.message.set_margin_bottom(10)
            outer.append(self.message)
            body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            body.set_vexpand(True)
            self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
            self.stack.set_hexpand(True)
            sidebar = Gtk.StackSidebar(stack=self.stack)
            sidebar.set_size_request(210, -1)
            sidebar.add_css_class('navigation-sidebar')
            body.append(sidebar)
            body.append(Gtk.Separator(orientation=Gtk.Orientation.VERTICAL))
            body.append(self.stack)
            outer.append(body)
            self.win.set_child(outer)
            provider = Gtk.CssProvider()
            provider.load_from_data(b'.navigation-sidebar { background-color: alpha(#075da8, 0.10); } .mi-card { padding: 14px; border-radius: 9px; border: 1px solid alpha(#808080, 0.28); }')
            Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            for name in CATEGORIES:
                page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
                for side in ('top', 'bottom', 'start', 'end'):
                    getattr(page, 'set_margin_' + side)(24)
                page.append(self.label(name, 'title-1'))
                self.build_page(name, page)
                scroll = Gtk.ScrolledWindow()
                scroll.set_child(page)
                self.stack.add_titled(scroll, name, name)
                self.constructed.append(name)
            self.win.present()
            self.refresh()
            if args.smoke_test:
                GLib.timeout_add_seconds(40, self.smoke_timeout)

        def smoke_timeout(self):
            self.exit_status = 3
            print(json.dumps({'smoke_test': 'timeout', 'constructed_pages': self.constructed}), file=sys.stderr)
            self.quit()
            return False

        def unsupported(self, box, action, reason):
            box.append(self.label(reason))
            button = Gtk.Button(label=action + ' — not yet implemented')
            button.set_sensitive(False)
            button.set_tooltip_text(reason)
            box.append(button)

        def observation(self, box, key):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            card.add_css_class('mi-card')
            text = self.label('Reading local status…')
            text.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
            text.set_width_chars(1)
            text.set_max_width_chars(64)
            text.set_hexpand(True)
            card.append(text)
            details = Gtk.Expander(label='Technical details')
            details.set_expanded(False)
            raw = Gtk.TextView()
            raw.set_editable(False)
            raw.set_cursor_visible(False)
            raw.set_monospace(True)
            raw.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
            raw.update_property([Gtk.AccessibleProperty.LABEL], ['Read-only diagnostic JSON'])
            scroll = Gtk.ScrolledWindow()
            scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            scroll.set_min_content_height(120)
            scroll.set_max_content_height(240)
            scroll.set_propagate_natural_height(True)
            scroll.set_child(raw)
            details.set_child(scroll)
            card.append(details)
            box.append(card)
            self.status_views[key] = text
            self.detail_views[key] = raw.get_buffer()

        def update_observation(self, key, value):
            self.status_views[key].set_text(observation_summary(key, value))
            self.detail_views[key].set_text(json.dumps(value, indent=2, ensure_ascii=False))

        def load_setting(self, schema_id, key):
            source = Gio.SettingsSchemaSource.get_default()
            schema = source.lookup(schema_id, True) if source else None
            # Shell extension schemas may not be in the global source.
            if not schema:
                for root in (Path('/usr/share/gnome-shell/extensions'), Path.home() / '.local/share/gnome-shell/extensions'):
                    if root.is_dir():
                        for folder in root.glob('*/schemas'):
                            if (folder / 'gschemas.compiled').exists():
                                try:
                                    extension_source = Gio.SettingsSchemaSource.new_from_directory(str(folder), source, False)
                                    schema = extension_source.lookup(schema_id, True)
                                except GLib.Error:
                                    continue
                                if schema:
                                    break
                    if schema:
                        break
            if not schema or not schema.has_key(key) or not schema.get_path():
                return None
            settings = Gio.Settings.new_full(schema, None, None)
            self.settings.append(settings)
            return settings

        def setting_control(self, box, title, schema, key, choices=None, numeric=False):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            card.add_css_class('mi-card')
            card.append(self.label(title, 'heading'))
            box.append(card)
            settings = self.load_setting(schema, key)
            if settings is None:
                card.append(self.label(f'Unavailable: installed schema/key {schema} / {key} was not found.'))
                return
            current = settings.get_value(key)
            signature = current.get_type_string()
            if signature not in ('s', 'i', 'u'):
                card.append(self.label('This installed schema uses an unsupported type: ' + signature + '. No mutation is offered.'))
                return
            if (numeric and signature not in ('i', 'u')) or (key == 'panel-position' and (signature != 's' or str(current.unpack()).lstrip().startswith('{'))):
                card.append(self.label('This extension version uses an unsupported taskbar encoding. Current: ' + current.print_(False) + '. No mutation is offered.'))
                return
            note = self.label('')
            if choices:
                values = list(dict.fromkeys([str(current.unpack())] + list(choices)))
                widget = Gtk.DropDown.new_from_strings(values)
                get_value = lambda: values[widget.get_selected()]
            elif numeric:
                widget = Gtk.SpinButton.new_with_range(16, 128, 1)
                widget.set_value(current.unpack())
                get_value = widget.get_value_as_int
            else:
                widget = Gtk.Entry(text=str(current.unpack()))
                get_value = widget.get_text
            widget.update_property([Gtk.AccessibleProperty.LABEL], [title])
            card.append(widget)
            chooser_button = None
            if key in ('picture-uri', 'picture-uri-dark'):
                chooser_button = Gtk.Button(label='Choose local image…')
                def choose_image(_button):
                    chooser = Gtk.FileChooserNative.new('Choose background image', self.win, Gtk.FileChooserAction.OPEN, 'Choose', 'Cancel')
                    image_filter = Gtk.FileFilter()
                    image_filter.set_name('Images')
                    for mime in ('image/png', 'image/jpeg', 'image/webp', 'image/svg+xml'):
                        image_filter.add_mime_type(mime)
                    chooser.add_filter(image_filter)
                    def response(dialog, result):
                        if result == Gtk.ResponseType.ACCEPT:
                            selected = dialog.get_file()
                            if selected and selected.get_path():
                                widget.set_text(selected.get_path())
                        dialog.destroy()
                    chooser.connect('response', response)
                    chooser.show()
                chooser_button.connect('clicked', choose_image)
                card.append(chooser_button)
            apply_button = Gtk.Button(label='Apply ' + title.lower())
            card.append(apply_button)
            card.append(note)

            def update(*_):
                writable = settings.is_writable(key)
                enabled = writable and not args.smoke_test
                widget.set_sensitive(enabled)
                if chooser_button:
                    chooser_button.set_sensitive(enabled)
                apply_button.set_sensitive(enabled)
                note.set_text(('Locked by administrator / MI Desktop policy. Existing restrictions remain intact.' if not writable
                               else 'Read-only smoke test: all mutations prohibited.' if args.smoke_test
                               else 'Allowed by current policy. Apply checks writability again.') + '\nCurrent: ' + settings.get_value(key).print_(False))

            def apply(_button):
                try:
                    value = get_value()
                    if key in ('picture-uri', 'picture-uri-dark'):
                        path = Path(value).expanduser() if not value.startswith('file:') else Path(Gio.File.new_for_uri(value).get_path() or '')
                        if not path.is_file() or path.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp', '.svg'):
                            raise ValueError('Choose an existing local image file (.png/.jpg/.webp/.svg).')
                        value = path.resolve().as_uri()
                    result = guarded_write(settings, key, GLib.Variant(signature, value), smoke=args.smoke_test)
                    self.message.set_text(title + ': change requested; current value ' + result.print_(False))
                except (OSError, ValueError, RuntimeError, GLib.Error) as exc:
                    self.message.set_text(title + ': ' + str(exc))
                update()

            apply_button.connect('clicked', apply)
            settings.connect('writable-changed::' + key, update)
            settings.connect('changed::' + key, update)
            self.refreshers.append(update)
            update()

        def build_page(self, name, box):
            if name == 'Appearance':
                box.append(self.label('Desktop appearance follows installed GNOME settings. GTK themes affect legacy apps; GTK4/libadwaita apps may ignore gtk-theme.'))
                self.setting_control(box, 'Color scheme', INTERFACE, 'color-scheme', ('default', 'prefer-dark', 'prefer-light'))
                themes = {'Adwaita', 'Adwaita-dark'}
                for root in (Path('/usr/share/themes'), Path.home() / '.themes', Path.home() / '.local/share/themes'):
                    if root.is_dir():
                        themes.update(p.name for p in root.iterdir() if (p / 'gtk-3.0/gtk.css').exists())
                self.setting_control(box, 'GTK theme', INTERFACE, 'gtk-theme', sorted(themes))
            elif name == 'Background':
                box.append(self.label('Enter an absolute local image path or file URI. Light and dark backgrounds are separate keys; changing one never silently changes the other.'))
                self.setting_control(box, 'Light background image', BACKGROUND, 'picture-uri')
                self.setting_control(box, 'Dark background image', BACKGROUND, 'picture-uri-dark')
                self.setting_control(box, 'Image fit', BACKGROUND, 'picture-options', ('none', 'wallpaper', 'centered', 'scaled', 'stretched', 'zoom', 'spanned'))
            elif name == 'Taskbar':
                box.append(self.label('Dash to Panel controls use the installed extension schema. No extension enabling, menu redesign or lock removal is performed.'))
                self.setting_control(box, 'Taskbar size (px)', PANEL, 'panel-size', numeric=True)
                self.setting_control(box, 'Taskbar position', PANEL, 'panel-position', ('BOTTOM', 'TOP', 'LEFT', 'RIGHT'))
            elif name == 'Sound':
                self.observation(box, 'sound')
                self.volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
                self.volume.set_draw_value(True)
                self.volume.update_property([Gtk.AccessibleProperty.LABEL], ['Output volume percent'])
                self.volume.set_sensitive(False)
                box.append(self.volume)
                self.volume_button = Gtk.Button(label='Apply output volume')
                self.volume_button.set_sensitive(False)
                def apply_volume(_):
                    try:
                        actual = set_volume(self.volume.get_value(), smoke=args.smoke_test)
                        self.update_observation('sound', actual)
                    except (PermissionError, ValueError, RuntimeError) as exc:
                        self.message.set_text(str(exc))
                self.volume_button.connect('clicked', apply_volume)
                box.append(self.volume_button)
                box.append(self.label('Uses the current user’s PipeWire/PulseAudio default output. No privilege escalation. Volume changes are limited to 0–100%.'))
            elif name == 'Network':
                self.observation(box, 'network')
                self.unsupported(box, 'Manage connections / Wi-Fi', 'Device status is integrated and read-only. Connection editing and Wi-Fi credentials are not yet supported.')
            elif name == 'Bluetooth':
                self.observation(box, 'bluetooth')
                self.unsupported(box, 'Pair devices', 'Radio block status is read-only. BlueZ pairing and radio control are not yet supported.')
            elif name == 'Displays':
                self.observation(box, 'displays')
                self.unsupported(box, 'Apply display configuration', 'Reads Mutter’s display state in the current GNOME session. Mode changes, scaling and arrangement are not yet supported.')
            elif name == 'Accounts':
                self.observation(box, 'accounts')
                self.unsupported(box, 'Manage accounts', 'Current local account information only. Adding users, passwords and administrator roles are not yet supported.')
            elif name == 'Updates':
                self.observation(box, 'updates')
                self.unsupported(box, 'Install updates', 'Cached apt metadata only; Refresh status does not download package lists. No apt execution, reboot, or restart scheduling. Security service/config presence does not prove updates are being installed.')
                box.append(self.label('Planned update flow: offer “Create recovery point” or “Skip and continue” before user-initiated updates. Neither path is enabled here. Automatic security updates must not wait for this prompt.'))
            elif name == 'Drivers':
                self.observation(box, 'drivers')
                self.unsupported(box, 'Install / switch drivers', 'Shows PCI devices and bound kernel drivers when lspci is available. Compatibility recommendations and driver installation are not yet supported.')
            elif name == 'Recovery':
                self.observation(box, 'recovery')
                self.unsupported(box, 'Create recovery point', 'Only filesystem/tool availability is observed. Presence of Timeshift, Snapper or Btrfs does not establish recoverability.')
                self.unsupported(box, 'Roll back system', 'System rollback is not available in MI Settings. A future rollback must preserve personal files and verify a valid recovery point.')
                self.unsupported(box, 'Reset MI Desktop', 'Desktop reset is not available in MI Settings. Its scope and confirmation must be defined, and administrator policy locks must remain intact. This is separate from system rollback.')
            elif name == 'About':
                self.observation(box, 'system')
                box.append(self.label('MI Settings 0.1.0 · Mann Industries. No separate control-center tools are launched. Diagnostics can contain local account/device information; review before sharing.'))

        def refresh(self):
            if self.loading:
                return
            self.loading = True
            self.refresh_button.set_sensitive(False)
            for updater in self.refreshers:
                updater()
            def worker():
                try:
                    data = diagnose()
                    GLib.idle_add(self.show_observations, data, None)
                except Exception as exc:
                    GLib.idle_add(self.show_observations, None, str(exc))
            threading.Thread(target=worker, daemon=True).start()

        def show_observations(self, data, error):
            self.loading = False
            self.refresh_button.set_sensitive(True)
            if error:
                detail = ' '.join(str(error)[:160].split())
                self.message.set_text('Status collection failed: ' + detail)
                for widget in self.status_views.values():
                    widget.set_text('Latest status unavailable: ' + detail + '\nTechnical details, if present, are from the previous observation.')
                self.exit_status = 1
                self.volume.set_sensitive(False)
                self.volume_button.set_sensitive(False)
            else:
                for key in self.status_views:
                    self.update_observation(key, data[key])
                self.message.set_text('Local status refreshed. Unavailable items are shown below; no system changes were made by this refresh.')
                value = volume_percent(data['sound'])
                self.volume.set_sensitive(value is not None and not args.smoke_test)
                self.volume_button.set_sensitive(value is not None and not args.smoke_test)
                if value is not None:
                    self.volume.set_value(value)
            if args.smoke_test:
                self.exit_status = self.exit_status or (0 if tuple(self.constructed) == CATEGORIES else 1)
                print(json.dumps({'smoke_test': 'passed' if self.exit_status == 0 else 'failed',
                                  'constructed_pages': self.constructed, 'mutations_enabled': False,
                                  'observations_completed': error is None}))
                self.quit()
            return False

    app = SettingsApp()
    result = app.run([sys.argv[0]])
    return app.exit_status or result


if __name__ == '__main__':
    raise SystemExit(main())