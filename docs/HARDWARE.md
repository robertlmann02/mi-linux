# Hardware reports

MI Linux 2027.1 Alpha 1 Desktop and Server support compatible 64-bit Intel or AMD physical computers and VMs with UEFI. Published installation tests cover VMs. See [requirements](REQUIREMENTS.md) and the [testing guide](testing-program.md).

## Historical Founder Preview evidence

No certified hardware matrix is published. A working [physical reference installation](BARE-METAL-VALIDATION.md) and a reported physical live-USB boot do not establish broad GPU, Wi-Fi, suspend or installation compatibility.
The target architecture is amd64; Secure Boot is unverified.

### Compatibility evidence matrix

This matrix separates historical November-image observations and the later physical-reference observation; neither certifies a hardware family. The maintainer reports earlier system/desktop issues resolved; independent coverage remains scoped below. Missing hardware evidence is not a confirmed current defect. Package selection and source changes are not hardware tests.
See the [release record](RELEASE-NOTES-2026-12-12.md) for exact image identity.

| Area | Evidence and limits |
|---|---|
| Physical live USB | One successful boot reported by the maintainer; no published device-specific compatibility certification. |
| VM UEFI installed boot / desktop | November-image UEFI boot passed separately; its desktop transition froze after authentication. December 12 revalidation is pending, not a confirmed current failure or verified resolution. See [release status](KNOWN-ISSUES.md). |
| AMD graphics | Runtime validation unverified; Mesa package presence is not GPU acceptance. |
| Intel graphics | Physical reference: Intel Arc Pro B50 bound to `xe`, with active GNOME Wayland and successful Mutter display-state query at 3440×1440. Not a benchmark, broad GPU/game test, or exact-ISO provenance claim. |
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
invalidates comparison with an unchanged image. Do not pressure anyone to repartition a working system; installation requires verified backups and careful disk selection. See [requirements](REQUIREMENTS.md)
and [community reporting](COMMUNITY.md).
