# Wallpaper synchronization retirement

The 0.1.0-20 default-settings update removes the background wallpaper-sync
watcher, timer, service, helpers and dedicated privilege grants. Existing user
managers stop only these retired units and reload their unit definitions. It does
not restart a graphical session or display manager.

Desktop wallpaper selection in GNOME Settings, wallpaper artwork, existing
static login/lock images, shell resources, themes, applications and policy locks
are retained. Automatic copying of desktop wallpaper to login/lock wallpaper is
no longer provided. This update does not establish the cause of a desktop freeze. See [current release status](KNOWN-ISSUES.md) for the maintainer's resolution report and separate historical validation record; do not infer an active defect or verified runtime repair from this migration alone.

The retirement upgrade preserves every unrelated existing default-settings
configuration file, including intentional deletions, before unpack and restores
it before removing legacy sync activation. This one-time compatibility migration
keeps both released and preview installations unchanged despite their different
mail/default-policy cohorts. Either already-installed Evolution or Geary satisfies
the mail dependency; installing this update does not require adding the other.
Existing compiled dconf databases are not rewritten during the upgrade. New
installations initialize the existing static image when available and compile
the initial policy once, with no wallpaper-sync daemon or watcher.

## Next ISO action item — not completed by this package release

- [ ] Rebuild default-settings from this source at version 0.1.0-20 or newer.
- [ ] Do not include obsolete default-settings binaries in local package inputs.
- [ ] Verify the final SquashFS has no wallpaper-sync executable, user service,
      timer, path watcher, activation symlink, autostart entry or dedicated
      sudoers/polkit permission, including unowned overlay copies.
- [ ] Verify ordinary GNOME wallpaper selection and all existing artwork,
      static login/lock appearance, themes, applications and policy locks remain.
- [ ] Test live boot and an installed-system upgrade without recurring sync jobs
      or display-manager/session restarts.
- [ ] Record final image checksum and independent desktop/installer acceptance.

No ISO was rebuilt or replaced for this package-only update.

## Regression checks

Run `python3 -m unittest discover -s tests -p test_wallpaper_sync_retirement.py -v`,
then build with `dpkg-buildpackage -b -us -uc` inside
`packages/mi-linux-default-settings`. Package deployment separately exercises
real dpkg upgrades in disposable alternate roots using genuine old packages.
