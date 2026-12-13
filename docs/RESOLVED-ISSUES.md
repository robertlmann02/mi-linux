# MI Linux Founder Preview — resolved issues

Status reviewed December 13, 2026. These completed corrections are part of **Founder Preview 2026-12-12**, tag `v0.1.0-founder-preview-20261212`. They are not current limitations or outstanding next-ISO requirements. Original issue descriptions and historical validation records are preserved.

This issue record has been updated to reflect improvements to the MI Linux Founder Preview. The corrections are documented in the [applicable release notes](RELEASE-NOTES-2026-12-12.md).

## Correction-bearing build

- Image: `mi-linux-forky-founder-amd64.iso`, AMD64 / x86-64.
- Built and released: December 12, 2026.
- Exact size: **3,055,550,464 bytes**.
- SHA256: `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`.
- [Versioned download](https://mi-linux.mannindustries.org/downloads/releases/2026-12-12/mi-linux-forky-founder-amd64.iso).
- [Release record](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212).

## Issue 1: wallpaper synchronization retirement

**Status: Resolved**

[GitHub issue #1](https://github.com/robertlmann02/mi-linux/issues/1)

### Cause and technical correction

The earlier implementation automatically copied the selected desktop wallpaper into login/lock presentation through background user units, watcher/timer activation, privileged helpers and dedicated privilege grants. The requested correction was to retire that recurring synchronization without removing ordinary GNOME wallpaper selection or existing MI Linux artwork and static login/lock appearance. This identifies the implementation being retired; it does **not** establish that synchronization caused every reported desktop freeze.

Retirement was introduced in `mi-linux-default-settings 0.1.0-20`. The correction-bearing December 12 image contains **`mi-linux-default-settings 0.1.0-23`**. The migration stops/disables only the retired units, removes legacy helpers, activation and dedicated privileges, and reloads user-manager definitions without restarting GDM or the graphical session. It preserves unrelated configuration, intentional deletions and existing compiled policy on upgrades. Existing Evolution or Geary satisfies its mail dependency; this migration does not require installing the other client.

### Validation and outcome

December 13 read-only inspection of the exact checksum-matched ISO confirmed:

- The SquashFS package database records defaults **0.1.0-23**, installed.
- The complete filesystem pathname listing contains no recurring wallpaper-sync executable, user service/timer/path watcher, activation symlink, sync autostart or dedicated sudoers/polkit grant, including unowned overlay copies.
- Content inspection of **226 regular files** in user-systemd, autostart, sudoers and polkit locations found **zero** references to the retired sync/theme executables.
- The retained one-shot `mi-linux-retire-wallpaper-sync` helper matches repository source byte-for-byte. The retained `99-mi-linux-wallpaper-sync` GDM keyfile describes static appearance; neither is recurring synchronization. Preserved static-image URIs are not evidence that a watcher is active.
- The maintainer confirms the earlier product issue is resolved. Independent inspection establishes image delivery and absence of recurring activation; it does not claim a newly exercised installed-system upgrade or explain the separate historical VM failure.

The original package-only request and checklist remain in [the migration history](WALLPAPER-SYNC-RETIREMENT.md), explicitly superseded by this release rather than presented as outstanding work.

## Issue 2: approved boot and shutdown artwork

**Status: Resolved**

[GitHub issue #2](https://github.com/robertlmann02/mi-linux/issues/2)

### Cause and technical correction

The request recorded an earlier plain Founder Preview splash rather than the approved distinct boot/shutdown originals. The refresh also corrected fixed 800×600 GRUB mode selection, stretching of a pre-letterboxed 640×480 derivative, and repeated Plymouth resampling. These implementation limitations motivated faithful artwork delivery and adaptive presentation; they are not a diagnosis of every physical display or firmware combination.

**`mi-linux-branding 0.1.0-9`** in Founder Preview **2026-12-12** preserves the original 3440×1440 images:

- Boot: `mi_linux_boot_3440x1440.png`, SHA256 `1a8dcdc53aed6e23beb846778d864b0194059da3f9a7a409b319e987e99dc1c6`.
- Shutdown: `mi_linux_shutdown_3440x1440.png`, SHA256 `3fb16709a0a94738f01fa32dce0f6fcd2cbbe6f399c8ccd133a069caed340659`.

Plymouth selects the distinct boot or non-boot shutdown/restart artwork, fits shared logical display bounds proportionally with matching dark-blue padding, and caches scaled images until geometry changes. GRUB uses native mode selection and target-supported proportional padding of the full original artwork rather than stretching the older derivative. Root and both live initrds contain the refreshed theme and original PNGs. Legacy ISOLINUX is unchanged; static boot branding does not reintroduce wallpaper synchronization.

### Validation and outcome

- Retained native Plymouth script-interpreter/pixel-renderer receipts passed **12 refreshed boot/shutdown cases across six geometries**: 1366×768, 1920×1080, 1920×1200, 2560×1600, 3840×2160 at scale 2, and 3440×1440. All 12 refreshed cases reused cached image buffers; all 12 historical comparison cases resampled. These were synthetic-display-backend renders, not physical firmware certification.
- Root and both live initrds matched SHA256 `4941fb51936a37c6a540bbc91b5b2d9cc0c37271838f2482870973b2f2faeea2`; independent unpacking confirmed the refreshed script and exact original PNGs.
- Final-image build receipts compared the extracted filesystem against the staged tree and verified all **688 inherited media-checksum entries**. Full-length USB write verification and an independent second read-back matched the published ISO SHA256.
- The maintainer tested the final USB image and approved publication. This is not a claim of a new installation acceptance result or certification of every physical display, firmware mode or Secure Boot configuration.

## Separate matter: historical VM desktop transition

**Status: Pending validation**

The historical November-image VM desktop transition froze after successful PAM authentication and GNOME Shell startup. Its root cause was not established. The December 12 image has not been retested for that transition. Neither resolved GitHub issue establishes its cause or correction, and neither closure declares the VM issue resolved. See the [current status table](KNOWN-ISSUES.md) and [preserved historical audit](IMAGE-AUDIT-2026-12-11.md).

This resolution update changes documentation and tracker status only. It does not replace the ISO, move the release tag, promote APT packages, alter the retained security baseline, or remove independent hardware, installation, update-delivery and corresponding-source validation limits.
