# Live USB evaluation guide — experimental preview

> **Experimental live USB evaluation only. Not production-ready or installation-ready. The maintainer reports a successful physical live-USB boot; installation was NOT tested by the maintainer. VM installed-system login/desktop handoff freezes despite successful PAM authentication.**

This guidance applies to Founder Preview 2026-11-05 v3, built November 5 and released December 5, 2026. It supersedes earlier Calamares-first instructions for this download.

## Before you start

Use a disposable USB and a 64-bit x86_64 PC. Writing the image erases the entire USB; back up its contents and double-check the target disk. Do not use a system disk. Secure Boot and general hardware compatibility are unverified.

## Evaluate the live session

1. Download the ISO and matching checksum files from the [download page](https://mi-linux.mannindustries.org/download.html) or [prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105).
2. Verify the SHA256 is `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b` and the size is 3,011,379,200 bytes. See the download page for signature verification when signatures are available.
3. Follow [Create a bootable USB](CREATE-BOOTABLE-USB.md) for Windows, macOS or Linux writing steps.
4. Boot the USB and select the live session. Avoid both the graphical installation menu entry and the desktop `Install MI Linux` launcher. The boot-menu Debian-based graphical installer has MI component modifications; the separate Calamares desktop path is present but unverified. Neither is recommended. See [exact-image audit](IMAGE-AUDIT-2026-12-11.md).
5. Evaluate without storing important data. Record firmware mode, hardware and symptoms for feedback; shut down and remove the USB when finished.

## Installation experiments are not installation readiness

The maintainer has not tested installation. Previous VM media-detached UEFI boot reached GDM and account audits passed, but installed login/desktop handoff froze after successful PAM authentication. Late installer cleanup evidence is incomplete. Attempt installation only in a disposable VM or on a spare disk with verified backups; there is no accepted end-to-end installation guide for this preview.

Read [known issues](KNOWN-ISSUES.md) and [release notes](RELEASE-NOTES-2026-11-05-v3.md). Publication changes neither the ISO nor the APT repository.
