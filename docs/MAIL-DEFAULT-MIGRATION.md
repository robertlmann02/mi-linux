# Founder Preview — Evolution mail default

The Evolution-default source change at `mi-linux-default-settings` 0.1.0-18 selected Evolution instead of Geary. Newer 0.1.0-20 retirement packaging accepts either already-installed Evolution or Geary to preserve existing installations; the fresh recipe still selects Evolution. Evolution is a package dependency, the pinned mail launcher is `org.gnome.Evolution.desktop`, and system defaults associate both `mailto:` links and EML (`message/rfc822`) files with Evolution.

An existing user's explicit MIME choices take precedence over system defaults. Switching an existing desktop requires updating that user's mail associations and replacing only the Geary taskbar entry, preserving every other pin and all desktop policy locks.

Removing Geary must not purge or delete personal mail, accounts, or settings. Mail account/password migration into Evolution is a separate user-controlled setup step; installation and default selection do not establish that an account is configured.

## Existing installations

For the historical Evolution migration, upgrade default-settings with its compatible Evolution dependency; the later retirement migration does not require adding the other mail client. The updater must support adding dependencies; older updater versions may require the documented two-pass update. Do not remove the default-settings package just to satisfy its old Geary dependency. Preview the transaction and reject unintended desktop/core removals. Avoid unrelated system-wide autoremove operations.

## ISO release boundary

Changing the recipe or installing a package on a computer does not modify an already built ISO. A locally built defaults package is also not proof of signed update-channel publication; publishing it requires a separately validated compatible Evolution dependency set and signed index/artifact read-back. In particular, preview dependency resolution against the actual curated desktop libraries rather than forcing older GNOME/GTK packages from a frozen snapshot. The earlier package-refresh candidate predates this mail-default change and must not be advertised as an Evolution image. Existing public ISOs remain unchanged until a new image is built and passes the outstanding desktop/installer release gates. This change does not resolve or waive the separate GNOME stability blocker.

## Verification

- The ISO package list includes `evolution`, not `geary`.
- Default-settings depends on Evolution and both dconf priorities pin its actual desktop entry.
- Package and live-build MIME defaults match.
- Existing lock-file hashes remain unchanged.
- On upgraded desktops, verify package state, `xdg-mime`/GIO handlers, and the effective favorite-app list without resetting other preferences.