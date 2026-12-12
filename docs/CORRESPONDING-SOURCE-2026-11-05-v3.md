# Corresponding-source status: November 5, 2026 v3

**Historical Founder Preview source coverage; not a stable-release or complete source-closure claim.**

December 12, 2026 documentation correction: a [physical reference installation](BARE-METAL-VALIDATION.md) is observed working. The retained desktop failure is specific to the tested VM configuration; this correction changes neither ISO bytes nor source-coverage gaps.

Image identity: 3,011,379,200 bytes, SHA256
`1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`.
A public project HEAD alone was not the source recipe for this image. The
historical recipe was `bd188be0fbf11b58d822dfebf20fe5743bacfbf6`, followed by
three installer derivatives at revision `+mi20261105.4`.

## Additive source snapshot

[`source-snapshots/2026-11-05-v3`](../source-snapshots/2026-11-05-v3/) contains:

- The complete audited installer export, including all modified readable runtime
  files, original packaging/orchestration/fixture source with generic build-only
  paths, complete native Debian source tarballs and signed descriptors for
  base-installer 1.226, live-installer 58 and apt-setup 1:0.198, upstream copyrights,
  full GPL texts, original/export hash manifests, whole-package change inventory
  and portable reconstruction instructions/checker.
- A 264-entry original recipe inventory checked against the historical Git blob
  map. The larger release source archive retains all 222 functional/source/asset/
  test/license/build-documentation entries; 42 non-build publication files are
  explicitly omitted. One executable recipe file has a documented generic
  workspace/fixture-user substitution; no runtime payload byte is rewritten.
- 1,774 installed package/version/architecture entries with upstream source lookup
  references. Those references are **not** proof that every native source archive
  has been obtained or verified.

These exports preserve the historical recipe rather than changing newer source
to match it. The archive README in this snapshot documents the larger archive
layout; the artwork/full recipe files are in that prepared archive, not duplicated
in this Git snapshot. The [December 11 exact-image audit](IMAGE-AUDIT-2026-12-11.md)
confirmed the three modified installer udebs match the published inventory, and
also confirmed a separate Calamares desktop path remains in the image. Neither
installer path is recommended; correspondence is not runtime or rights closure.

## Published audited source assets

The following immutable source archives are published on the
[GitHub prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105)
and website:

- [Combined audited source](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-audited-source.tar.gz)
- [Modified installer sources](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/mi-linux-2026-11-05-v3-installer-source.tar.gz)
- [SHA256 manifest](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS)
- [Manifest signature](https://mi-linux.mannindustries.org/downloads/sources/2026-11-05-v3/SOURCE-ASSET-SHA256SUMS.asc)

Both archive downloads and the signed checksum manifest were read back from
GitHub and the website and compared with the audited local bytes. This verifies
publication integrity, not full-ISO source closure or runtime acceptance.

| Filename | Bytes | SHA256 |
|---|---:|---|
| `mi-linux-2026-11-05-v3-audited-source.tar.gz` | 41732711 | `f711af074ceee99eaa4da31379fcb032d57762bae2ddb083806b8173ae3ab1d1` |
| `mi-linux-2026-11-05-v3-installer-source.tar.gz` | 991602 | `8dc342b17027e85b134a0e95e8e37155cf02f4a89d985fadcb0acbb53ef72d75` |

The combined archive contains per-file checksums, type/mode/link inventory and
transparent original-to-export hash manifests. Its recursive scan inspected
1,007 entries across the outer archive and all three nested native source
archives: no private network/workspace identifiers, credential patterns, GPS
metadata, unsafe/special archive entries or unexpected executable binaries were
found. All 33 public-key files parsed without secret-key packets. The nine links
are seven relative source/package links and two explicit build-host live-build
tool references. All 40 image assets were metadata-inspected. These counts are
archive-member counts, not an invented count of installed packages or tests.

## Executed checks and retained limitations

- Compared complete stock and derivative udeb payload/control tar inventories,
  ownership, modes and links. Every non-control change in the three named
  derivatives is covered by readable **byte-unchanged** exported runtime source.
- Verified the three native `.dsc` signatures with the Debian developer keyring;
  verified native source tarball SHA256 and byte sizes against signed descriptors.
- Counted and rehashed all 45 pinned policy-bundle entries; no extra/missing
  regular files. The original manifest and its pin remain unchanged.
- Exercised the new portable helper in **read-only check mode** against all three
  exact stock udebs and eight runtime overlays. No package/ISO build or new VM
  test was performed.
- Parsed 34 Python source files. Of 34 shebang-selected shell syntax checks, 33
  passed. The historical `add-calamares-desktop-icon` recipe script fails `sh -n`
  at line 43 because the previous `for` line has `: do`, not `; do`. It remains
  unchanged in the source archive; this is not a repaired/newly validated recipe.

This makes the historical recipe and the named installer modifications available
as audited source exports. It does **not** establish complete verified source
closure for the whole ISO. Remaining concrete items:

1. Retrieve/verify the rest of the native source archives and exact signed source
   index mappings; the status-derived reference map alone is not that work.
2. Supply the preceding image-assembly workspace inputs required by the retained
   historical orchestration scripts (earlier ISO/filesystem trees, metadata and
   fixtures) before claiming a standalone or byte-identical ISO reconstruction.
3. Record an authoritative explicit license scope for historical MI-only installer
   helpers without individual license headers. Original upstream notices and the
   project's existing build-script license declaration are retained; this export
   does not fabricate a grant or relicense inherited code.
4. Verify exact vendor ONLYOFFICE source correspondence, other vendor/firmware
   source availability and whole-image source/licensing closure.

Physical USB boot was user-reported successful. Installed desktop handoff failed in the tested VM configuration
after authentication; incomplete target audit evidence and unverified Secure
Boot remain separate issues. Source publication does not change those results.
