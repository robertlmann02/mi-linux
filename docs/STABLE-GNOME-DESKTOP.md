# Founder Preview GNOME desktop policy and validation

The intended Founder desktop has a bottom taskbar, application menu, indicators,
selected styling and pinned everyday apps. Packaged defaults and critical locks
are used to make that layout deliberate. This is a policy design, not proof that
the historical preview is universally stable. Desktop acceptance failed in the tested VM configuration; a [physical reference installation](BARE-METAL-VALIDATION.md) is independently observed working.

## Source organization

The recipe selects packaged GNOME extensions, including Dash to Panel, ArcMenu,
AppIndicator, Blur My Shell, User Themes and desktop icons. Default-settings
ships system dconf inputs under `/etc/dconf/db/local.d/` and associated locks.
Some historical filenames remain implementation identifiers; they are not
requirements to reproduce a private workstation or copy personal settings.

## Verify effective behavior

On an owned disposable graphical test session, inspect actual installed schemas,
compiled defaults, extension versions and key writability. A key can exist but
reject an enum/range and fall back silently. Match every expected key/value to
its real schema and inspect effective settings after compilation.

Example read-only checks, only where the schema exists:

```sh
gsettings get org.gnome.shell enabled-extensions
gsettings writable org.gnome.shell enabled-extensions
gsettings get org.gnome.desktop.interface gtk-theme
gsettings writable org.gnome.desktop.interface gtk-theme
```

These inspect that session, not a different user over an assumed D-Bus address.
A locked key may intentionally return `false` for writability. Do not use a global
reset or delete locks to make a test pass. Test the actual menu/taskbar and apps
with the selected GNOME Shell/extensions before promotion.

Wallpaper synchronization retirement preserves ordinary wallpaper selection,
artwork and unrelated policy; automatic desktop-to-login/lock mirroring is no
longer provided in newer source. See [retirement](WALLPAPER-SYNC-RETIREMENT.md)
and [MI Settings limitations](MI-SETTINGS.md). A source change does not repair the historical ISO.
