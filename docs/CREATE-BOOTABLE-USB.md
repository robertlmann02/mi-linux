# How to create a bootable MI Linux USB

> **Founder Preview:** try the live session or follow [installation guidance](INSTALL.md) with verified backups. A working physical installation is documented. See [current release status](KNOWN-ISSUES.md) for resolved corrections, pending validation and evidence limits.

## Before you begin

Use an amd64/x86_64 test PC, a disposable USB of 16 GB or larger, and the exact
image described in [release notes](RELEASE-NOTES-2026-12-12.md).
**Writing erases the entire selected USB.** Back up its contents and confirm its
model/capacity; do not select an internal/system disk.

1. Read [known issues](KNOWN-ISSUES.md).
2. Download through the [official page](https://mi-linux.mannindustries.org/download.html)
   or [Founder Preview release](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212).
3. Follow [verification](VERIFY-DOWNLOAD.md), including the exact byte count/hash
   and signatures when supplied. Stop on mismatch.

## Windows and macOS: graphical writing

Use a USB image writer from its official provider, such as
[Rufus](https://rufus.ie/) on Windows or [balenaEtcher](https://etcher.balena.io/)
on Windows/macOS. This lists writing tools, not tested compatibility of every
writer version with this ISO.

Select the downloaded ISO, identify the USB by size/model, review the destructive
warning, then start writing. Wait for completion and validation if offered, then
safely eject. If Rufus offers image/DD modes, follow its current prompts; record
the mode in a failure report. A Mac writing the USB does not establish that the
image supports that Mac; Apple Silicon is not the target architecture.

## Linux: GNOME Disks

Open **Disks**, select the correct USB by model and capacity, and choose
**Restore Disk Image** from its menu. Select the verified ISO, recheck the target,
confirm erasure, and wait for completion. Safely eject the USB.

## Linux: advanced repository helper

Review `scripts/write-usb.sh` before running it. The helper checks removable,
whole-disk and writable status, requires exact interactive target/hash confirmation,
writes the image and compares the ISO-length bytes. These checks do not choose
the right disk for you or establish runtime acceptance.

In a complete checkout, inspect available disks:

```sh
lsblk -o NAME,PATH,SIZE,MODEL,VENDOR,TRAN,RM,RO,TYPE,MOUNTPOINTS,FSTYPE,LABEL
```

Unmount the intended USB's mounted volumes, confirm no valuable disk is selected,
and replace both placeholders below with verified values. Use the whole disk,
not a partition. **This command erases the selected disk.**

```sh
sudo ./scripts/write-usb.sh /path/to/mi-linux-forky-founder-amd64.iso /dev/disk/by-id/DEVICE
```

Type the exact confirmation requested only after reviewing the target and hash.
The current helper rejects mounted descendants and active swap; an environment
variable is not a substitute for confirmation. A successful byte comparison means the written bytes match, not that the image
boots or installs correctly. Safely eject after completion. Do not bypass a
helper rejection or run this placeholder command unchanged.

## Boot and finish

Use the test PC's one-time boot menu to select the USB. Choose the **live session**,
for initial hardware evaluation. To install, follow [installation guidance](INSTALL.md). Secure Boot remains unverified; do not blindly change
firmware protections. Avoid sensitive data/accounts. When finished, shut down,
remove the USB, and return to the normal OS. Do not rely on live changes persisting.

## Troubleshooting

On write/verification failure stop, recheck the file and target, and retain the
error. For boot trouble try another USB port and record firmware mode; a
multi-ISO loader adds another variable and is not verified here. Do not respond
to a desktop freeze by installing on an internal disk. Use
[troubleshooting](TROUBLESHOOTING.md) and [community reporting](COMMUNITY.md).