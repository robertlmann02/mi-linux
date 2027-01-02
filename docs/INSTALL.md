# Install MI Linux on a physical computer

[Desktop](#desktop) · [Server](#server) · [Founder Preview](#founder)

MI Linux 2027.1 Alpha 1 supports installation on compatible physical computers. These guides cover a **clean, whole-disk installation**, not dual boot or an upgrade from Founder. The [recorded installation tests](https://mi-linux.mannindustries.org/release-notes.html) used UEFI virtual machines, not physical USB boots. The memory and disk sizes below describe those tests, not minimum requirements. Check [known issues](https://mi-linux.mannindustries.org/known-issues.html#alpha) before committing a machine. A later release may require reinstallation.

<a id="desktop"></a>

## Desktop 2027.1 Alpha 1 — GNOME and Calamares

### Prepare your PC and backup

- Use a 64-bit Intel or AMD PC with UEFI, a display, keyboard, pointing device, reliable power and a spare drive. The Desktop test used two virtual CPUs, 3 GiB of memory and a 48 GiB disk. Allow extra space for your files and applications.
- Non-free firmware is not included. Have a compatible wired adapter available if Wi-Fi needs firmware. Secure Boot and disk encryption are not verified for this image. If either is required, stop rather than weakening protection or leaving data unencrypted.
- Copy personal files and application data to separate storage. Restore a sample to another folder and open it. Save encryption recovery keys and make bootable recovery media for the previous OS. Record the destination drive’s model, capacity and serial number. Disconnect backups and, where practical, other drives with the power off.

### Make the Desktop USB and try your hardware

1. [Download Desktop](https://mi-linux.mannindustries.org/download.html#desktop). [Verify the Desktop ISO and signed checksums](VERIFY-DOWNLOAD.md#desktop) before writing it.
2. Use a disposable USB stick (16 GB suggested). [Write the ISO as a disk image](CREATE-BOOTABLE-USB.md), checking the stick’s model and capacity. **This erases the stick.** Let validation finish and eject it safely.
3. Insert the stick in the PC. Open the manufacturer’s one-time boot menu during startup and choose the UEFI entry for that USB. If firmware rejects it, record the message and stop. Do not clear firmware keys.
4. Choose **Try MI Linux Desktop 2027.1 Alpha 1**. Test display resolution, input, sound, network detection and essential peripherals. In Terminal, `lsblk -o NAME,SIZE,MODEL,SERIAL,TYPE,MOUNTPOINTS` helps distinguish the internal disk from the USB. If an essential device is missing or GNOME freezes, shut down without installing.
5. The live account has administrator privileges. Avoid private accounts and sensitive files. To finish a trial, shut down, remove the stick and boot normally. Do not count on live changes surviving a restart.

### Install Desktop offline

1. Disconnect networking and boot the USB again. Select **Install MI Linux Desktop 2027.1 Alpha 1**. Look for **MI Linux Desktop Installer** (Calamares) in the live session. Close the separate Welcome window if it covers the installer.
2. Choose the language, location, time zone and keyboard layout. Test punctuation in the keyboard sample box before choosing a password.
3. On **Partitions**, select only the intended blank drive. **Erase disk destroys every partition on that drive**, including any recovery partition. Stop if the disk is ambiguous or contains anything you need. The tested plain layout used GPT, an EFI system partition, ext4 for MI Linux and swap.
4. On **Users**, enter your name, login, computer name and a unique password. Require a password at login. On **Summary**, compare the disk and proposed formatting against your notes. Go back or cancel if any other disk is affected.
5. Choose **Install** and approve the final warning only when the changes are correct. Keep power and media connected until completion. At restart, remove the USB when prompted or after shutdown, then boot the installed drive in UEFI mode.

### First sign-in, updates and recovery

Sign in with the account you created. Open Terminal and run `whoami`, `findmnt /` and `sudo -k id`. Check your username, a disk-backed root rather than the live overlay, and `uid=0` after administrator authentication. If you return to the live account, check the boot device before making changes.

Connect to an isolated network with outbound access and unsolicited incoming traffic blocked. In Terminal, run `sudo apt update`. If all sources refresh without errors, run `apt list --upgradable`, then `sudo apt upgrade`. Read the proposal before agreeing. Stop on signature errors or unexpected changes; check time, connectivity and DNS instead of bypassing verification. The Desktop security test found no eligible replacements. That does not mean your installation is current.

Restart, sign in again and check `systemctl --failed`, networking, sound and your applications. Restore personal files selectively and schedule regular off-device backups. Test a restore before relying on the installation.

If startup fails, remove the stick and select the installed drive once from the UEFI menu. If necessary, use **Try** to inspect disk detection without starting Calamares. Preserve any new files before repair. To return to the previous OS, reconnect the untouched original drive with power off or use its recovery media and verified backup. Do not repeat **Erase disk** to diagnose a boot problem.

<a id="server"></a>

## Server 2027.1 Alpha 1 — minimal command-line system

### Plan console access and a way back

- Choose a 64-bit Intel or AMD UEFI machine with reliable power, a dedicated blank disk and supported storage and Ethernet controllers. The Server test used two virtual CPUs, 2 GiB of memory and a 64 GiB disk. Budget separately for logs, data and workload growth. The ISO omits non-free firmware.
- Arrange keyboard and video access to the boot menu, locally or through a management console. Connect a terminal to the server’s first serial port (`ttyS0`) or its corresponding serial redirection. Set **115200 baud, 8 data bits, no parity, 1 stop bit**. Verify two-way access before installation and keep it through the first restart. Do not depend on SSH.
- Back up configurations, protected keys, application data and consistent database exports off the server. Test restoring them separately. Record disk identities, network settings and the previous boot configuration. Keep recovery media and an independent console available. Disconnect backup and unrelated data disks safely while powered down.
- This procedure uses an unencrypted disk. Secure Boot, encrypted installation and optional service roles are not validated here. If required by policy, do not proceed with this configuration. Keep the machine off production networks.

### Start the Server installer

1. Get [Server](https://mi-linux.mannindustries.org/download.html#server) and [verify its own manifest and ISO](VERIFY-DOWNLOAD.md#server). Use a separate disposable USB drive (16 GB suggested). [Flash the whole image](CREATE-BOOTABLE-USB.md) to the identified stick, **erasing its contents**. Wait for successful completion, validate and eject.
2. Leave the server’s data network disconnected. Insert the USB, open the one-time firmware boot menu and select the UEFI USB device. If blocked, retain the firmware error rather than disabling safeguards.
3. At GRUB select **MI Linux Server 2027.1 Alpha 1 - Serial 115200**. Follow the prompts on the serial terminal, not the graphical display. This is an installer, not a live desktop. If output is blank or garbled, check the port mapping, speed and cabling before typing. Do not confirm invisible prompts.
4. Respond to locale and keyboard questions if shown. For an intentional offline install, skip network setup when offered. If the installer cannot detect a required controller, verify compatibility before erasing anything. Give the machine a unique hostname, then enter your full name, administrator username and a strong password twice. Select the local time zone.

### Partition and install the minimal system

1. Select **Guided - use entire disk**. Identify the blank destination by model and capacity, not by its position in the list. Never select the installer USB. **The selected disk’s existing systems and data will be lost.**
2. Choose **All files in one partition**. Check the overview for the intended EFI, ext4 root and swap partitions. If the target or formatting is wrong, go back. Otherwise select **Finish partitioning and write changes to disk** and review the final list before answering **Yes**.
3. If asked to **Scan extra installation media**, choose **No** for this single-image installation. Keep the minimal Core installation. Do not add remote services or a desktop. Allow software installation and GRUB setup to finish. At the reboot prompt remove the installation media as directed and start from the internal drive. Keep the serial terminal connected.

### Verify the first boot and patch before exposure

Log in at the console with your new user. Check `id`, `sudo -k id` (expect `uid=0` after authentication), `findmnt /`, `uname -r` and `systemctl --failed`. Record the running kernel. If login or administrator access fails, keep the host isolated and resolve it from the console.

**The Server ISO needs security updates, including the kernel and sudo.** Do not open services or forward ports. Connect only to a restricted network permitting outbound updates. Check `ip -br address` and `ip route`. If your isolated network provides DHCP and the intended interface has no manager or lease, use `sudo dhcpcd -4 -w INTERFACE`, replacing `INTERFACE` with the actual device name. This is a one-time request, not a persistent network configuration. Check `getent hosts deb.debian.org` and the system clock before updating.

1. Run `sudo apt update`. Stop on unavailable sources, expired metadata or signature errors. Correct networking, DNS or time without disabling trust checks.
2. Run `apt list --upgradable` and `sudo apt upgrade`. Review the changes before accepting. Investigate failed or held security updates. Check `sudo dpkg --audit` and `sudo apt-get check` for package problems.
3. Restart from the console when package operations finish. Compare `uname -r` with the expected updated kernel. Recheck administrator login, addresses, routes, name resolution and failed units. Run `sudo apt update` and review remaining upgrades. Inspect listening sockets with `sudo ss -lntup` and confirm firewall policy before considering any service access.

### Recover or retire the test server

Keep a protected off-host copy of the new configuration and rehearse a restore on a separate system. If networking disappears after reboot, use the console to check the interface and persistent settings. For a boot failure, verify UEFI disk selection and, if available, try the previous kernel while isolated. Save errors and recover new data before any reinstall. Restore the previous disk or known-good system image and application backups, then verify data consistency and access controls before reconnecting clients. Do not assume an automatic rollback or a production-ready configuration.

<a id="founder"></a>

## Founder Preview — December 12, 2026

[Founder download](https://mi-linux.mannindustries.org/download.html#founder) · [GitHub prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212). Expect 3,055,550,464 bytes and SHA256 `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`.

Founder is the separate Forky preview, an offline refresh of the November 5 base rather than a fresh security rebuild. The maintainer tested the December USB and reports successful physical installation and daily use. A [working physical installation](BARE-METAL-VALIDATION.md) was observed, but its original ISO and installer path were not established. This is not a fresh installation result for the December download.

1. On an amd64 PC, prepare recovery media, verify an independent backup and set aside a spare destination. Check the [Founder release notes](RELEASE-NOTES-2026-12-12.md) and [known issues](KNOWN-ISSUES.md). Secure Boot and broad hardware compatibility remain unverified.
2. [Verify Founder](VERIFY-DOWNLOAD.md#founder), then [write a disposable USB](CREATE-BOOTABLE-USB.md). Boot the live session and check input, graphics and networking first.
3. For installation, choose the boot-menu graphical installer. This Debian-based GTK path is distinct from **Install MI Linux** on the desktop, which opens Calamares. See the [image audit](IMAGE-AUDIT-2026-12-11.md). Follow the prompts for language, keyboard and account setup. Confirm the disk model and capacity before authorizing any formatting. Stop if the proposed changes could erase data you need.
4. Wait for completion, remove the media when instructed and boot from disk. Verify account login, desktop responsiveness and applications. Follow [Founder update guidance](UPDATES.md), not the Stable edition procedure. For a failed boot, preserve data and use the previous OS recovery media rather than repartitioning another disk.

For [installation help](https://github.com/robertlmann02/mi-linux/issues/new/choose), include the edition, ISO name, computer model, firmware mode, installer entry and last visible error. Redact passwords, keys, serial numbers and private network details.
