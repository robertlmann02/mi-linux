# MI Linux testing program

MI Linux 2027.1 Alpha 1 is available for Desktop and Server. Download the edition you want to test, verify the ISO and follow its installation guide. We welcome results from compatible physical computers and virtual machines. Include your edition, build, hardware model or VM settings, installation method, expected result and what happened. Remove account names, serial numbers, credentials and other private details.

## Choose a test

Both editions require a 64-bit Intel or AMD system with UEFI boot. [Verify your download](https://mi-linux.mannindustries.org/download.html#alpha-verify) using the signed checksum list for your edition. Stop if the signature or checksum fails. Check [known issues](https://mi-linux.mannindustries.org/known-issues.html#alpha) before installing.

- [Download Desktop](https://mi-linux.mannindustries.org/download.html#desktop) · [Installation guide](https://mi-linux.mannindustries.org/install.html#desktop). Try GNOME and check your display, sound, Wi-Fi and peripherals. The live account has administrator privileges. Avoid sensitive work in that session.
- [Download Server](https://mi-linux.mannindustries.org/download.html#server) · [Installation guide](https://mi-linux.mannindustries.org/install.html#server). Check access to a serial console at 115200 baud for the documented minimal installation. The ISO needs kernel and `sudo` security updates. Keep services isolated until you’ve updated and restarted.
- **No installation:** review a guide, follow a task with a keyboard, or check whether the download page clearly distinguishes editions. Record the page, task and point of confusion.

Back up your data and verify that you can restore it. On physical hardware, check storage and network detection and confirm the destination drive by model and capacity. Stop if you’re unsure which drive will be erased. In a VM, use a new blank virtual disk. Our published VM tests used Secure Boot off inside the guest. Leave the physical computer’s firmware settings unchanged.

Install offline. After restarting without the ISO, use an isolated network that permits outbound [manual updates](https://mi-linux.mannindustries.org/updates.html). Review the changes, install updates and restart before allowing incoming connections.

## Record what happened

1. Note the test date, image SHA-256 or source revision, boot method, firmware mode and Secure Boot state.
2. Pick one task. For a desktop, check login, opening an application and keyboard navigation. For a server, distinguish local console access from remote access. For hardware, record each device separately.
3. Mark each step **passed**, **failed** or **not tested**. Include expected and actual behavior and the last responsive step. A live boot is not an installation, and a login prompt is not a usable session.
4. Record the installer, reboot without media, first login and updates separately. If no updates were offered, say so. Do not repeat a destructive failure.

## Share results safely

Search [existing issues](https://github.com/robertlmann02/mi-linux/issues) and [choose a form](https://github.com/robertlmann02/mi-linux/issues/new/choose) for a bug, installation problem, hardware result, usability concern, documentation correction or feature request. Report one topic at a time. Share only short, reviewed excerpts. Remove keys, paths, network identifiers and private content from text and screenshots. Never upload raw logs or disk images.

**Suspected vulnerability?** [Report it privately](https://github.com/robertlmann02/mi-linux/security/advisories/new). If unavailable, follow the [security policy](../SECURITY.md) without posting details publicly.

## Founder Preview · December 12, 2026

This historical Debian Testing/Forky image is an experimental offline refresh, not a fresh security rebuild. Read the [Founder known issues](KNOWN-ISSUES.md#founder) and [verify the Founder ISO](VERIFY-DOWNLOAD.md#founder). Stop on a mismatch. Start in a disposable VM or on spare hardware with no important data. [Writing a USB](CREATE-BOOTABLE-USB.md) erases it. Check the target and back up first. Use the [Founder installation guide](INSTALL.md#founder) and [validation guidance](TESTING.md) only for that generation.

## Developer checks

Follow the [isolated 2027.1 developer checks](../next/README.md) on a disposable builder. Record the exact commit. A package test is not a test of installed media. Each edition must meet its own [release criteria](../next/RELEASE.md).
