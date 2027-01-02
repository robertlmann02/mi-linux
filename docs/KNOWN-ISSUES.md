# Release status and known issues

## MI Linux 2027.1 Alpha 1

Desktop and Server use Debian 13 Stable (Trixie) and support compatible 64-bit Intel or AMD physical computers and VMs with UEFI. Published installation results cover VMs with guest Secure Boot off. They do not certify physical hardware. Do not weaken firmware security settings to reproduce a VM test.

- **Desktop:** the live account has administrator privileges. Avoid sensitive work in that session.
- **Server:** the documented minimal installation uses a serial console at 115200 baud. There is no SSH server by default. The ISO needs kernel and `sudo` security updates.
- **Both editions:** verify backups and the target disk, install offline, then restart without the ISO. Apply [manual updates](UPDATES.md) on an isolated network and restart before allowing incoming connections.

See [Alpha 1 known issues](https://mi-linux.mannindustries.org/known-issues.html#alpha) and the [testing guide](testing-program.md). The remaining records concern Founder Preview only.

<a id="founder"></a>

## Historical Founder Preview 2026-12-12 — Debian Testing (Forky)

**Founder status — December 13, 2026:** the maintainer reports the earlier system and desktop issues resolved. Revalidation of the historical VM desktop-transition issue against the December 12 image remains pending. It has not been retested and is neither a confirmed December-image failure nor a verified resolution. No confirmed **Known active issue** in the December image's system or desktop is established by the reviewed evidence; this is not a claim of defect-free operation.

### Exact Founder build

Built and released December 12, 2026. Filename: `mi-linux-forky-founder-amd64.iso`. Exact size: **3,055,550,464 bytes**. SHA256: `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`.

The December 13 read-only audit streamed the complete stable public download and independently matched its size and SHA256, then inspected the image payload without booting or installing it. The maintainer tested this exact USB image and approved publication; two complete ISO-length USB read-backs also bind the publication receipts to this hash. These are not new installed-system acceptance tests. This offline refresh retains the historical November 5 base; it is not a fresh Debian/security rebuild.

### Founder status definitions

- **Resolved:** a correction is included in the exact build, or a resolution is explicitly attributed to the maintainer. Static implementation evidence does not imply a runtime acceptance pass.
- **Pending validation:** a historical result or coverage area requires a new, hash-bound test; it is not automatically an active defect.
- **Known active issue:** a confirmed issue affecting the December 12 Founder image. None was established for system/desktop behavior in the reviewed evidence.
- **Planned improvement:** functionality or infrastructure not yet delivered or fully validated.

### Founder status and evidence limits

The two previously open GitHub action items are **Status: Resolved** in Founder Preview **2026-12-12**: [#1 wallpaper synchronization retirement](https://github.com/robertlmann02/mi-linux/issues/1) and [#2 approved boot/shutdown artwork](https://github.com/robertlmann02/mi-linux/issues/2). Their causes, technical corrections and scoped validation are preserved in the [resolution record](RESOLVED-ISSUES.md). Neither is a current limitation. The separate historical VM desktop transition remains **Pending validation**.

| Status | Area / exact component | Evidence and limits |
| --- | --- | --- |
| Resolved | Wallpaper synchronization retirement — issue #1, `mi-linux-default-settings 0.1.0-23` | December 12 SquashFS has no recurring wallpaper-sync units, helpers, activation or dedicated privilege grants. The one-shot retirement helper and static login/lock keyfile are intentionally retained. See [technical resolution](RESOLVED-ISSUES.md#issue-1-wallpaper-synchronization-retirement). |
| Resolved | Install MI Linux desktop launcher — `mi-linux-default-settings 0.1.0-23` | Exact December 12 payload includes executable skeleton launcher, enabled session delivery, syntactically valid helper (`sh -n` passed), and bounded trust retries. This repairs launcher delivery, not proof of a completed Calamares installation. |
| Resolved | Opaque desktop defaults — `mi-linux-default-settings 0.1.0-23` | Image GTK3/4 surfaces, panel/taskbar previews and ArcMenu defaults are opaque; dynamic opacity/gradients and default Blur My Shell are disabled. Payload and compiled-policy receipts support the defaults, not visual certification of every app or hardware combination. |
| Resolved | Boot/shutdown presentation — `mi-linux-branding 0.1.0-9` | Exact original artwork, adaptive cached Plymouth fit and native/proportional GRUB padding are included. Root/live initrd identities and render receipts are recorded; synthetic renders do not certify physical firmware/displays. Legacy ISOLINUX is unchanged. |
| Resolved | MI Settings inclusion/presentation — `mi-desktop-settings 0.1.0-2` | Image app/core modules match repository code, including improved summaries and Technical details. This establishes inclusion, not exact-image GUI workflow acceptance or new configuration capabilities. See [supported controls](MI-SETTINGS.md). |
| Resolved | Other earlier system/desktop issues — maintainer report | The maintainer reports resolution. Independent exact-image runtime acceptance is not available for unenumerated fixes; no unnamed runtime corrections are inferred. |
| Pending validation | Historical November VM desktop transition | No December 12 retest. Preserve the historical observation below without treating it as a latest-release failure or declaring it fixed. |
| Pending validation | Installation and hardware coverage | Both installer paths, final cleanup/account boundaries, ACL preservation, Secure Boot and broader device/app/game coverage need their own current-image evidence. Missing coverage is not a confirmed new defect. |
| Known active issue | December 12 Founder system/desktop | None confirmed by the reviewed evidence. Reports should include the exact image hash and reproducible steps. |
| Planned improvement | Expanded MI Settings and recovery | Unimplemented editing, recovery/rollback and policy execution remain outside delivered functionality. |
| Planned improvement | Security baseline, signed updates and source coverage | A fresh security baseline, end-to-end signed APT delivery and whole-image source closure remain separate workstreams and limitations, not fixed by this refresh. |

### Historical November-image record for Founder — not December failure labels

The following observations retain their original scope. They are not new tests of the December image and do not override the current status above.

#### VM boot, account and desktop transition

Media-detached VM UEFI boot reached GDM through the installed EFI loader. The separate account audit passed: stock-created UID/GID 1000 account, sudo membership, locked root, no retained live account or enabled GDM autologin.

Desktop acceptance failed in that historical tested VM configuration: GDM handoff visually froze after successful PAM authentication and GNOME Shell startup. This was not a wrong-password diagnosis. The cause was not established; brightness exceptions or Blur timing were not proven causes, and the historical Blur-off diagnostic was not a clean sustained default-desktop pass. The December successor has not been retested for this transition.

#### Installer and filesystem observations

- Final `apt-get clean` / `apt-cache gencaches` boundaries were not retained; earlier source/account/boot checks do not fill that evidence gap.
- SquashFS creation warned about unrecognised `system.posix_acl` attributes in TPM state and journal paths. ACL preservation or a permission repair is not established.
- Offline optional `console-setup`, `console-setup-linux`, `kbd`, `qemu-guest-agent` and `liburing2` requests failed and were not added. Snapshot/Founder DNS failures and an optional `debian-tor` group warning remain historical observations, not claims about a fresh current-image test.
- The November launcher helper had a confirmed shell syntax error (`sh -n` exit 2 at line 43). The December payload repairs this implementation.
- The boot-menu Debian-based GTK installer contains MI-modified `base-installer 1.226+mi20261105.4`, `live-installer 58+mi20261105.4` and `apt-setup-udeb 1:0.198+mi20261105.4`. Debian visual branding does not mean an unmodified engine. The separate Calamares `3.4.2-1` / settings `14.0.2-1` path is present; neither path has new complete current-image installation acceptance.

See the preserved [November image audit](IMAGE-AUDIT-2026-12-11.md) and [historical release notes](RELEASE-NOTES-2026-11-05-v3.md).

### Physical reference and application observations

The maintainer reports successful bare-metal installation and daily use. An independent December 12 observation found an active GNOME Wayland desktop on NVMe/ext4 with a successful Mutter display-state query. Its exact original ISO and installer path are not established. The recording shows MI Settings, Evolution's first-run wizard, Welcome, Files and GNOME Settings; it does not prove complete settings workflows, a configured mail account or GUI acceptance of downloadable MI Settings 0.1.0-2. See [physical evidence](BARE-METAL-VALIDATION.md) and [recording provenance](SCREENSHOTS.md).

### Security, updates and corresponding source limitations

Secure Boot and broad firmware/GPU/Wi-Fi/suspend/gaming coverage remain unverified. The retained package cohort is not freshly security-updated, and source publication does not establish signed APT delivery. See [security policy](../SECURITY.md) and [updates](UPDATES.md).

Historical audited recipe and modified-installer exports remain available through the [November prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105):

- [Combined audited source](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-audited-source.tar.gz)
- [Modified installer sources](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-installer-source.tar.gz)
- [SHA256 manifest](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS) and [signature](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS.asc)

**Whole-ISO source closure and standalone reproducibility remain incomplete.** Full native/vendor source retrieval, historical assembly inputs and remaining license-scope checks are not claimed complete. See [historical source coverage](CORRESPONDING-SOURCE-2026-11-05-v3.md) and [current source record](CORRESPONDING-SOURCE-2026-12-12.md).

For Founder Preview, see the [release notes](RELEASE-NOTES-2026-12-12.md), [verification](VERIFY-DOWNLOAD.md#founder), [installation guide](INSTALL.md#founder) and [validation roadmap](../ROADMAP.md).
