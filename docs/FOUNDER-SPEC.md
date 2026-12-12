# MI Linux Founder design specification

This is a product-direction reference, not a feature acceptance report.
The public Founder Preview 2026-11-05 v3 remains a preview for live evaluation and installation with appropriate backups.
Read [release notes](RELEASE-NOTES-2026-11-05-v3.md) for what was actually observed.

## Identity

**MI Linux**, expanded **Mann Industries Linux**, maintained by **Mann Industries**.
Primary tagline: **Your computer. Your choice.** Secondary: **A familiar desktop.
A modern Linux foundation.** Founder Preview identifies the experimental project
stage, not a stability guarantee.

## Foundation and update direction

Debian Testing/Forky, amd64 first; curated routine feature inputs roughly six
months behind a quarterly target. Founder is intended as default and Tester as
opt-in development. Expedited security review must be separate from feature delay;
working automatic delivery is not claimed. See [Updates](UPDATES.md).

## Desktop and applications

GNOME with a bottom taskbar, menu, app indicators, selected themes and project
artwork. Source selects packaged extensions such as Dash to Panel, ArcMenu, Blur
My Shell, User Themes and desktop icons. Critical dconf locks are intentional;
read [desktop policy](STABLE-GNOME-DESKTOP.md) before changing them.

The current recipe is authoritative for package selection: Firefox ESR,
ONLYOFFICE, Evolution, Files, GNOME Terminal, GNOME Software/Flatpak components,
Rhythmbox, VLC and image/archive utilities are examples. Do not read a source
list as actual image GUI acceptance. MI Settings is an initial integration with
GNOME Settings retained as fallback; the separate policy model is proposal-only.
Wallpaper sync is retired in newer defaults, not retroactively in the old ISO.

Optional-app directions include browsers, Steam/launchers, Wine/Bottles, creative
tools, developer tools, proprietary GPU setup and Waydroid. Their presence in a
recommendation is not installation, license, kernel or runtime validation.

## Hardware, security and distribution goals

Use [requirements](REQUIREMENTS.md) as target guidance, not certification.
UEFI/BIOS, Secure Boot, drivers and Waydroid each require independent tests.
Firewall, scanning, unattended updates and recovery tools need effective-state
and outcome checks; package presence is not protection.

Publish exact image identities, verification assets, source-coverage limits,
known issues and public-safe screenshots. The exact public image ships both a boot-menu Debian-based graphical installer
with MI component modifications and a separate Calamares desktop path present
but unverified. A [working physical reference installation](BARE-METAL-VALIDATION.md) does not validate both installer paths. See [December 11 audit](IMAGE-AUDIT-2026-12-11.md). Preserve licenses
and branding rights. See [release gates](RELEASE-CHECKLIST.md) and [roadmap](../ROADMAP.md).
