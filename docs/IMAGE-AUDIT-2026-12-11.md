# Exact-image static audit — December 11, 2026

**December 13, 2026 current-status cross-reference:** this audit preserves historical November-image facts. The maintainer reports earlier system/desktop issues resolved. The historical VM desktop transition has not been retested on the December 12 image and remains Pending validation, neither a confirmed current failure nor a verified resolution. See [current release status](KNOWN-ISSUES.md) and [December release notes](RELEASE-NOTES-2026-12-12.md) for scoped corrections and limitations; the audit below remains unchanged.

**Static inspection, not runtime acceptance, a vulnerability assessment, or release approval.**
At the time of this December 11 audit, documentation advised live-USB evaluation only and recommended neither installer path. **That blanket guidance is superseded by the December 12 correction below** and the [Founder installation guide](INSTALL.md#founder). No new image, version, tag or public artifact was
created or changed by this audit.

## Artifact and dated correction

| Identity | Audited value |
|---|---|
| File | `mi-linux-forky-founder-amd64.iso` |
| Release label | Founder Preview 2026-11-05 v3 |
| Built / released | November 5, 2026 / December 5, 2026 |
| Exact bytes | **3,011,379,200** |
| SHA256 before and after inspection | `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b` |

A complete public-download read-back independently matched this size and hash.
The exact-image audit corrects earlier documentation that described the image as
“not Calamares” or a completely stock Debian installer. Those statements were
incorrect. Debian visual branding does not establish an unmodified installer engine.
The correction changes documentation, not historical image bytes or release history.

## Two installer paths are shipped

1. **Boot-menu Debian-based graphical installer with documented MI component
   modifications.** Its explicit graphical entry loads `/install/gtk/vmlinuz`
   and `/install/gtk/initrd.gz`: Debian Installer GTK, kernel ABI
   `6.12.38+deb13-amd64`. The embedded modified components are:
   - `base-installer` **`1.226+mi20261105.4`**;
   - `live-installer` **`58+mi20261105.4`**;
   - `apt-setup-udeb` **`1:0.198+mi20261105.4`**.
   These implement MI source-policy integration. Their exact binary hashes and
   changed control/data member modes, owners and hashes match the published v3
   source inventory. This is correspondence evidence, not installation acceptance.
2. **Separate Calamares desktop path, present but unverified.** The live filesystem
   has Calamares **`3.4.2-1`** and `calamares-settings-debian` **`14.0.2-1`**.
   Its visible **Install MI Linux** desktop application invokes
   `calamares-install-debian`. Presence does not prove launcher execution,
   completed installation, account cleanup or a usable installed desktop.

**December 12 correction:** the earlier blanket recommendation is superseded; physical installation is observed working without establishing its installer path. Earlier VM installed-boot/account/PAM observations
are scoped historical results, not acceptance of both installer paths. The
desktop handoff failure in the tested VM configuration remains unresolved; static inspection did not
repeat installation or prove Secure Boot.

The live filesystem kernel is `6.19.8+deb14-amd64`, distinct from the installer
kernel cohort; that difference alone is not an incompatibility finding. BIOS and
UEFI media entries exist, but entry presence does not prove either boot mode works.
Both initrds parsed: **7,705 member records** and **175 embedded installer package
records**. Payload presence does not establish automatic component loading.

## Exact installed component inventory

The SquashFS dpkg status contains **1,774 installed packages**. Selected versions:

| Component | Version |
|---|---|
| calamares | `3.4.2-1` |
| calamares-settings-debian | `14.0.2-1` |
| evolution | `3.56.2-9` |
| firefox-esr | `140.9.0esr-1` |
| flatpak | `1.16.3-1` |
| gdm3 | `49.2-4` |
| gjs | `1.88.0-1` |
| gnome-session | `49.2-3` |
| gnome-shell | `49.5-1` |
| gnome-software | `50~beta-1` |
| gnome-terminal | `3.58.1-2` |
| libmutter-17-0 | `49.4-1` |
| linux-image-amd64 | `6.19.8-1` |
| mi-linux-archive-keyring | `0.1.0-4` |
| mi-linux-branding | `0.1.0-6` |
| mi-linux-default-settings | `0.1.0-19` |
| mi-linux-gaming-meta | `0.1.0-4` |
| mi-linux-gnome-theme | `0.1.0-4` |
| mi-linux-update-manager | `0.1.0-5` |
| mi-linux-wallpapers | `0.1.0-9` |
| mi-linux-welcome | `0.1.0-7` |
| mutter-common | `49.4-1` |
| onlyoffice-desktopeditors | `10.0.0-169` |

All six shipped GNOME extensions declare compatibility with Shell 49. This is
metadata compatibility only, not functional extension or desktop-stability acceptance.
These versions describe the audited ISO, not the current source tree or served APT suite.

## Graphics, device components and kernel configuration

Direct dpkg-state inspection also confirms these installed components:

| Component | Version |
|---|---|
| mesa-vulkan-drivers | `26.0.3-1` |
| vulkan-tools | `1.4.341.0+dfsg1-1` |
| gamemode | `1.8.2-2+b1` |
| mangohud | `0.8.2-1` |
| steam-devices | `1:1.0.0.85~ds-2` |
| network-manager | `1.54.3-2` |
| bluez | `5.85-4` |
| pipewire | `1.6.2-1` |

`nvidia-driver`, `steam-installer`, `waydroid`, and `snapd` are not installed in
the audited dpkg state. Both `amd64` and `i386` are registered architectures;
that is not proof of working 32-bit graphics or game compatibility.

The shipped `6.19.8+deb14-amd64` kernel configuration declares
`CONFIG_ANDROID_BINDER_IPC=m`, `CONFIG_ANDROID_BINDER_DEVICES="binder"`, and
**`CONFIG_ANDROID_BINDERFS` is not set**. Waydroid integration is not validated.
`CONFIG_EFI_STUB=y` and `CONFIG_MODULE_SIG=y` describe compiled capabilities, not
proof of a successfully validated Secure Boot chain or accepted third-party modules.
Package/configuration presence does not establish graphics, wireless, audio,
controller, suspend/resume, or application runtime acceptance.

## Integrity, signatures and trust limits

- Published SHA256 and SHA512 match the ISO. The detached ISO signature and
  detached SHA256-manifest signature verified in an isolated GnuPG home.
- Signing-key fingerprint: **`0094056963428AE05D79A4DB027156E99ED09243`**.
- Key-file SHA256: `778a76628d2897b4a08af703c67366cb9ece6d13f67d3ddca74191000d9ba3ec`;
  identical in the live image, installer source-policy bundle and freshly fetched
  public project keyring.
- **Independent owner trust is not established.** GnuPG reported `TRUST_UNDEFINED`.
  Agreement among project-controlled sources is consistency, not an independently
  authenticated trust anchor. Do not treat this page alone as that anchor.
- Embedded media payload hashes: **688/688** match. Exclusions are exactly
  `isolinux/boot.cat`, `isolinux/isolinux.bin`, and the manifest itself.
- Source-policy bundle hashes: **45/45** match, with only its manifest excluded.
- Embedded checksum README still describes a private unsigned candidate. That is
  historical media text; the publicly supplied detached signatures now verify.
  Reconciling embedded wording requires a future authorized artifact change.

For upstream package-file MD5 manifests, **103,802** entries yielded **103,706
matches, 88 absent and 8 different**. Two differences have recorded live-tools
`update-initramfs` diversions; others include derivative branding/theme and
Calamares source helpers. Missing paths comprise 87 wallpaper/selector assets
and one diverted Calamares launcher. MD5 checks are internal consistency evidence,
not signed provenance, proof of corruption, or coverage of all unowned files/conffiles.

## Findings that remain open

- **Shipped helper syntax error:** `add-calamares-desktop-icon` fails `sh -n`
  with exit 2 at line 43: the preceding `for` line uses `: do` instead of `; do`.
  This is present in the exact ISO, not merely historical recipe source. A future
  source correction is separate; no repair to the public image is claimed.
- **Installed notice gap:** eight MI packages lack an installed
  `/usr/share/doc/PACKAGE/copyright` file. This is a notice gap, not a legal ruling.
  The December 12, 2026 owner grant resolves the current MI-owned source
  permission markers, and the Hyundai photograph is excluded from next-candidate
  inputs. Neither change retroactively repairs this image or resolves all rights. See [licenses and remaining
  permissions](LICENSES-AND-BRANDING.md).
- **Residual build state:** generic download history and nonempty package/build
  logs remain. No exact private workspace identifier was found within the bounded
  scans. Do not claim complete build-state removal or universal absence of secrets.
- **Whole-image source closure incomplete:** the three derivative udebs match
  exported source, but native/vendor source mappings, predecessor assembly inputs
  and unresolved helper/artwork permissions remain open. See [corresponding-source
  limits](CORRESPONDING-SOURCE-2026-11-05-v3.md).
- **Image-parser limits:** 8,888 images parsed; 42 image-named files did not
  (40 zero-length vendor sprite placeholders and two help images). These are not
  automatically runtime regressions; affected UI behavior needs separate testing.

## Original permissions, ACLs and baked identity

Original SquashFS metadata, not ownership assigned by unprivileged extraction,
shows `/usr/share` and the GNOME extension tree root-owned; `/usr/share` is mode
0755. No confirmed data-directory ownership/mode defect was identified.

There are zero nonsticky world-writable nonsymlink entries; 20 set-ID regular
files and 10 setgid directories were inventoried, with no custom MI set-ID
executable. No POSIX ACL xattr records were found; one `gst-ptp-helper` capability
xattr was present. This does **not** prove preservation of ACLs lost during image
creation. Historical SquashFS warnings about ACL attributes remain recorded in
[release notes](RELEASE-NOTES-2026-11-05-v3.md); no permission/ACL repair is claimed.

The image has an empty `/etc/machine-id`, no D-Bus machine ID or systemd random
seed, no normal-UID accounts, no empty/unlocked shadow passwords and no baked GDM
autologin. Relevant home, SSH, network-state/profile and TLS-private-key stores
contain no regular files; no shell histories or browser-profile databases were
found. These are **static pre-boot image observations**, not proof of live RAM
account creation or installed-target account safety.

## Privacy coverage and limits

The bounded scan found no confirmed builder credential leak. It does **not**
prove every binary, encoding or container credential-free. Fifty-four actual
OpenPGP key files parsed with zero secret-key packets; two additional key-suffix
candidates were non-OpenPGP files. Packaged documentation includes public example
TLS private keys, which are not represented as builder secrets. Other marker/parser
hits were context-classified; matched values are not published here.

Parsed image metadata showed no GPS or exact private workspace identifiers;
64 intentional attribution fields were retained. Unsupported/opaque image
containers remain a limitation. Intentional author/business attribution is not
scrubbed or treated as a credential leak.

Raw coverage included 117,162 filesystem regular-file paths and 690 non-SquashFS
ISO paths: 7,717,066,574 bytes scanned/hashed, with duplicate paths counted
separately. Deep coverage included 69,117 primary text objects, 13,538 recognized
outer archives and 22,886 archive-member records: 3,382,827,181 decoded bytes,
including intermediate layers rather than unique bytes. Recognized archives were
recursed within depth/size bounds; no cap skip occurred. An apparent bad ZIP was
plain-text Japanese documentation with a `.ja` suffix and was text-scanned.

Opaque ELF/PE, firmware, GResource, Chromium PAK, audiovisual, font and database
internals were raw-byte scanned, **not** semantically decoded or malware-disassembled.
No antivirus scan or vulnerability-feed assessment was performed. The scan does
not prove current vulnerability status, universal privacy, hardware compatibility,
complete rights/source closure or byte-reproducibility.

No boot, VM, installation, extracted-executable execution, package transaction,
signing or public artifact modification was performed. See [known issues](KNOWN-ISSUES.md),
[release evidence process](RELEASE-PROCESS.md), [Privacy](../PRIVACY.md) and
[Security](../SECURITY.md) for their separate scopes.


## December 12, 2026 — physical-installation documentation correction

**December 12, 2026 correction:** the maintainer reports successful bare-metal installation and daily use. A physical reference installation was independently observed running MI Linux from an NVMe ext4 root, with an active GNOME Wayland desktop and a successful Mutter display-state query. The retained login/desktop failure occurred in the tested VM configuration; its root cause remains unresolved. This is not evidence of a general bare-metal failure. See [physical installation evidence and limits](BARE-METAL-VALIDATION.md).

This later observation does not replay either installer path, establish the reference system’s exact original ISO, complete late cleanup/account checks, or change this exact-image audit’s bytes, source-coverage findings and technical VM evidence. Earlier blanket installation warnings are superseded by the [Founder installation guide](INSTALL.md#founder); Secure Boot and broad hardware compatibility remain unverified.
