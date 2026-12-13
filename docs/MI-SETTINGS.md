# MI Settings: included controls and integration reference

## Current download — December 13, 2026 status

The December 12 Founder Preview includes **`mi-desktop-settings 0.1.0-2`**, alongside `mi-linux-default-settings 0.1.0-23` and `mi-linux-update-manager 0.1.0-7`. Independent read-only inspection of the exact public download found the app/core modules byte-identical to repository code, including improved summaries, a closed Technical details expander and noneditable raw diagnostics. MI Settings is included, not merely a future source integration.

This establishes payload delivery, not exact-image GUI workflow acceptance. The physical-reference recording shows 0.1.0-1 and cannot serve as a GUI pass for downloadable 0.1.0-2. The maintainer reports earlier system/desktop issues resolved; no unenumerated runtime fixes are inferred. The supported controls and unimplemented actions below remain applicable. See [release status and evidence limits](KNOWN-ISSUES.md).

The following versioned integration and two-pass upgrade notes are historical design guidance, not the current image inventory or proof that the signed APT suite has delivered these packages. Validate actual suite contents and disposable-client transactions before offering an existing-system upgrade.

## Historical initial integration

**Source/integration reference, not historical ISO GUI acceptance.** Versioned
steps below describe the initial 0.1.0-17 integration. Newer default-settings
0.1.0-20 retires wallpaper sync and preserves either installed mail client; see
[retirement](WALLPAPER-SYNC-RETIREMENT.md). Do not treat these initial version
numbers as a current public repository inventory. The downloadable image's boot-menu Debian-based graphical installer includes
MI component modifications; a separate Calamares desktop path is also present
but unverified. A [working physical reference installation](BARE-METAL-VALIDATION.md) does not establish its exact original installer path. See [exact-image audit](IMAGE-AUDIT-2026-12-11.md)
and separate [known issues](KNOWN-ISSUES.md).

At initial integration, this work targeted a future ISO and existing-system package update. ISO inclusion is now established above; signed existing-system update delivery remains a separate validation gate.

## What is included

- `mi-desktop-settings` **0.1.0-1**, a GTK4 app with named sidebar categories.
- `mi-linux-default-settings` **0.1.0-17** depends on that app and pins its launcher
  alongside GNOME Settings. GNOME Settings remains installed as the full-service
  fallback for operations not yet implemented here.
- `mi-linux-update-manager` **0.1.0-5** permits new dependencies during explicitly
  requested upgrades, using `--with-new-pkgs --no-remove upgrade`. It does not
  switch to full-upgrade, schedule installs, or remove packages.
- The ISO package list explicitly includes MI Settings. All existing desktop
  dconf lock files are unchanged. No policy daemon is required or installed.

## Supported controls and limitations

Appearance (color scheme and legacy GTK theme), separate light/dark background
images and fit, and supported scalar Dash to Panel size/position controls are
available only where the installed schema and policy allow writes. Controls show
locked/unavailable state, and every Apply rechecks writability and range. Locked
Founder defaults therefore remain locked. GTK4/libadwaita apps may ignore legacy
GTK theme settings. Output volume uses the current user's PipeWire/PulseAudio
service, is limited to 0–100%, and does not elevate privileges.

Network devices, Bluetooth radio block status, Mutter displays, current account,
cached apt upgrades, bound PCI drivers, recovery tool/filesystem availability and
OS information are read-only observations. Missing tools/services are shown as
unavailable. Refresh does not refresh apt indexes or contact package repositories.

The following are **not implemented** in MI Settings: connection/Wi-Fi editing,
Bluetooth pairing, display configuration, account administration, package updates,
driver installation, recovery-point creation/listing, system rollback, desktop
reset, and scheduled restarts. Unsupported actions are disabled, not silently
redirected to privileged helpers. Continue using the existing Update Manager for
user-requested upgrades. Existing automatic security-update configuration is not
changed; service/config presence alone does not prove successful delivery.

The separate `src/mi-desktop-policy` module is an experimental, deterministic,
proposal-only model tested against supplied input. It is not packaged, imported
by MI Settings, connected to the existing updater, or run by any service/timer.
It does not inspect live activity, create snapshots, reset settings, install
updates or restart a computer. Its plans are not authorization to execute actions.

## Receiving the update on existing systems

Publish the app, default-settings and Update Manager packages together in the
same signed suite before offering the upgrade. No manual app install is needed
once default-settings 0.1.0-17 is selected by a dependency-capable upgrade.

An older Update Manager uses `apt-get upgrade`, which can hold back an upgrade
that introduces new dependencies. Existing users may need **two passes**:

1. Check for updates and install available updates to receive Update Manager
   0.1.0-5. Default-settings may remain held back on this first pass.
2. Close and reopen Update Manager (the already running process still uses the
   old code), then check/install again. Its new-dependency upgrade can select
   default-settings 0.1.0-17 and MI Settings together without allowing removals.

Dependency conflicts or package holds can still keep packages back; review the
output rather than forcing dpkg or enabling a full-upgrade. The app is never
installed by a new autostart, maintainer-script apt command, or background policy
service. Existing dconf defaults take effect according to normal session/backend
reload behavior; a logout/login may be necessary for the pinned launcher to refresh.

## Build and verification

Build from a complete checkout: the Debian package uses sibling source paths,
not a standalone source tarball. Required build dependencies must already be
available; these commands do not install them:

```sh
python3 -m unittest discover -s tests -p 'test_mi*.py' -v
(cd packages/mi-desktop-settings && dpkg-buildpackage -us -uc -b)
(cd packages/mi-linux-default-settings && dpkg-buildpackage -us -uc -b)
(cd packages/mi-linux-update-manager && dpkg-buildpackage -us -uc -b)
sh -n scripts/build-local-debs.sh
bash -n scripts/publish-apt-repo.sh
```

All three packages emit their `.deb` into `packages/`. The app's original nested
output override was removed because it broke dpkg-genbuildinfo's standard parent
artifact lookup. The local build helper still supports the prior nested layout:
it clears stale distro artifacts in both layouts and stages both into
`config/packages.chroot/`. The current helper instead requires a separately staged ONLYOFFICE Debian
archive and its reviewed `MI_LINUX_ONLYOFFICE_SHA256` before clearing old artifacts;
it does not implicitly download/repack a moving vendor payload. Use direct
package commands for narrowly scoped offline verification.

The publisher collects only `mi-linux-*` and `mi-desktop-settings` artifacts from
parent/one-level nested layouts, validates package identity and architecture,
adds them without deleting existing founder/tester pool contents, and rejects
same-filename byte changes. Missing tester input preserves its existing packages.
Publish only fresh intended artifacts: unchanged versions must not be rebuilt and
substituted for public files with different bytes. Set repository/signing/source
locations explicitly for the actual release host. The current publisher still performs privileged metadata/signing work, but now
requires the existing primary signing-key fingerprint before public writes and
does not generate replacement trust. Review that established key before publication.
This integration does not run the publisher.

Regression tests cover source integration, preserved locks, updater command
semantics, artifact collection, package allowlisting, collision rejection and
additive suite handling with temporary fixtures. Fixtures do not publish a repo
or run apt. Unit tests and a widget-construction smoke test are not visual QA,
a full ISO boot/install test, or proof of a successful installed-system upgrade.
Before release, inspect the three built packages, simulate the actual upgrade
against the signed suite on a disposable installation, test both old-manager
passes, and verify MI Settings plus the GNOME Settings fallback in a built ISO
and an upgraded desktop. Check live policy writability remains unchanged.

For local diagnostics, `mi-desktop-settings --diagnose` requires no display or GI.
It includes real account/device data: review it before sharing. `--smoke-test`
constructs all pages and collects observations with all mutations prohibited;
it still requires GTK4 and an isolated graphical backend. Do not use a working
user desktop for automated mutation tests.