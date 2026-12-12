# Install or try MI Linux Founder Preview

MI Linux can be evaluated from USB or installed on physical hardware. The maintainer reports successful bare-metal installation and daily use; a working physical reference installation was independently observed on December 12, 2026. See [evidence and limits](BARE-METAL-VALIDATION.md). The unresolved GNOME handoff failure belongs to the tested VM configuration, not a demonstrated general bare-metal failure.

This guidance applies to Founder Preview 2026-11-05 v3, built November 5 and released December 5, 2026. The documentation correction does not rebuild or replace that ISO. The reference system's exact original ISO and installer path have not been established.

## Before you start

Back up important files independently and verify that you can restore them. Prepare recovery media for your existing OS. Use an amd64/x86_64 PC and a disposable USB; writing the image erases the entire selected USB. Double-check disk model and capacity before every destructive confirmation. A spare disk is a useful way to preserve your existing installation. Secure Boot and broad hardware compatibility remain unverified.

## Prepare and evaluate

1. Download the ISO and checksum files from the [download page](https://mi-linux.mannindustries.org/download.html) or [prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105).
2. Verify SHA256 `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b` and size 3,011,379,200 bytes. Follow [download verification](VERIFY-DOWNLOAD.md), including signatures when available.
3. Follow [Create a bootable USB](CREATE-BOOTABLE-USB.md). Select the USB, not an internal system disk, when writing.
4. Boot the USB's live session first to assess display, keyboard/mouse, network and other hardware you need. A successful live session is useful evidence, not a guarantee for every installation or application.

## Install with care

The audited image contains a boot-menu Debian-based GTK3 graphical installer with three MI-modified installer components. It also contains Calamares 3.4.2-1 with settings 14.0.2-1, exposed through a separate **Install MI Linux** desktop path. That separate path is unverified, and the shipped desktop-icon helper has a known syntax error; do not assume its launcher works. See the [exact-image audit](IMAGE-AUDIT-2026-12-11.md).

1. After backing up, choose the boot-menu graphical installer if proceeding with installation. Review the installer’s prompts rather than treating this overview as a replay of a newly tested installer run.
2. Select the intended destination disk by model and capacity. Partitioning and formatting can erase existing systems and files. Stop if the target, dual-boot arrangement or proposed changes are unclear.
3. Review the final disk-change confirmation carefully, complete the installer, then remove installation media when prompted and boot the installed system.
4. Confirm that login reaches a responsive desktop, check your applications and hardware, and review [update guidance](UPDATES.md) before package changes. Report the actual result and test mode through [community reporting](COMMUNITY.md).

The physical reference observation confirms an installed desktop working; it does not replay either installer, establish the original ISO, audit all account/cleanup boundaries, or certify Secure Boot, all hardware or games. Retained VM evidence separately shows media-detached UEFI boot and account checks passing, followed by a frozen desktop handoff after successful PAM authentication. Root cause remains unresolved. Do not repartition another disk or weaken package trust to work around that VM failure.

Read [known issues](KNOWN-ISSUES.md) and [release notes](RELEASE-NOTES-2026-11-05-v3.md). Founder Preview remains a preview, not a universal compatibility or production-security guarantee.
