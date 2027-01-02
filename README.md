<p align="center">
  <img src=".github/assets/mannindustries-logo.png" alt="Mann Industries logo" width="320">
</p>

# Welcome to MI Linux

**Mann Industries Linux**

**Your computer. Your choice.**

*A familiar desktop. A modern Linux foundation.*

Mann Industries develops MI Linux, an independent Debian-based operating system for personal computers and servers. [Choose an edition](https://mi-linux.mannindustries.org/download.html#engineering-preview) or explore the earlier [Founder Preview](#11-founder-preview).

## 1. Introducing MI Linux 2027.1

MI Linux 2027.1 Alpha 1 supports installation on compatible physical computers and in virtual machines. Both Desktop and Server are available now. We’re continuing to test hardware compatibility, performance and reliability.

Both editions use Debian 13 Stable (Trixie) and require a 64-bit Intel or AMD system with UEFI boot. Neither image includes non-free firmware. Check [device compatibility and known issues](https://mi-linux.mannindustries.org/known-issues.html#alpha) before installing.

- [Download Desktop](https://mi-linux.mannindustries.org/download.html#desktop) to try GNOME and check your devices before [installing with Calamares](https://mi-linux.mannindustries.org/install.html#desktop). The live account has administrator privileges. Save sensitive work for your own installed account.
- [Download Server](https://mi-linux.mannindustries.org/download.html#server) for a minimal command-line system. The [documented installation](https://mi-linux.mannindustries.org/install.html#server) uses a serial console at 115200 baud. Install security updates, including the kernel and `sudo`, and restart before opening services to the network.

Planning a production deployment? Test your applications, security updates and recovery process on a separate system first. Keep a verified backup and a plan to restore your previous setup.

Our [published installation results](https://mi-linux.mannindustries.org/release-notes.html) cover virtual machines. Both editions passed fresh installation, boot without the ISO, administrator login and isolated network checks. Server restarted with an updated kernel. Desktop offered no eligible security upgrades, so that test did not exercise package replacement. We’re still checking disk encryption and Secure Boot. See the [installation guide](https://mi-linux.mannindustries.org/install.html).

[Official Website](https://mi-linux.mannindustries.org/) · [Download](https://mi-linux.mannindustries.org/download.html) · [Releases](https://github.com/robertlmann02/mi-linux/releases) · [Testing guide](docs/testing-program.md) · [Support Development](https://buymeacoffee.com/robertlmann02)

---

For the Debian Stable editions, see [MI Linux 2027.1: shared Core, GNOME Desktop and headless Server](next/README.md). The Founder Preview download and its build instructions remain separate.

### Why MI Linux?

We believe that an operating system should work for you, allowing you to focus on what matters rather than adapting your workflow to unnecessary restrictions.

MI Linux is built around five core principles:

- Familiarity: An approachable computing environment that helps users feel comfortable from the start.
- Freedom: Greater flexibility in choosing applications, services, and how you use your computer.
- Simplicity: An emphasis on intuitive interfaces and straightforward everyday computing.
- Innovation: Continued development of modern desktop technologies and useful system enhancements.
- Transparency: Open development, accessible documentation, and honest communication about the project's progress.

Our goal is to create an operating system that feels personal, capable, and enjoyable to use.

## 2. MI Linux Desktop

[Desktop](https://mi-linux.mannindustries.org/desktop.html) builds on GNOME for everyday work, browsing and communication. The 2027.1 recipe includes Firefox ESR and Evolution. The following images show the earlier Founder-era desktop, not a verified 2027.1 installation.

![MI Linux desktop running on physical hardware](docs/assets/installed-desktop-2026-12.png)

MI Linux running on physical reference hardware, captured December 12, 2026.

The MI Linux desktop features a distinctive visual identity, a familiar bottom taskbar, an accessible application menu, and an organized workspace designed for everyday use.

### Desktop Demonstration

[Watch MI Linux in action — Desktop Demonstration](docs/assets/installed-desktop-demo-2026-12.mp4)

Explore the desktop, application navigation, system settings, file management, and productivity applications through a recording of an actual MI Linux installation.

The screenshots and demonstration represent an existing physical installation. Additional applications may have been installed separately and may not be included in the downloadable image.

For additional information, see the [Desktop Screenshot Documentation](docs/SCREENSHOTS.md).

## 3. MI Linux Server

[Server](https://mi-linux.mannindustries.org/server.html) is the headless edition. It boots to a text login without a graphical shell, SSH server or management console by default. Plan for local console access rather than assuming remote login is available.

## 4. Shared MI Linux Core

Desktop and Server share the Trixie package foundation and tooling for dependency checks, signed repository tests and advisory review. Core is not a separate ISO. A successful package build or live boot does not establish that either edition can install, update or recover safely.

## 5. Security and Privacy

See the [security overview](https://mi-linux.mannindustries.org/security.html) and [Security Policy](SECURITY.md). [Report vulnerabilities privately](https://github.com/robertlmann02/mi-linux/security/advisories/new), never in public issues.

### Privacy

The project does not operate its own operating system usage-tracking service.

Feedback and diagnostic reporting are user-initiated. Users are encouraged to review diagnostic information before sharing it publicly.

Third-party applications, browsers, online services, and software repositories may have their own data collection practices and privacy policies. See the [Privacy Policy](PRIVACY.md).

### Security

MI Linux prioritizes urgent security review separately from feature releases. No security support lifetime or response-time guarantee applies to preview media.

Because Founder Preview is based on Debian Testing, its upstream security support differs from Debian Stable. Delayed package snapshots can retain known vulnerabilities, and expedited security update delivery remains subject to infrastructure development and validation.

## 6. Software and Application Support

The following desktop software and compatibility notes describe the Founder recipe and development goals, not a package manifest for either 2027.1 edition.

### Everyday Productivity

The current MI Linux package selection includes applications and tools for work, education, communication, and entertainment.

| Application | Purpose |
| --- | --- |
| Firefox ESR | Web browsing with extended support |
| ONLYOFFICE | Documents, spreadsheets, and presentations |
| Evolution | Email, calendars, contacts, and tasks |
| GNOME Files | File and folder management |
| GNOME Software | Application discovery and management |
| Flatpak | Access to additional desktop applications |
| Multimedia Tools | Music, video, and digital media |

### MI Settings

MI Settings brings system information and supported desktop preferences together through a consistent MI Linux interface. The December 12 Founder Preview includes the refreshed interface; supported actions and information-only categories are documented separately.

It complements GNOME Settings, providing a convenient starting point for personalization and system management. Some categories currently provide information-only views, with additional configuration capabilities planned as development progresses.

### MI Update Manager

MI Update Manager is being developed to simplify system maintenance through an approachable interface that provides greater visibility into software updates and system changes.

Its development is aligned with the MI Linux release-channel strategy.

### MI Welcome

MI Welcome helps users become familiar with their operating system, discover available resources, explore desktop capabilities, and access useful documentation.

### Personalization

MI Linux embraces individuality through:

- Distinctive desktop themes and wallpapers.
- Custom boot and shutdown artwork.
- Flexible desktop layouts.
- Application and workspace customization.
- A consistent Mann Industries visual identity.

### Flexible Software Choices

MI Linux follows a software distribution approach centered on Debian packages and Flatpak, without requiring Snap or a mandatory online account.

Custom MI applications and desktop enhancements continue to evolve. Availability and functionality may vary between the current source code and published releases.

For detailed application capabilities, see [MI Settings](docs/MI-SETTINGS.md) and [System Architecture](docs/ARCHITECTURE.md).

### Linux Gaming

The current package recipe incorporates technologies and utilities that provide a foundation for Linux gaming, including:

- Mesa graphics technologies.
- Vulkan graphics support.
- GameMode performance optimization.
- MangoHud performance monitoring.
- Game controller support components.

Optional gaming platforms, including Steam and Proton, offer additional opportunities to explore Linux gaming.

### Android Applications

Waydroid is part of the project's application compatibility direction, with the goal of extending the desktop experience through Android applications.
Integration and compatibility remain subject to development and validation.

### Windows Applications and Games

MI Linux supports the broader Linux compatibility ecosystem as a development direction, including technologies that can help users access selected Windows applications and games.

Compatibility varies by application, graphics hardware, anti-cheat requirements, and supporting software. See the [Gaming Guide](docs/GAMING.md).

## 7. Development and Release Status

Desktop and Server are at **Alpha 1**. Each edition must pass its own [release checks](next/RELEASE.md) before it advances through **Alpha 2 → Beta 1 → Beta 2 → Release Candidate (RC) → Stable**. A failed check holds that edition back. A quarterly review does not authorize publication.

## 8. Downloads and Verification

**2027.1 Public Alpha:** [Signed checksums, sources, software inventories and verification steps](https://mi-linux.mannindustries.org/download.html#alpha-verify). Development fingerprint: `529F B742 F3CA 7174 D028 D8F9 7E39 7368 006F 928A`. Confirm it independently with Mann Industries. Verify the signature on your edition’s checksum list, then check the exact ISO filename and hash. Stop if either check fails. Use the edition-specific SOURCES.tar in addition to this repository.

**Founder Preview 2026-12-12 only.** This is an offline refresh, not a fresh security rebuild. Read the [Founder warnings](#11-founder-preview) before downloading. If the size or checksum differs, stop and do not boot or write the image.

### Official Download Locations

- [MI Linux Download Page](https://mi-linux.mannindustries.org/download.html)
- [Download Founder Preview ISO](https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso)
- [GitHub Founder Preview Release](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212)
- [Mann Industries Website](https://mannindustries.org/mi-linux/)

### Image Information

| Property | Value |
| --- | --- |
| Filename | `mi-linux-forky-founder-amd64.iso` |
| Architecture | AMD64 |
| File Size | 3,055,550,464 bytes |
| Approximate Download Size | 3.06 GB |
| Image Format | ISO |

### SHA-256 Checksum

```text
be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09
```

Verifying the checksum helps confirm that the downloaded file matches the published image and has not been corrupted during transfer.

Use the [Download Verification Guide](docs/VERIFY-DOWNLOAD.md) for instructions on Windows, macOS, and Linux, including signature verification where available.

Checksum verification establishes file integrity; it does not independently establish system security or hardware compatibility.

## 9. Installation and System Requirements

For Alpha 1, follow the [installation guide](https://mi-linux.mannindustries.org/install.html). Verify your backup and identify the target disk by model and capacity. Stop if you’re unsure which disk will be erased. We’re still measuring minimum memory and storage requirements.

### Founder Preview requirements and USB instructions

The following recommendations provide a practical starting point for evaluating the Founder Preview. They do not define 2027.1 Desktop or Server requirements.

| Component | Suggested Configuration | Preferred Configuration |
| --- | --- | --- |
| Processor | 64-bit Intel or AMD | Modern multi-core processor |
| Memory | 8 GB RAM | 16 GB RAM or more |
| Internal Storage | 128 GB | 500 GB or more |
| Installation Media | 16 GB USB drive | 32 GB USB drive or larger |
| Graphics | Compatible Intel, AMD, or NVIDIA hardware | Modern supported graphics hardware |
| Network | Internet access recommended | Broadband connection |

These specifications are project recommendations rather than certified minimum requirements.

The Founder image targets x86-64 systems and does not support ARM or Apple Silicon as a native installation image.

Hardware compatibility varies depending on the computer, firmware, graphics hardware, and connected devices.

See [System Requirements](docs/REQUIREMENTS.md) and [Hardware Compatibility](docs/HARDWARE.md) for additional guidance.

You can explore MI Linux using a bootable USB drive before deciding whether to install it.

### Try MI Linux

1. Download the Founder Preview ISO.
2. Verify the downloaded image.
3. Create a bootable USB drive using the recommended instructions.
4. Restart your computer and select the USB drive from its boot menu.
5. Explore the live desktop environment.
6. Check that your display, keyboard, network, audio, and other important devices function correctly.

Creating bootable installation media erases the selected USB drive. Confirm the correct device before proceeding.

### Installing MI Linux

If you decide to install the Founder Preview, back up your important files and carefully review the installation instructions before making changes to your computer.

Always confirm the destination drive before starting an installation.

Helpful resources:

- [Beginner's Getting Started Guide](docs/GETTING-STARTED.md)
- [Create a Bootable USB Drive](docs/CREATE-BOOTABLE-USB.md)
- [Installation Guide](docs/INSTALL.md)

### Hardware Compatibility

Development and testing focus on modern Intel, AMD, and NVIDIA hardware, along with commonly used peripherals and desktop computing devices.

Graphics drivers, proprietary components, and individual game compatibility depend on the hardware and software configuration.

## 10. Updates and Release Channels

Alpha 1 [updates are manual](https://mi-linux.mannindustries.org/updates.html). Check after installation and regularly afterward. We’re testing an optional signed APT channel. Only the channel package itself has been upgraded in isolated tests. Enrollment is closed. A later release may require a fresh installation.

See the [maintenance schedule](https://mi-linux.mannindustries.org/roadmap.html) for quarterly reviews. Urgent security issues are reviewed as they arise.

The Founder and Tester channels below describe the Forky update design, not the Trixie preview. Do not mix their repositories. A direct upgrade from Founder Preview to 2027.1 hasn’t been verified.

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

## 11. Founder Preview

The Founder Preview introduces the MI Linux desktop experience and provides an opportunity for early adopters to explore the operating system and participate in its development.

| Release Information | Details |
| --- | --- |
| Edition | Founder Preview 2026-12-12 |
| Build Date | December 12, 2026 |
| Release Date | December 12, 2026 (US Eastern) |
| Foundation | Debian Testing/Forky |
| Desktop Environment | GNOME |
| Architecture | AMD64 / x86-64 |
| Release Status | Experimental Preview |

### Physical Hardware Experience

MI Linux has been successfully installed on physical hardware and is used daily by the project maintainer. The physical reference system has also undergone an independent inspection.

These results represent an important development milestone and demonstrate the progress of the MI Linux desktop experience.
The original installation media and installer path used for the reference system could not be conclusively established.

### Preview Considerations

The current release remains intended for evaluation and early adoption.

**Current release notice — December 13, 2026:** the maintainer reports the earlier system and desktop issues resolved. Revalidation of the historical November-image VM desktop transition against the December 12 image remains pending, not a confirmed current failure or verified resolution. See the [release status and evidence limits](docs/KNOWN-ISSUES.md).

**Status: Resolved** — [wallpaper synchronization retirement (#1)](https://github.com/robertlmann02/mi-linux/issues/1) and [approved boot/shutdown artwork (#2)](https://github.com/robertlmann02/mi-linux/issues/2) are addressed in Founder Preview **2026-12-12**. Read the [technical resolution record](docs/RESOLVED-ISSUES.md) for causes, corrections, component versions and validation results. These are completed corrections, not current limitations; the separate historical VM desktop transition remains pending validation.

Broader hardware compatibility, Secure Boot, installer validation, and update delivery require additional testing.

The downloadable image includes a Debian-based graphical installer and a separate Calamares installation option. Both installation paths remain subject to further validation.

The December 12 image is an offline refresh of the historical November 5 base, not a fresh security rebuild. It adds a visible Install MI Linux desktop launcher, opaque desktop surfaces with blur disabled, and adaptive original boot/shutdown artwork with proportional GRUB padding. The maintainer tested this exact image from USB and approved publication; this does not establish a newly tested installed system. Subsequent source changes do not automatically modify the image.

We recommend evaluating MI Linux on spare hardware or within an appropriate test environment before relying on it as your primary operating system.

For detailed release information:

- [Release Notes](docs/RELEASE-NOTES-2026-12-12.md)
- [Physical Hardware and Virtual Machine Validation](docs/BARE-METAL-VALIDATION.md)
- [Known Issues](docs/KNOWN-ISSUES.md)
- [Historical Published Image Audit](docs/IMAGE-AUDIT-2026-12-11.md)

## 12. Documentation and Resources

The MI Linux documentation provides resources for new users, experienced Linux enthusiasts, testers, and developers.

### User Resources

- [Documentation Index](docs/README.md)
- [Frequently Asked Questions](docs/FAQ.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

### Developer Resources

- [System Architecture](docs/ARCHITECTURE.md)
- [Building MI Linux](docs/BUILDING.md)
- [Testing and Release Validation](docs/TESTING.md)
- [Release Checklist](docs/RELEASE-CHECKLIST.md)
- [Changelog](CHANGELOG.md)

### Source and Distribution Information

- [Corresponding Source Documentation](docs/CORRESPONDING-SOURCE-2026-12-12.md)

These resources provide additional technical information without requiring users to understand the internal development process before exploring MI Linux.

## 13. Development Roadmap

The [2027.1 roadmap](https://mi-linux.mannindustries.org/roadmap.html) covers the shared Core and independent Desktop and Server qualification. Server testing focuses on console access, networking, service defaults and recovery after reboot.

Our development priorities include:

### Desktop Innovation

- Expand the capabilities of MI Settings.
- Introduce additional desktop management and personalization features.
- Enhance accessibility and usability.
- Refine the overall visual experience.

### Installation and Reliability

- Improve installer consistency and recovery options.
- Complete hash-bound compatibility and desktop-transition revalidation.
- Expand physical hardware validation.
- Strengthen release acceptance and system reliability.

### Application and Gaming Compatibility

- Advance Android application integration.
- Expand gaming platform compatibility.
- Evaluate additional productivity and entertainment capabilities.
- Improve peripheral and graphics hardware support.

### System Infrastructure

- Complete release-channel validation.
- Refine signed package distribution.
- Expand automated testing and build traceability.
- Improve system maintenance and recovery capabilities.
- Complete outstanding licensing and corresponding-source requirements.

Development priorities evolve based on testing results, upstream software changes, available resources, and community feedback.

The project aims to evaluate release candidates quarterly, with publication determined by readiness rather than fixed deadlines.

Explore the [MI Linux Development Roadmap](ROADMAP.md) for detailed milestones and development priorities.

## 14. Community and Contributions

MI Linux welcomes participation from users of all experience levels. Start with the [testing program](docs/testing-program.md), improve documentation, contribute code or suggest a feature.

Search [GitHub Issues](https://github.com/robertlmann02/mi-linux/issues) before [choosing a report form](https://github.com/robertlmann02/mi-linux/issues/new/choose) for bugs, installation, hardware, usability, documentation or feature requests.

When reporting an issue, include relevant release information, hardware details, and steps to reproduce the problem. Avoid publishing personal information, credentials, or unredacted diagnostic logs.

Report security vulnerabilities privately using the [Security Policy](SECURITY.md).

Before contributing, please review:

- [Community Guide](docs/COMMUNITY.md)
- [Contribution Guidelines](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## 15. Support the Project

MI Linux is independently developed and maintained by Mann Industries.

Developing and maintaining an operating system requires time, testing resources, infrastructure, hosting, and access to a variety of hardware.

If you enjoy MI Linux and would like to support its continued development, voluntary contributions are always appreciated.

### Support Development

[Support MI Linux on Buy Me a Coffee](https://buymeacoffee.com/robertlmann02)

Contributions can help support:

- Software development.
- Hosting and download infrastructure.
- Hardware compatibility testing.
- Development and testing equipment.
- Documentation and community resources.

Financial contributions are entirely optional and do not purchase a support contract or guarantee release dates.

You can also support MI Linux by sharing the project, providing constructive feedback, reporting issues, and contributing your knowledge.

For additional information, see [Support Options](docs/SUPPORT.md).

Thank you for being part of the MI Linux journey.

## 16. Licensing and Acknowledgments

MI Linux brings together independently developed software and components from the broader open-source community.

### Software Licensing

| Component | License |
| --- | --- |
| Original MI-owned code, configuration, packaging, and project-owned public-key material | GPL-3.0-only |
| MI Settings | GPL-3.0-or-later |
| Build Scripts | GPLv3 |
| Documentation | CC BY-SA 4.0 |
| Third-Party Components | Respective upstream licenses |

Detailed licensing information:

- [MI-Owned Components License](LICENSES/MI-OWNED-COMPONENTS-GPL-3.0.txt)
- [Build Scripts License](LICENSES/BUILD-SCRIPTS-GPL-3.0.txt)
- [Documentation License](LICENSES/DOCUMENTATION-CC-BY-SA-4.0.txt)

Third-party software retains its applicable copyright notices, licensing terms, and redistribution requirements.

The availability of project source code does not establish complete corresponding-source coverage for every component in a historical ISO. Refer to the [corresponding-source documentation](docs/CORRESPONDING-SOURCE-2026-12-12.md) for additional information regarding redistribution and reproducibility.

### Mann Industries Branding

The MI Linux and Mann Industries names, logos, wallpapers, boot artwork, and associated visual identity are owned by Mann Industries and remain **All Rights Reserved / Mann Industries-owned** under the project's branding rights.

Unofficial remixes must remove protected Mann Industries and MI Linux branding as required by the applicable branding policy and must not represent themselves as official MI Linux releases.

These branding requirements are separate from the rights granted under applicable software licenses.

See [Branding Rights](BRANDING-RIGHTS.md) for additional information.

### Acknowledgments

MI Linux benefits from the work of the Debian, GNOME, Linux kernel, and broader open-source communities.

We recognize the developers, contributors, maintainers, and organizations whose work makes projects like MI Linux possible.

MI Linux is an independent operating system project and is not an official product of, or endorsed by, Debian, GNOME, or other upstream projects.

---

<p align="center">
  <strong>MI Linux</strong><br>
  Developed and maintained by Mann Industries
</p>

<p align="center">
  <strong>Your computer. Your choice.</strong>
</p>

<p align="center">
  Explore. Experience. Make it yours.
</p>

<p align="center">
  <a href="https://mi-linux.mannindustries.org/">Official Website</a> ·
  <a href="https://github.com/robertlmann02/mi-linux/releases">Downloads</a> ·
  <a href="https://github.com/robertlmann02/mi-linux/issues">Community Feedback</a> ·
  <a href="https://buymeacoffee.com/robertlmann02">Support Development</a>
</p>
