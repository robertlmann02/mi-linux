# Founder Preview 2026-11-05 v3 — EXPERIMENTAL LIVE-USB preview

Built **November 5, 2026**; released **December 5, 2026**. GitHub prerelease: `v0.1.0-founder-preview-20261105`.

> **Experimental live USB evaluation only. Not production-ready or installation-ready. The maintainer reports a successful physical live-USB boot; installation was NOT tested by the maintainer. VM installed-system login/desktop handoff freezes despite successful PAM authentication.**

## Download identity

- ISO: https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso
- Exact size: **3,011,379,200 bytes**
- SHA256: `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`
- SHA256 file: https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sha256
- SHA512 file: https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sha512
- Detached ISO signature, when published: https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sig
- Signed SHA256 file, when published: https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sha256.asc

## Evidence and known limitations

### Physical live USB

Maintainer-reported successful boot. Full ISO-length USB read-back matches the published SHA256. This is not an installation pass.

### Installed UEFI boot

Passed separately: media-detached VM boot reached GDM through the installed EFI loader.

### Installed account audit

Passed separately: stock-created UID/GID 1000 account, sudo membership, locked root, no retained live account or enabled GDM autologin. This does not establish a usable desktop.

### Installed login / desktop

FAILED acceptance: GDM handoff visually froze. Retained logs prove PAM authenticated and GNOME Shell started; this is not a wrong-password diagnosis. Root cause remains unresolved.

### MI Settings / Evolution GUI

Unverified in the actual installed user desktop; no successful launch/interaction acceptance is claimed.

### Late installer cleanup audit

Incomplete: final apt-get clean and apt-cache gencaches boundaries were not retained. Earlier passed source/account/boot checks remain valid but do not fill this gap.

### Secure Boot / hardware coverage

Secure Boot unverified. One physical USB boot is not broad firmware, GPU, Wi-Fi, suspend, BIOS-installed boot or hardware compatibility certification.

### Package baseline / security

Historical frozen package baseline, built November 5, 2026; publication on December 5, 2026 is not a new security update, APT rollout or fresh image rebuild.

### POSIX ACL preservation

SquashFS creation warned about unrecognised system.posix_acl attributes in TPM state and journal paths. ACL preservation is not claimed; no permission repair is claimed.

### Installer presentation

**December 11, 2026 exact-image audit correction:** earlier documentation
incorrectly implied Calamares was absent or the installer engine wholly stock.
The boot-menu Debian-based GTK installer includes `base-installer
1.226+mi20261105.4`, `live-installer 58+mi20261105.4` and `apt-setup-udeb
1:0.198+mi20261105.4` source-policy derivatives. Debian visual branding can remain,
but it does not mean an unmodified engine. A separate Calamares `3.4.2-1` /
settings `14.0.2-1` desktop path is also shipped through **Install MI Linux**;
that path is present but unverified. **Neither path is recommended.** This is a
documentation correction, not a historical image change. See [exact-image audit](IMAGE-AUDIT-2026-12-11.md).

The shipped `add-calamares-desktop-icon` helper has a confirmed shell syntax
error (`sh -n` exit 2 at line 43). Any newer-source fix is separate from the
unchanged public image; no working-launcher or installation acceptance is inferred.


### Optional installer requests

Offline optional console-setup, console-setup-linux, kbd, qemu-guest-agent and liburing2 requests failed and were not added. Snapshot/Founder DNS failures and an optional debian-tor group warning remain recorded; they are not claimed fixed.

## Source availability

Audited historical recipe and modified-installer source exports are published on the [GitHub prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105) and website:

- [Combined audited source](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-audited-source.tar.gz)
- [Modified installer sources](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-installer-source.tar.gz)
- [SHA256 manifest](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS) and [manifest signature](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS.asc)

These provide the audited historical recipe export and the three modified installer derivatives without replacing the current default recipe. **Whole-ISO source closure and standalone reproducibility remain incomplete.** Native source references are supplied, but full native/vendor source retrieval, historical assembly inputs and remaining license-scope checks are not claimed complete. See [exact coverage and remaining gaps](CORRESPONDING-SOURCE-2026-11-05-v3.md). Source publication does not change the failed/unverified runtime acceptance checks.

## Historical releases and images

The October 4, 2026 image is retained separately at `https://mi-linux.mannindustries.org/downloads/archive/2026-10-04/mi-linux-forky-founder-amd64.iso` with matching `.sha256` and `.sha512` files. It is historical, not the November 5 v3 preview. Existing tour screenshots are historical/reference images, not evidence of this build.

## Evaluation and reporting

Verify the image before writing a disposable USB (writing erases that USB). Choose the live session, not installation. Do not use this preview to replace a working OS or store important data. Installation experiments belong only on disposable VM disks or spare drives with backups. Report image SHA256, live versus installed mode, firmware mode, hardware and exact symptoms through [GitHub Issues](https://github.com/robertlmann02/mi-linux/issues); redact private data and credentials.
