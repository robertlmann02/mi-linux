<p align="center"><img src=".github/assets/mannindustries-logo.png" alt="Mann Industries logo" width="320"></p>

# MI Linux

**Mann Industries Linux** · Maintained by **Mann Industries**

**Your computer. Your choice.**

*A familiar desktop. A modern Linux foundation.*

**Founder Preview:** the maintainer has successfully installed MI Linux on
physical hardware and uses it daily. The installed physical reference system has
also been independently inspected. A separate tested VM configuration encountered
a desktop handoff freeze; that is not evidence that physical installations are broken.
[Physical and VM results](docs/BARE-METAL-VALIDATION.md).

[Website](https://mi-linux.mannindustries.org/) · [Download & verify](https://mi-linux.mannindustries.org/download.html) · [Releases](https://github.com/robertlmann02/mi-linux/releases) · [Known issues](docs/KNOWN-ISSUES.md) · [Getting started](docs/GETTING-STARTED.md) · [Feedback](https://github.com/robertlmann02/mi-linux/issues) · [Contribute](CONTRIBUTING.md) · [Support development](https://buymeacoffee.com/robertlmann02)

## 1. Overview

MI Linux is a desktop operating system project built around Debian Testing/Forky
and GNOME. Its aim is a familiar menu and bottom taskbar, everyday applications,
clear update choices, and public documentation of what works and what does not.
It is intended for people exploring Linux, including those moving from Windows
or macOS. Founder Preview is available to try and install, with documented
physical-system observations and remaining hardware and VM testing limits.

An **ISO** is the downloadable system image. A **live USB** lets you try that image
without installing it to your computer's internal drive. Writing the USB still
erases the USB drive, so choose it carefully.

## 2. Why MI Linux?

The project aims to make a Linux desktop approachable without hiding its foundations:

- A familiar starting point: a menu, taskbar, and selected everyday apps.
- User choice: optional software rather than a required online service account.
- A curated update model rather than an unreviewed move to every new Testing package.
- Open build recipes, candid release notes, and feedback that helps set priorities.

These are product goals, not evidence that this preview has passed stability,
security, installation, or hardware certification.

## 3. Screenshots

![Installed MI Linux GNOME Wayland desktop on physical reference hardware, captured December 12, 2026](docs/assets/installed-desktop-2026-12.png)

**A real installed MI Linux desktop, captured December 12, 2026.** The screenshot
shows the reference system's existing wallpaper, branding, taskbar and desktop icons;
no generated interface or replacement artwork was added. It is an existing physical
installation, not a screenshot of a newly rebuilt ISO. [Capture provenance](docs/SCREENSHOTS.md).

[Watch the real desktop demo — MP4, 2 minutes](docs/assets/installed-desktop-demo-2026-12.mp4).
The recording shows desktop navigation and application windows on that
physical installation, including Settings, Files, Evolution, Welcome and MI Settings.
Local account, network/device details and personal usage statistics are masked
for privacy. Additional user-installed apps are visible; this is not a benchmark
or a claim that every listed game ships in the ISO.

## 4. Current status

| Track | What it means |
|---|---|
| Download | **Founder Preview 2026-11-05 v3**, built **November 5, 2026**, released **December 5, 2026**. Image bytes unchanged by newer documentation. |
| Physical reference | Successfully installed on physical hardware and used daily by the maintainer; an installed NVMe-based MI Linux GNOME/Wayland session independently inspected. Exact original installation-media provenance was not recovered. |
| VM issue | Installed UEFI boot and account audit passed separately; desktop handoff **failed in the tested VM configuration** after PAM authentication. |
| Coverage limits | Secure Boot, broad hardware compatibility, per-application installed-session acceptance, and complete late installer cleanup evidence remain separate checks. |
| Current source | Recipe/package work can be newer than the ISO. Wallpaper synchronization is retired in the newer source; that does **not** alter the historical image. |
| Further validation | Repeatable installer-path checks, tested update delivery, broader hardware coverage, and accepted replacement media remain release gates. |

The public ISO has **two installer paths**: a boot-menu Debian-based graphical
installer with documented MI component modifications, and a separate Calamares
desktop path. The physical reference inspection did not replay either installer
or establish its original installer-path provenance. The
[December 11 exact-image audit](docs/IMAGE-AUDIT-2026-12-11.md) corrects earlier
claims that Calamares was absent or the engine wholly stock. [Release notes](docs/RELEASE-NOTES-2026-11-05-v3.md)
retain the detailed passed, failed, and incomplete checks.

## 5. Features and direction

The [current package recipe](config/package-lists/mi-linux-base.list.chroot) selects
a GNOME desktop, taskbar/menu extensions, Firefox ESR, ONLYOFFICE, Evolution,
GNOME Software/Flatpak components, and media tools. MI Linux also has Welcome,
Update Manager, and an initial MI Settings app in source.

**Presence in source is not a tested feature in the download.** MI Settings is not
a full GNOME Settings replacement; several categories are read-only. The separate
desktop-policy model is proposal-only, not an installed background service.
See [architecture](docs/ARCHITECTURE.md) and [MI Settings scope](docs/MI-SETTINGS.md).

## 6. Requirements

- **Architecture:** 64-bit x86 PCs (`amd64` / `x86_64`). This is not an ARM or Apple Silicon image.
- **Evaluation guidance:** 8 GB RAM, with 16 GB preferred; a disposable USB of 16 GB or larger.
- **Installation planning:** 128 GB internal storage, with 500 GB preferred; back up important data and confirm the target drive before installing.
- **Firmware and devices:** compatibility must be tested on your own spare/test hardware. Secure Boot remains unverified.

These are project targets, not measured minimums or a certified hardware list.
Read [requirements](docs/REQUIREMENTS.md) and [hardware reporting](docs/HARDWARE.md).

## 7. Download and verification

Try the live session before installation to check your hardware. Back up important
data, verify the image, and read the [installation guidance](docs/INSTALL.md) and
[VM-specific known issue](docs/KNOWN-ISSUES.md).

Use the [download page](https://mi-linux.mannindustries.org/download.html) or the
[existing prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105).
The [Mann Industries website alias](https://mannindustries.org/mi-linux/) is also available.

| Identity | Expected value |
|---|---|
| Image | `mi-linux-forky-founder-amd64.iso` |
| Exact size | **3,011,379,200 bytes** |
| SHA256 | `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b` |

[Verification instructions](docs/VERIFY-DOWNLOAD.md) cover Windows, macOS, Linux,
and signatures when supplied. A checksum match checks the file's bytes; it does
not prove desktop stability, installation readiness, or the absence of vulnerabilities.
The December publication was not a fresh security rebuild.

## 8. Getting started

1. Read the [known issues](docs/KNOWN-ISSUES.md).
2. Download and [verify the image](docs/VERIFY-DOWNLOAD.md).
3. [Create a bootable USB](docs/CREATE-BOOTABLE-USB.md), checking the target before erasing it.
4. Try the **live session** to check your display, keyboard, network and other devices.
5. For installation, follow the [installation guide](docs/INSTALL.md), with a backup and a carefully identified destination drive.
6. [Share a redacted report](docs/COMMUNITY.md), distinguishing physical hardware from a VM.

Start with the [beginner guide](docs/GETTING-STARTED.md) and
[physical-system evidence](docs/BARE-METAL-VALIDATION.md).

## 9. Gaming and hardware

The recipe includes graphics/gaming support components such as Mesa Vulkan,
GameMode, MangoHud, and controller rules. Steam and other game launchers are optional
directions, not a guarantee that a game works. Windows-game compatibility,
anti-cheat, proprietary drivers, and Waydroid need separate validation.
No FPS, universal GPU support, or gaming-ready claim is made.
See [gaming](docs/GAMING.md) and [hardware](docs/HARDWARE.md).

## 10. Privacy and security

MI Linux's policy is user-initiated feedback and no MI Linux usage-tracking
service. That is not a claim that every browser, store, upstream package, website,
or optional service makes no network requests or collects no data.
Read [Privacy](PRIVACY.md) before sharing diagnostics or signing into services.

Debian Testing does not have the same security support as Debian Stable.
A delayed snapshot can retain known vulnerabilities. **Security fixes should
receive expedited review, separately from the roughly six-month feature cadence**;
this policy is not a promise of working end-to-end delivery. See [Security](SECURITY.md)
and [update policy](docs/UPDATES.md), including the official Debian security reference.

## 11. Updates

Founder is the intended default curated channel; Tester is an opt-in development
channel. A signed repository, source change, package upload, ISO, and tested client
upgrade are different deliverables. None automatically proves the others.
Do not switch repositories or force upgrades to work around the unresolved
VM-specific desktop freeze. [Update guidance](docs/UPDATES.md) explains the limits
and older updater transition.

## 12. Documentation

The [documentation index](docs/README.md) groups beginner guides, troubleshooting,
privacy/security, contributor references, and release evidence.

- [FAQ](docs/FAQ.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Build guide](docs/BUILDING.md) · [Architecture](docs/ARCHITECTURE.md)
- [Testing and release gates](docs/TESTING.md) · [Changelog](CHANGELOG.md)
- [Historical corresponding-source coverage](docs/CORRESPONDING-SOURCE-2026-11-05-v3.md)

## 13. Community and contributions

Use [GitHub Issues](https://github.com/robertlmann02/mi-linux/issues) for bugs,
hardware reports, and feature requests. Include the image hash and whether the
report concerns a live session, installation experiment, or current source.
Read [Contributing](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
For sensitive reports, use the [security reporting guidance](SECURITY.md) instead of
publishing exploit details or personal logs.

## 14. Roadmap

Priority is evidence before expansion: investigate the VM-specific desktop failure, complete
installer/cleanup and update-path validation, verify source/licensing coverage,
then broaden hardware and application tests. Quarterly candidates are a planning
cadence, not a release guarantee. [Roadmap](ROADMAP.md) lists gates without invented dates.

## 15. Support the project

[Support development through the original Buy Me a Coffee page](https://buymeacoffee.com/robertlmann02).
Contributions can help with development, hosting, bandwidth, and test hardware.
Donations are optional and do not buy a support contract or change preview readiness.
Documentation fixes and careful test reports help too. [Support options](docs/SUPPORT.md).

## 16. Licenses and branding

- Original MI-owned code, configuration, packaging and project-owned public-key
  material: [GPL version 3 only](LICENSES/MI-OWNED-COMPONENTS-GPL-3.0.txt),
  authorized by the project owner on December 12, 2026. MI Settings retains GPL-3+.
- Build scripts retain [GPLv3](LICENSES/BUILD-SCRIPTS-GPL-3.0.txt).
- Documentation: [CC BY-SA 4.0](LICENSES/DOCUMENTATION-CC-BY-SA-4.0.txt).
- MI Linux/Mann Industries names, logos, wallpapers, boot art, and visual identity:
  **All Rights Reserved / Mann Industries-owned**, under [Branding Rights](BRANDING-RIGHTS.md).
- Third-party packages keep their own licenses and notices. A source repository
  does not imply complete corresponding source for every ISO component.

Unofficial remixes must remove MI Linux/Mann Industries branding and must not
present themselves as official builds. Preserve upstream notices. Read
[source coverage and remaining gaps](docs/CORRESPONDING-SOURCE-2026-11-05-v3.md)
before making redistribution or reproducibility claims.