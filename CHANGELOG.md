# Changelog

This file separates documentation/source changes from released image changes.
It does not assign a new release or retroactively change historical media.

## January 1, 2027 — MI Linux 2027.1 source

Added [Core, Desktop and Server](next/README.md) package definitions, live boot probes, isolated signed staging and maintenance checks. No change to Founder Preview media or update channels.

## December 13, 2026 — release-status documentation correction

- **Status: Resolved — GitHub #1 and #2:** reconciled wallpaper synchronization retirement and approved boot/shutdown artwork with the published Founder Preview 2026-12-12. Added the [technical resolution record](docs/RESOLVED-ISSUES.md), exact component versions, causes and scoped validation; superseded stale next-ISO action wording while retaining the historical requests.
- Aligned README, known-issues documentation, roadmap, migration note, release notes and official website with these completed corrections. The historical VM desktop transition remains **Pending validation**; neither closure asserts its cause or repair. Documentation and tracker correction only: no ISO replacement, package deployment or new release.

- Recorded the maintainer's report that earlier system/desktop issues are resolved, separately from exact-image implementation evidence. No confirmed latest-image system/desktop issue is established by the reviewed evidence.
- Reclassified the historical November VM desktop transition as **Pending validation** on the December 12 download: no retest, current failure or verified resolution is claimed. Historical entries below remain factual snapshots, not current status labels.
- Added **Resolved / Pending validation / Known active issue / Planned improvement** status definitions and exact component/evidence limits in [release status](docs/KNOWN-ISSUES.md). Launcher delivery, opaque defaults, adaptive Plymouth/GRUB artwork and included MI Settings presentation are demonstrated in the exact payload; broad runtime acceptance is not inferred.
- Preserved security/base, update-delivery and whole-image source limitations. Documentation only: no ISO, application or package change.

## Founder Preview 2026-12-12 — December 12, 2026

- Published source and release metadata for the owner-tested offline image refresh; no fresh Debian/security baseline or APT rollout is implied.
- Repaired the desktop Install MI Linux launcher, made GTK/panel/menu surfaces opaque with blur disabled, and preserved original boot/shutdown art with adaptive Plymouth geometry and proportional GRUB padding.
- The root and both live initrds carry the refreshed theme. The maintainer tested the USB image and approved publication; new installed-system acceptance is not reported.
- Exact image identity and coverage: [release notes](docs/RELEASE-NOTES-2026-12-12.md) and [source record](docs/CORRESPONDING-SOURCE-2026-12-12.md). Historical entries below retain their original scope.

## December 12, 2026 — physical-installation documentation correction

- Corrected blanket live-USB-only and installation-not-recommended guidance: the maintainer reports successful bare-metal installation and daily use, and a physical reference installation was independently observed with a working GNOME Wayland desktop.
- Scoped the retained login/desktop failure to the tested VM configuration; root cause remains unresolved.
- Restored installation guidance with backups and careful disk selection. Installer-path replay, exact original ISO provenance, complete cleanup, broad hardware and Secure Boot acceptance are not inferred.
- See [physical evidence and limits](docs/BARE-METAL-VALIDATION.md). This is a documentation correction, not a new ISO, package promotion, release or change to the November 5 build / December 5 publication dates or checksum.

## December 11, 2026 — source and documentation update

This entry describes repository changes, not a new operating system release.

### Added

- Beginner guides, a documentation index, privacy/security policies, and structured community report templates.
- Explicit build profiles, invocation-specific build provenance, and hash-bound release-evidence validation.
- Automated source, documentation, package, and regression checks in GitHub Actions.

### Changed

- Reorganized the README and website around approachable live evaluation, accurate release information, and support links.
- Separated current recipe behavior, historical image acceptance, and future plans.
- Documented expedited security review separately from the curated feature cadence.

### Fixed

- Application failure reporting, bounded diagnostics, and installation catalog validation.
- Build/logger exit handling, pinned vendor-input checks, and USB target validation.
- Inconsistent installer guidance and unsupported current-release feature claims.

### Security

- Replaced privileged shell commands with fixed argument lists and preserved APT transaction locks instead of stopping PackageKit.
- Required existing pinned repository signing keys and verified signed package-index hashes.
- Restricted release-evidence paths and rejected cross-image or missing acceptance evidence.

Historical source-coverage gaps and unresolved installed-desktop acceptance remain documented. No new ISO, public package promotion, production deployment, or operating system release is implied.

Current-source wallpaper synchronization retirement is described in
[its migration note](docs/WALLPAPER-SYNC-RETIREMENT.md). MI Settings and mail-default
changes have separate [scope](docs/MI-SETTINGS.md) and [migration](docs/MAIL-DEFAULT-MIGRATION.md)
notes. None of these entries means a new public ISO or successful APT rollout.

## Founder Preview 2026-11-05 v3 — released December 5, 2026

Built November 5, 2026. Historical frozen Founder Preview baseline. Earlier live-USB-only guidance is superseded by the December 12 correction above.
Exact size: 3,011,379,200 bytes. SHA256:
`1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`.

Physical USB boot was reported successful. VM installed UEFI boot and account
audit passed separately in the tested VM configuration; that VM desktop handoff froze after successful PAM
authentication. Secure Boot and complete late cleanup acceptance remain unverified.
**December 11, 2026 audit correction:** the boot-menu Debian-based graphical
installer includes three MI-modified components; a separate Calamares desktop
installer is also shipped but unverified. The earlier blanket recommendation is superseded by the December 12 correction; neither installer path has been newly replayed. This
corrects earlier documentation, not the historical image or release date. See
[exact-image audit](docs/IMAGE-AUDIT-2026-12-11.md),
[full release notes](docs/RELEASE-NOTES-2026-11-05-v3.md) and
[partial corresponding-source exports](docs/CORRESPONDING-SOURCE-2026-11-05-v3.md).

## Older media

October 4, 2026 media and older tour images are historical, not the November 5 v3
image. Do not use their screenshots or instructions as current acceptance evidence.
