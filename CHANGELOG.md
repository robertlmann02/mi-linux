# Changelog

This file separates documentation/source changes from released image changes.
It does not assign a new release or retroactively change historical media.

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

Built November 5, 2026. Historical frozen baseline, **experimental live USB only**.
Exact size: 3,011,379,200 bytes. SHA256:
`1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`.

Physical USB boot was reported successful. VM installed UEFI boot and account
audit passed separately; installed desktop handoff froze after successful PAM
authentication. Secure Boot and complete late cleanup acceptance remain unverified.
**December 11, 2026 audit correction:** the boot-menu Debian-based graphical
installer includes three MI-modified components; a separate Calamares desktop
installer is also shipped but unverified. Neither path is recommended. This
corrects earlier documentation, not the historical image or release date. See
[exact-image audit](docs/IMAGE-AUDIT-2026-12-11.md),
[full release notes](docs/RELEASE-NOTES-2026-11-05-v3.md) and
[partial corresponding-source exports](docs/CORRESPONDING-SOURCE-2026-11-05-v3.md).

## Older media

October 4, 2026 media and older tour images are historical, not the November 5 v3
image. Do not use their screenshots or instructions as current acceptance evidence.
