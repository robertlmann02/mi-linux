# Frequently asked questions

## Is MI Linux ready to replace my current operating system?

Founder Preview can be installed and evaluated with verified backups and careful disk selection. The maintainer reports successful bare-metal installation and daily use, and reports earlier system/desktop issues resolved. A working physical reference desktop was independently observed. This is not a universal compatibility or production-security guarantee. See [current release status](KNOWN-ISSUES.md), [installation guidance](INSTALL.md) and [physical evidence](BARE-METAL-VALIDATION.md).

## Is this Debian Stable?

No. The project targets Debian Testing/Forky with curated historical inputs.
Delayed packages are not a security guarantee. See [updates](UPDATES.md).

## Does the current source match the downloadable image?

Not automatically: source changes do not rewrite an existing ISO. The December 12 download's scoped defaults, branding and MI Settings modules have been inspected; see the [release notes](RELEASE-NOTES-2026-12-12.md). [Current corresponding-source coverage](CORRESPONDING-SOURCE-2026-12-12.md) remains incomplete for the whole image.

## Which installer does the preview use?

Two paths are shipped: the boot-menu Debian-based graphical installer has
documented MI component modifications; Calamares 3.4.2-1 with settings 14.0.2-1
is separately installed and exposed by the `Install MI Linux` desktop launcher.
That desktop path remains unverified; the physical reference observation does not establish which installer was used or validate both paths. The
[December 11 audit](IMAGE-AUDIT-2026-12-11.md) corrects earlier claims that the
image was wholly stock or did not contain Calamares. Historical design notes
and screenshots are not acceptance evidence.

## Are Secure Boot, Waydroid and every Windows game supported?

No such guarantee is made. Secure Boot and broad hardware support remain
unverified; optional apps have their own compatibility and service requirements.
See [gaming](GAMING.md) and [hardware](HARDWARE.md).

## Why can an MI Settings button be disabled?

Some controls are intentionally read-only or unimplemented; system policy can
also lock settings. See [MI Settings scope](MI-SETTINGS.md). Do not reset all dconf
settings to try to bypass a lock.

## Do I have to donate or create an account?

Donations are optional. Public documentation and downloads do not require an
MI Linux service account. GitHub and optional online apps have their own account rules.
See [Privacy](../PRIVACY.md) and [Support](SUPPORT.md).
