# MI Linux testing program

**MI Linux 2027.1 Desktop and Server are Alpha 1 engineering previews.** Neither ISO is available for download. Each Debian Stable (Trixie) edition must qualify independently. Signed preview channel enrollment is closed. Do not switch a Founder system to Trixie or assume an alpha can upgrade to production without reinstalling.

## Choose a test

- **No installation:** review a guide, follow a task with a keyboard, or check whether the download page clearly distinguishes editions. Record the page, task and point of confusion.
- **Founder Preview 2026-12-12:** this experimental Debian Testing/Forky image is an offline refresh, not a fresh security rebuild. Read the [known issues](KNOWN-ISSUES.md) and [verify the ISO](VERIFY-DOWNLOAD.md). Stop on a mismatch. Start in a disposable VM or on spare hardware with no important data. [Writing a USB](CREATE-BOOTABLE-USB.md) erases it. Check the target and back up first.
- **2027.1 source:** follow the [isolated developer checks](../next/README.md) on a disposable builder. Record the exact commit. A package test is not a test of installed media.

## Record what happened

1. Note the edition, release, image SHA-256 or source revision, VM or hardware model, firmware mode and Secure Boot state. Do not change security settings just to obtain a pass.
2. Pick one task. For a desktop, check login, opening an application and keyboard navigation. For a server, distinguish local console access from remote access. For hardware, record each device separately.
3. Mark each step **passed**, **failed** or **not tested**. Include expected and actual behavior and the last responsive step. A live boot is not an installation, and a login prompt is not a usable session.
4. Installation is optional. Never install on a working system for a report. If using a disposable target, review the [installation guide](INSTALL.md), verify backups and confirm the destination before any write. Stop if uncertain. Record the installer, reboot without media and first login separately. Do not repeat a destructive failure.

## Share results safely

Search [existing issues](https://github.com/robertlmann02/mi-linux/issues) and [choose a form](https://github.com/robertlmann02/mi-linux/issues/new/choose) for a bug, installation problem, hardware result, usability concern, documentation correction or feature request. Report one topic at a time. Share only short, reviewed excerpts. Remove credentials, keys, names, paths, network identifiers, device serials and private content from text and screenshots. Never upload raw logs or disk images.

**Suspected vulnerability?** [Report it privately](https://github.com/robertlmann02/mi-linux/security/advisories/new). If unavailable, follow the [security policy](../SECURITY.md) without posting details publicly.

A report applies only to the tested build and environment. See [validation guidance](TESTING.md) and [2027.1 release criteria](../next/RELEASE.md) for the broader checks required before publication.
