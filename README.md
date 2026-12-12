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

## 5. Features and Desktop Experience

MI Linux brings together the flexibility of Linux, the familiarity of a traditional desktop, and the convenience of modern applications. Designed around simplicity, productivity, personalization, and user choice, MI Linux aims to deliver an enjoyable computing experience for beginners, enthusiasts, professionals, and gamers alike.

### A Familiar and Intuitive Desktop

Built around GNOME, MI Linux combines a modern desktop environment with a familiar application menu, bottom taskbar, and customizable workspace.

Whether you are discovering Linux for the first time or transitioning from Windows or macOS, MI Linux is designed to help you feel comfortable from the start.

### Everyday Productivity

MI Linux's software selection is designed to support everyday computing, with applications and tools for work, education, communication, and entertainment.

- Firefox ESR — Reliable web browsing with extended support.
- ONLYOFFICE — Create and edit documents, spreadsheets, and presentations.
- Evolution — Manage email, calendars, contacts, and tasks.
- GNOME Software and Flatpak — Discover and install additional applications.
- Multimedia Tools — Enjoy music, videos, and other digital content with VLC and Rhythmbox.

### MI Settings (In Development)

MI Settings provides a centralized interface for viewing system information and managing supported desktop preferences through a consistent MI Linux experience. The Founder Preview includes an early version, with interface and usability improvements continuing in the current source.

Designed to complement GNOME Settings, it brings together system information, personalization, and supported configuration options in an approachable interface.

Some categories currently provide information-only views, with expanded configuration capabilities and centralized desktop management planned for future releases. Explore the [MI Settings capabilities and controls](docs/MI-SETTINGS.md) and the proposed [desktop-policy architecture](docs/ARCHITECTURE.md).

### MI Update Manager

MI Update Manager is designed to make system and software maintenance straightforward and accessible.

The MI Linux [curated update strategy](docs/UPDATES.md) aims to balance access to modern software with compatibility and reliability, while prioritizing timely security remediation.

Development focuses on providing users with greater visibility and control over their system updates.

### MI Welcome

MI Welcome is designed to help users get started, discover useful applications, explore desktop features, access documentation, and become familiar with the MI Linux experience.

Our goal is to make the transition to Linux as straightforward and enjoyable as possible. The [Getting Started guide](docs/GETTING-STARTED.md) introduces the desktop and everyday workflows.

### Designed with Gaming in Mind

MI Linux is being developed with modern Linux gaming in mind. Its software selection includes:

- Mesa graphics drivers
- Vulkan graphics components
- GameMode
- MangoHud

Optional Steam and Proton setup and continued integration for modern graphics and gaming hardware are part of the project's gaming direction. The project aims to provide a flexible gaming foundation, with optional gaming platforms and continued improvements to hardware and software compatibility. See the [gaming guide](docs/GAMING.md) for setup scope and compatibility details.

### Android Application Integration (Planned)

MI Linux aims to extend the traditional desktop experience through Android application integration using Waydroid.

This initiative is intended to give users greater flexibility in how they access their favorite applications, bringing Linux and Android experiences closer together as integration and compatibility testing progress. Follow the [Waydroid integration plan](docs/WAYDROID.md) for its current development scope.

### Personalization and User Choice

Your computer should reflect your preferences.

MI Linux embraces personalization through supported desktop layout options, visual themes, wallpapers, application choices, and system preferences.

- A distinctive MI Linux visual identity.
- Custom desktop and boot artwork.
- Desktop personalization tools.
- Debian packages and Flatpak application support.
- No required online account for the desktop.
- No mandatory Snap ecosystem.

MI Linux is designed to give users the freedom to choose how their computer looks, feels, and works.

### Privacy-Conscious Design

MI Linux follows a design philosophy centered on transparency, user control, and respect for personal information.
The project does not operate its own desktop usage-tracking service and encourages informed choices when using third-party applications and online services. The [privacy policy](PRIVACY.md) explains these choices in more detail.

Security, privacy, and responsible software maintenance remain important priorities throughout development.

### Built on a Modern Linux Foundation

Based on Debian Testing/Forky, MI Linux brings together modern Linux technologies, established open-source software, and independently developed desktop enhancements.

Development focuses on delivering a cohesive desktop experience while maintaining transparency about software compatibility, system updates, and release quality.

### Open Development and Community

MI Linux is developed openly by Mann Industries, with a commitment to transparency, continuous improvement, and community participation.

We welcome feedback, ideas, bug reports, and contributions from users of all experience levels. The [community guide](docs/COMMUNITY.md) and [contribution guide](CONTRIBUTING.md) explain how to take part.

Whether you are a longtime Linux enthusiast or someone exploring Linux for the first time, your experience can help shape the future of MI Linux.

### Continuing Innovation

MI Linux is an actively developed operating system. New capabilities, desktop enhancements, and system management tools are introduced as development and validation progress.

The Founder Preview provides an early opportunity to explore the MI Linux experience and participate in shaping its future.

Feature availability varies by release. New capabilities become available following integration and testing. Please refer to the [release notes](docs/RELEASE-NOTES-2026-11-05-v3.md) and [project documentation](docs/README.md) for current availability, compatibility, and development progress.

---

Your computer. Your choice. Your MI Linux experience.

Explore. Experience. Make it yours.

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

## 11. System Updates and Release Channels

MI Linux is designed around a curated update strategy that balances modern software, system reliability, security, and user choice.

Rather than immediately adopting every new package introduced through Debian Testing, MI Linux aims to provide a more considered update experience through structured testing, compatibility evaluation, and controlled release management.

### Founder Channel

The Founder Channel is designed to be the default update channel for MI Linux users who prefer a more consistent and predictable desktop experience.

Its intended benefits include:

- Curated and evaluated software updates.
- Greater emphasis on system compatibility and reliability.
- A curated feature baseline roughly six months behind routine Debian Testing changes.
- Reduced exposure to disruptive upstream changes.
- A consistent desktop and application experience.

The Founder Channel is intended for everyday computing, productivity, entertainment, and gaming. Candidate planning follows the [quarterly update policy](docs/QUARTERLY-ROLLING-RELEASE.md), with publication determined by testing and release readiness.

### Tester Channel

The Tester Channel is an optional development channel intended for enthusiasts, developers, and users who enjoy exploring newer technologies.

Its intended benefits include:

- Earlier access to emerging features.
- Newer software and system components.
- Opportunities to evaluate upcoming desktop improvements.
- Participation in testing and shaping future releases.

Users choosing the Tester Channel should be comfortable with the possibility of unexpected software behavior as development progresses.

### Security Updates

Security is an important part of the MI Linux update philosophy.

Security fixes and critical vulnerability remediation are intended to receive expedited evaluation independently of the regular feature update cycle.

The goal is to balance system protection with compatibility and reliability without unnecessarily delaying important security fixes.

### MI Update Manager

MI Update Manager is being developed to provide an approachable interface for managing system and application updates.

Development priorities include:

- Clear and informative update notifications.
- Straightforward software maintenance.
- Visibility into available updates.
- Meaningful update descriptions.
- Greater control over the update experience.
- Integration with MI Linux release channels.

### Our Update Philosophy

MI Linux believes that users should have meaningful control over when and how their computers evolve.

Our approach prioritizes transparency, informed choices, compatibility, and responsible software maintenance while continuing to benefit from the innovation of the Debian ecosystem.

The curated update infrastructure and release-channel delivery are undergoing continued development and validation. Consult the current update guidance before changing repositories or performing major system upgrades.

For additional information, see:

- [System Update Policy](docs/UPDATES.md)
- [Security Policy](SECURITY.md)
- [Development Roadmap](ROADMAP.md)

Modern software. Thoughtful updates. Greater user control.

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