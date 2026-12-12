# Frequently asked questions

## Is MI Linux ready to replace my current operating system?

No. Founder Preview 2026-11-05 v3 is experimental live-USB evaluation media.
Installed desktop handoff froze in VM testing after authentication. Installation
is not recommended, even though installed UEFI boot and account audits passed separately.

## Is this Debian Stable?

No. The project targets Debian Testing/Forky with curated historical inputs.
Delayed packages are not a security guarantee. See [updates](UPDATES.md).

## Does the current source match the downloadable image?

Not necessarily. Newer source retires wallpaper synchronization, for example;
it does not rewrite an existing ISO. Historical source coverage is documented
[separately](CORRESPONDING-SOURCE-2026-11-05-v3.md) and is not complete whole-image closure.

## Which installer does the preview use?

Two paths are shipped: the boot-menu Debian-based graphical installer has
documented MI component modifications; Calamares 3.4.2-1 with settings 14.0.2-1
is separately installed and exposed by the `Install MI Linux` desktop launcher.
That desktop path is unverified; neither path is recommended. The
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
