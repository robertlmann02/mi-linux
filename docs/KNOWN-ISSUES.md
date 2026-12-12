# Known issues — Founder Preview 2026-12-12

**December 12, 2026 correction:** the maintainer reports successful bare-metal installation and daily use. A physical reference installation was independently observed running MI Linux from an NVMe ext4 root, with an active GNOME Wayland desktop and a successful Mutter display-state query. The retained login/desktop failure occurred in the tested VM configuration; its root cause remains unresolved. This is not evidence of a general bare-metal failure. See [physical installation evidence and limits](BARE-METAL-VALIDATION.md).

Built and released December 12, 2026. Exact size: 3,055,550,464 bytes. SHA256: `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`. This is an offline refresh of the historical November 5 base, not a fresh security rebuild.

The maintainer tested this exact USB image and approved publication after full-length checksum read-back. No new installed-system acceptance is reported. The VM boot, account, desktop, late-cleanup, ACL and optional-installer records below describe the historical November image; they are not new tests of the December successor.

## Physical live USB

Maintainer-reported successful boot. Full ISO-length USB read-back matches the published SHA256. This is not an installation pass.

## VM installed UEFI boot

Passed separately: media-detached VM boot reached GDM through the installed EFI loader.

## VM installed account audit

Passed separately: stock-created UID/GID 1000 account, sudo membership, locked root, no retained live account or enabled GDM autologin. This does not establish a usable desktop.

## VM installed login / desktop

FAILED acceptance in the tested VM configuration: GDM handoff visually froze. Retained logs prove PAM authenticated and GNOME Shell started; this is not a wrong-password diagnosis. Root cause remains unresolved.

## MI Settings / Evolution GUI

December 12 physical-reference recording: MI Settings renders and its pages are navigated; Evolution's first-run wizard, Welcome, Files and GNOME Settings are also visibly rendered. These are positive physical-session observations, separate from the failed VM session. Complete settings-change workflows, a configured mail account and application performance were not tested by this recording. See [recording and provenance](SCREENSHOTS.md).

## Late installer cleanup audit

Incomplete: final apt-get clean and apt-cache gencaches boundaries were not retained. Earlier passed source/account/boot checks remain valid but do not fill this gap.

## Secure Boot / hardware coverage

Secure Boot unverified. A working physical reference installation and a physical USB boot are not broad firmware, GPU, Wi-Fi, suspend, BIOS-installed boot or hardware compatibility certification.

## Package baseline / security

The December 12 offline refresh retains the historical November package baseline. It is not a new security baseline or APT rollout; only scoped first-party changes are included. See [release notes](RELEASE-NOTES-2026-12-12.md).

## POSIX ACL preservation

SquashFS creation warned about unrecognised system.posix_acl attributes in TPM state and journal paths. ACL preservation is not claimed; no permission repair is claimed.

## Installer presentation

**December 11, 2026 exact-image audit correction:** earlier documentation
incorrectly implied Calamares was absent or the installer engine wholly stock.
The boot-menu Debian-based GTK installer includes `base-installer
1.226+mi20261105.4`, `live-installer 58+mi20261105.4` and `apt-setup-udeb
1:0.198+mi20261105.4` source-policy derivatives. Debian visual branding can remain,
but it does not mean an unmodified engine. A separate Calamares `3.4.2-1` /
settings `14.0.2-1` desktop path is also shipped through **Install MI Linux**;
that path is present but unverified. The December 12 physical-installation correction does not establish which installer created the reference installation or validate both paths. This is a
documentation correction, not a historical image change. See [exact-image audit](IMAGE-AUDIT-2026-12-11.md).

The historical November image shipped a confirmed shell syntax error in
`add-calamares-desktop-icon` (`sh -n` exit 2 at line 43). The December 12
image repairs launcher delivery and trust retries; installation acceptance is
not inferred from that repair.


## Optional installer requests

Offline optional console-setup, console-setup-linux, kbd, qemu-guest-agent and liburing2 requests failed and were not added. Snapshot/Founder DNS failures and an optional debian-tor group warning remain recorded; they are not claimed fixed.

## Corresponding source

Audited historical recipe and modified-installer source exports are published on the [GitHub prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105) and website:

- [Combined audited source](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-audited-source.tar.gz)
- [Modified installer sources](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-installer-source.tar.gz)
- [SHA256 manifest](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS) and [manifest signature](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS.asc)

These provide the audited historical recipe export and the three modified installer derivatives without replacing the current default recipe. **Whole-ISO source closure and standalone reproducibility remain incomplete.** Native source references are supplied, but full native/vendor source retrieval, historical assembly inputs and remaining license-scope checks are not claimed complete. See [exact coverage and remaining gaps](CORRESPONDING-SOURCE-2026-11-05-v3.md). Source publication does not repair the VM-specific failure or fill the remaining unverified checks; the separate physical-installation observation is recorded above.

See [current source coverage](CORRESPONDING-SOURCE-2026-12-12.md), [release notes](RELEASE-NOTES-2026-12-12.md) and [installation and live USB guidance](INSTALL.md).
