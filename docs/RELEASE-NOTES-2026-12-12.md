# Founder Preview 2026-12-12

Built and released December 12, 2026. Tag: `v0.1.0-founder-preview-20261212`.

## Image identity

- Filename: `mi-linux-forky-founder-amd64.iso` (AMD64 / x86-64).
- Exact size: **3,055,550,464 bytes**.
- SHA256: `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`.
- [Stable download](https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso).
- [Versioned image](https://mi-linux.mannindustries.org/downloads/releases/2026-12-12/mi-linux-forky-founder-amd64.iso).
- [GitHub release record](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212) uses external ISO downloads and verification assets because the ISO exceeds GitHub's 2 GiB per-asset limit.

## Included refresh

**December 13 status correction:** the maintainer reports the earlier system and desktop issues resolved. Exact-image implementation corrections below are independently supported by payload inspection; broader runtime results remain attributed to the maintainer. The [status table](KNOWN-ISSUES.md) separates Resolved, Pending validation, Known active issue and Planned improvement. No confirmed latest-image system/desktop issue is established by the reviewed evidence.

This is an **offline refresh of the historical November 5 base**, not a fresh
Debian rebuild or new security baseline. Source publication is not APT rollout.

1. Visible executable **Install MI Linux** desktop launcher, with bounded
   session-user XDG directory delivery and GVfs trust retries. The existing
   `calamares-install-debian` command and installer internals are preserved.
2. Opaque GTK3/4, panel, taskbar preview and ArcMenu surfaces; dynamic opacity,
   gradients and Blur My Shell are disabled by default. The extension package,
   decorative alpha, artwork, layout and unrelated locks are preserved.
3. Original 3440×1440 boot/shutdown PNG bytes preserved. Plymouth caches scaled
   images until geometry changes and fits shared logical output bounds, with
   matching dark-blue padding. GRUB selects a native mode and proportionally
   pads the original artwork. Root and both live initrds carry the updated theme;
   legacy ISOLINUX artwork is unchanged.

The image also includes `mi-desktop-settings 0.1.0-2`: its app/core modules match repository code, including improved user-facing summaries and the Technical details presentation. This establishes delivery, not exact-image GUI acceptance or additional editing features. See [supported controls and limitations](MI-SETTINGS.md).

The final installed map has 1,774 package/version/architecture entries. Relative
to the immediate offline-refresh predecessor (SHA256
`4d92d02279ba70ec59c4be3fc34d418bccfb89716e464f2a3f7f5d07050b2be1`),
only `mi-linux-default-settings 0.1.0-23` and `mi-linux-branding 0.1.0-9`
changed package identities. This is not a claim that only two packages differ
from the original November image. The preceding refresh's component-license
notices and photograph exclusion remain intact.

## Verification and acceptance scope

### Completed GitHub issues

**Status: Resolved** — [#1 wallpaper synchronization retirement](https://github.com/robertlmann02/mi-linux/issues/1) and [#2 approved boot/shutdown artwork](https://github.com/robertlmann02/mi-linux/issues/2). These issues have been addressed through improvements to the MI Linux Founder Preview **2026-12-12**. The correction is documented in these release notes and the [technical resolution record](RESOLVED-ISSUES.md).

- **#1:** the former background desktop-to-login wallpaper synchronization used recurring user units, helpers and dedicated privilege grants. Retirement began with defaults `0.1.0-20`; the published image contains `mi-linux-default-settings 0.1.0-23`. Exact-image inspection confirms recurring synchronization is absent, including unowned overlay activation; the one-shot migration helper and static login/lock configuration are intentionally retained. GNOME wallpaper selection and existing artwork are preserved. This does not establish a cause for the separate historical VM freeze.
- **#2:** fixed-size/pre-letterboxed boot-menu presentation and repeated Plymouth scaling were replaced with native/proportional GRUB presentation and geometry-cached adaptive Plymouth fitting. `mi-linux-branding 0.1.0-9` includes the original distinct boot/shutdown PNGs in the root and both live initrds. Native synthetic-backend rendering passed the 12 refreshed boot/shutdown cases across six geometries; the maintainer also reports successful USB testing. Synthetic rendering is not broad physical-display or firmware certification; legacy ISOLINUX is unchanged.

The full-image checksum and USB read-backs identify the correction-bearing build. The historical November VM desktop transition remains **Pending validation**, not closed or declared fixed by either resolution.

Build verification compared the complete final extracted filesystem with the
staged tree, checked package/dependency state, all 688 inherited media checksum
entries, boot catalogs, hybrid partition metadata, and updated initrd contents.
Native Plymouth renders exercised boot and shutdown across six output geometries;
these synthetic-backend renders are not firmware or physical-boot tests.

The written USB was verified by complete ISO-length SHA256 read-back, including
an independent second read-back, then safely powered off. The maintainer tested
the resulting USB image, reported it good, and explicitly approved publication.
That report is separate from a newly installed-system acceptance test: no new
installation result is reported for this image. Secure Boot, broader hardware,
apps and gaming require their own testing.

The historical November-image VM desktop handoff froze after successful PAM
authentication. **Pending validation:** no retest of that transition on the December 12 image is recorded; it is neither a confirmed current failure nor a verified resolution. The
working physical reference installation has separate
[evidence and provenance limits](BARE-METAL-VALIDATION.md). The boot-menu
Debian-based graphical installer and separate Calamares path must not be
confused with validation of both installation paths. See the historical
[image audit](IMAGE-AUDIT-2026-12-11.md) and [known issues](KNOWN-ISSUES.md).

## Security and source

The retained historical package baseline is not freshly security-updated.
Debian Testing support and delayed snapshots have limitations described in
[SECURITY.md](../SECURITY.md). The release does not establish end-to-end signed
package-update delivery.

See the [current corresponding-source record](CORRESPONDING-SOURCE-2026-12-12.md)
for exact snapshot scope and remaining whole-image/native/vendor gaps. The
[November release notes](RELEASE-NOTES-2026-11-05-v3.md) remain historical.
