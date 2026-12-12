# Hardware reports

No certified hardware matrix is published. One reported physical live-USB boot
does not establish broad GPU, Wi-Fi, suspend or installation compatibility.
The target architecture is amd64; Secure Boot is unverified.

## Compatibility evidence matrix

This matrix describes the existing experimental image, not certification of a
hardware family. Package selection and source changes are not hardware tests.
See the [release record](RELEASE-NOTES-2026-11-05-v3.md) for exact image identity.

| Area | Evidence and limits |
|---|---|
| Physical live USB | One successful boot reported by the maintainer; no published device-specific compatibility certification. |
| VM UEFI installed boot | Recorded as passed separately from desktop acceptance; usable installed desktop failed after authentication. |
| AMD graphics | Runtime validation unverified; Mesa package presence is not GPU acceptance. |
| Intel graphics | Runtime validation unverified; no family-wide support claim. |
| NVIDIA graphics | Driver installation, kernel modules, and signing unverified for this image. |
| Vulkan, controllers, gaming | Selected support components do not establish application/device acceptance. |
| Wi-Fi and Bluetooth | Device-specific connectivity and reconnect behavior unverified. |
| Audio and suspend/resume | Device-specific playback, capture, and power-cycle acceptance unverified. |
| Legacy BIOS | No blanket boot/hardware acceptance claim; record the exact firmware case. |
| Secure Boot | Unverified; do not assume signed components establish a complete trusted boot path. |
| Waydroid/Binder | Shipped kernel declares Binder IPC as a module; binderfs is not configured. Android initialization and runtime remain unverified. |

New results need the image hash, device model, firmware/driver details, exact
procedure, and independently retained outcome. Failed and not-tested cases remain
visible rather than being generalized into a pass.

## Report one test at a time

Use the hardware issue template. Include image SHA256, live/installed/source mode,
firmware mode and Secure Boot state, CPU/GPU model, relevant network/audio device
model, driver/package version if known, and exact observed behavior. Record a pass,
failure or not-tested separately for boot, graphics, audio, network, suspend and
peripherals. Never infer installation success from live boot.

Useful read-only commands on a test system, if the tools are installed:

```sh
uname -r
lspci -nnk
lsusb
```

Review output before sharing. USB/device descriptions and logs can include
serials and identifying data. Do not post complete unredacted system inventories.
Proprietary drivers need component-specific review; changing a driver or kernel
invalidates comparison with an unchanged image. Do not request that someone
install this preview on their working system. See [requirements](REQUIREMENTS.md)
and [community reporting](COMMUNITY.md).
