# Corresponding-source status: Founder Preview 2026-12-12

Image: **3,055,550,464 bytes**, SHA256
`be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`.
This record supplements, rather than rewrites, the
[historical November source record](CORRESPONDING-SOURCE-2026-11-05-v3.md).

## Published source scope

The release's Git source contains the reviewed first-party package sources,
configuration, assets and regression tests. The three-change successor was
prepared from `75a8fd8eaa4975c4f24e86869d09118c453c03a1` plus 17 scoped
source/test paths. Its frozen source inventory contains 408 files; the final
manifest SHA256 is
`0b145977fb50abad3ed5ad3067b812fa1dadb91fb8b6baadf5f8a23e56b3afe8`.
This identifies a build-input inventory, not a downloadable whole-ISO source
archive or the later publication commit's file count. Release documentation and
website metadata were added after image construction and are not runtime inputs.

The successor's source changes are:

- [Default settings](../packages/mi-linux-default-settings/) revision `0.1.0-23`:
  opaque GTK, panel and menu defaults with blur disabled.
- [Branding](../packages/mi-linux-branding/) revision `0.1.0-9` and matching
  [Plymouth overlay](../config/includes.chroot/usr/share/plymouth/themes/mi-linux/):
  adaptive geometry and caching with unchanged original boot/shutdown PNGs.
- [GRUB helper](../scripts/configure-grub-artwork.py) and
  [binary hook](../config/hooks/normal/9000-mi-linux-boot-branding.hook.binary):
  native mode and proportionally padded full original artwork.
- [Legacy Calamares source assets](../config/profiles/legacy-calamares/includes.chroot/):
  desktop launcher and session-user delivery/trust helper. These sources describe
  the refreshed historical image; they do not enable the legacy installer in
  current clean-build profiles that exclude it.
- Regression tests for artwork, opaque defaults and package revisions.

The image inherits earlier offline-refresh first-party changes and the
historical installer derivatives; this is not a clean build of current main.
The original boot PNG SHA256 is
`1a8dcdc53aed6e23beb846778d864b0194059da3f9a7a409b319e987e99dc1c6`;
the shutdown PNG SHA256 is
`3fb16709a0a94738f01fa32dce0f6fcd2cbbe6f399c8ccd133a069caed340659`.
The complete final map has 1,774 installed package/version/architecture entries.
Only the two package revisions above changed identity from the immediate
`4d92d02279ba70ec59c4be3fc34d418bccfb89716e464f2a3f7f5d07050b2be1`
predecessor, not from the original November image.

## Coverage limits

The existing [audited historical exports](CORRESPONDING-SOURCE-2026-11-05-v3.md#published-audited-source-assets)
remain relevant for the unchanged MI-modified installer components and the
historical recipe. They do not contain the December successor changes listed
above. Their original hashes and source inventory remain historical.

The 408-file snapshot and current repository do **not** supply or verify every
native Debian, vendor or firmware source archive, all preceding assembly inputs,
or complete whole-image corresponding source. Status-derived source references
are lookup aids, not authenticated source acquisition. Complete standalone or
byte-for-byte ISO reproducibility has not been demonstrated.

Owner-approved GPLv3 scope for original MI-owned components, the existing
MI Settings GPL-3-or-later grant, upstream notices and reserved Mann Industries
artwork are distinct. The excluded Hyundai photograph is absent from the new
image. These component-level changes do not retroactively close historical or
whole-image licensing/source gaps. Consult individual package notices and
[branding rights](../BRANDING-RIGHTS.md) before redistribution.

Source publication is independent of ISO hosting, GitHub Release assets,
signing, APT promotion, and installed-system acceptance. See the
[release notes](RELEASE-NOTES-2026-12-12.md) for the exact USB test scope.
