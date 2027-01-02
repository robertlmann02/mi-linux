# Create a bootable MI Linux USB

**Writing an image erases the entire selected drive.** Installing later can erase a different drive. Back up both separately and test restoring files before either operation. Never use your recovery stick or backup disk as installation media.

## Choose the image

Use one disposable stick per image (16 GB or larger suggested). You can prepare it on Linux, macOS or Windows. The destination computer for 2027.1 Alpha 1 must support 64-bit Intel or AMD software and UEFI boot. Writing on a Mac does not make these images compatible with Apple Silicon.

- **Desktop:** [verify the Desktop ISO](VERIFY-DOWNLOAD.md#desktop). Use `mi-linux-desktop-2027.1-alpha1-amd64.iso` for GNOME and Calamares.
- **Server:** [verify the Server ISO](VERIFY-DOWNLOAD.md#server). Use `mi-linux-server-2027.1-alpha1-amd64.iso` for the minimal installer. Arrange access to the boot menu and a serial terminal before starting.
- **Founder Preview:** [check the separate Founder release](VERIFY-DOWNLOAD.md#founder). Its `mi-linux-forky-founder-amd64.iso` is not a Stable edition.

Keep the verified ISO on the writing computer, not on the target stick. Unplug unrelated removable drives. Compare the drive list before and after inserting the stick. Match the newly appeared device by model, capacity and serial number where available. If you cannot distinguish it from a system or data drive, **stop**.

## Write the image, not a copy of the file

Both Alpha 1 images passed a full ISO-length read-back after raw writes to virtual USB drives. In UEFI virtual machines, Desktop reached the live workspace and Server reached the text installer. This checks the image layout, not a physical stick, a specific writing application or a complete hardware installation.

Choose one method below. Use the whole USB drive, not one partition. Do not extract the ISO, drag it into a formatted volume or change the partition layout after writing. These are image-writing procedures, not a certification of particular writer versions or physical firmware.

### Windows — Rufus

1. Open [Rufus](https://rufus.ie/). Check **Device** against the stick you identified.
2. Under boot selection, choose the verified ISO. Check the edition and target again before choosing **Start**.
3. If offered ISO mode or DD image mode, choose **DD image mode** to preserve the supplied disk layout. Confirm erasure only for the intended stick. Wait until writing finishes without errors.
4. Decline Windows prompts to format or repair any resulting volumes. Use safe removal after the writer releases the drive.

### macOS — balenaEtcher

1. Open [balenaEtcher](https://etcher.balena.io/), choose **Flash from file** and locate the verified ISO.
2. Choose **Select target** and check that only the disposable external USB is selected. Recheck its size before choosing **Flash** and authorizing the write.
3. Wait for writing and validation to complete. If macOS cannot read the resulting volume, do not initialize it. Eject the device if the writer has not already done so.

### Linux — GNOME Disks

1. Open **Disks** and select the USB in the sidebar. Match its identity with the physical drive. You can also inspect devices without changing them:

   ```sh
   lsblk -o NAME,PATH,SIZE,MODEL,SERIAL,TRAN,RM,RO,TYPE,MOUNTPOINTS
   ```

2. Unmount the stick’s mounted volumes. From the drive menu choose **Restore Disk Image**, select the ISO and check the destination shown in the warning. Authorize the restore only if that drive can be erased.
3. Wait for the operation to finish. Use the drive’s eject or power-off control before unplugging it.

### Linux — optional repository writer with read-back

In a complete checkout, review `scripts/write-usb.sh` and its helper. Use the `lsblk` listing above and the whole removable device’s stable `/dev/disk/by-id/` link, never a `-part` link. Do not proceed with a mounted, system or swap device. Replace both placeholders below; **this command overwrites the selected disk**.

```sh
sudo ./scripts/write-usb.sh /path/to/verified.iso /dev/disk/by-id/DEVICE
```

Compare the requested target and digest with your independent checks before typing the exact confirmation. Do not bypass a rejection. Wait for the ISO-length comparison to succeed and eject safely. This comparison verifies bytes, not bootability.

## Boot the physical computer

Label the finished stick with the edition and release. A completed write without a validation step is not a verified read-back. If validation fails, do not boot the stick. Recheck the source and retry with a known-good drive or port.

<a id="desktop"></a>

### Desktop 2027.1 Alpha 1

Insert the Desktop stick, start the PC and open its one-time firmware boot menu. Choose the UEFI entry for the USB and **Try MI Linux Desktop 2027.1 Alpha 1**. Check graphics, sound, keyboard, pointing device, storage and network hardware. The live user has administrator privileges; avoid sensitive work. Shut down and remove the stick to end the trial, or follow the [Desktop installation guide](INSTALL.md#desktop) for the separate **Install** entry.

<a id="server"></a>

### Server 2027.1 Alpha 1

With the data network isolated, connect the serial console to the first serial port at 115200 baud, 8N1. Boot the Server stick via the UEFI one-time menu. On the boot display choose **MI Linux Server 2027.1 Alpha 1 - Serial 115200**. Continue on the serial terminal using the [Server installation guide](INSTALL.md#server). This is not a live session. Stop if prompts are unreadable. Keep services isolated through security updates and restart.

<a id="founder"></a>

### Founder Preview

Use the older image’s live session to check hardware first. Its graphical boot installer and desktop launcher are different paths. Follow the [Founder instructions](INSTALL.md#founder) rather than the Alpha 1 menus.

## If the USB does not start

Try a direct USB port rather than a hub and check the one-time boot selection. If the firmware blocks the image, record the message. Secure Boot is unverified; do not clear keys or disable protections to work around an error. Neither Alpha image bundles non-free firmware. Missing storage, network or graphics support is a reason to investigate before installation, not to format another disk. [Report the edition, writer, mode, hardware model and error](https://github.com/robertlmann02/mi-linux/issues) without posting secrets or device serial numbers.
