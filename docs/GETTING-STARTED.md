# Getting started with MI Linux

## MI Linux 2027.1 Alpha 1

Desktop and Server use Debian 13 Stable (Trixie). Both support compatible physical computers and virtual machines with a 64-bit Intel or AMD processor and UEFI. Published installation tests cover VMs.

1. Choose [Desktop](https://mi-linux.mannindustries.org/download.html#desktop) for GNOME or [Server](https://mi-linux.mannindustries.org/download.html#server) for a text login. The Desktop live account has administrator privileges; avoid sensitive work. For the documented minimal Server installation, arrange serial console access at 115200 baud.
2. [Verify the ISO](https://mi-linux.mannindustries.org/download.html#alpha-verify) against your edition’s signed checksums. Stop on any mismatch. Read [known issues](KNOWN-ISSUES.md).
3. Verify your backups and restore plan. Confirm the destination disk by model and capacity or use a blank virtual disk. Follow the [installation guide](https://mi-linux.mannindustries.org/install.html) offline. Stop if the target is unclear.
4. Restart without the ISO. On an isolated network, apply [manual updates](UPDATES.md) and restart before allowing incoming connections. Server needs kernel and `sudo` security updates.

## Founder Preview (historical) — Debian Testing (Forky)

Start with live evaluation, or follow the [Founder installation guide](INSTALL.md#founder) after verifying backups and the destination disk. A [physical reference installation](BARE-METAL-VALIDATION.md) is observed working; this is not universal hardware certification.
You will learn how to identify the image, prepare a USB, and return to your existing OS.
A successful desktop on one PC is not proof of compatibility on yours.

### 1. Identify and verify

Read [Founder known issues](KNOWN-ISSUES.md#founder) first. Download from the
[official download page](https://mi-linux.mannindustries.org/download.html).
Use [Founder verification instructions](VERIFY-DOWNLOAD.md#founder). The expected image is
Founder Preview 2026-12-12, built and released December 12, 2026,
with 3,055,550,464 bytes and SHA256
`be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`.

### 2. Prepare a disposable USB

Use [the USB guide](CREATE-BOOTABLE-USB.md) for your current operating system.
Writing erases the selected USB. Back it up and confirm its size/model; do not
select the computer's system disk. Keep your ordinary OS and backups unchanged.

### 3. Try the live session

Restart and use your computer's one-time boot menu to select the USB. Choose the
live session, not graphical installation. Secure Boot is unverified: do not
change firmware security settings you do not understand to make the preview boot.

If a desktop appears, try the menu, a local app, keyboard/mouse and audio. Avoid
sensitive accounts and valuable files. If it freezes, do not assume a bad password
or repeat installation attempts. Follow [troubleshooting](TROUBLESHOOTING.md).

### Install, or finish and report

If you want to install after evaluation, follow [Founder installation guidance](INSTALL.md#founder). Keep independent backups and review every disk-change confirmation. The maintainer reports earlier system/desktop issues resolved; see [Founder status](KNOWN-ISSUES.md#founder) for scoped evidence and pending validation.


Shut down and remove the USB before restarting your normal OS. Do not rely on
live-session changes being saved. Report what you actually observed, including
image hash, hardware, firmware mode and live/installed mode, using the
[community guide](COMMUNITY.md). You have evaluated a preview, not established
that installation, updating or recovery is safe.
