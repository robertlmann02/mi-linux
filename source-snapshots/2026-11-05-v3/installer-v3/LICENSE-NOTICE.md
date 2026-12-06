# Preserved license provenance

This export does not erase, replace or invent historical copyright grants.

- The complete unmodified native Debian source archives under `upstream/` retain
  their original copyright notices, license statements and packaging metadata.
- base-installer's `debian/copyright` identifies Tollef Fog Heen and GPL version 2.
- live-installer's `debian/copyright` identifies Otavio Salvador and Daniel Baumann
  and GPL version 2 or later.
- apt-setup's `debian/copyright` identifies Joey Hess and GPL version 2 or later.
- Full GPL version 2 and version 3 texts are provided in `LICENSES/`.
- The historical recipe's original `LICENSES/BUILD-SCRIPTS-GPL-3.0.txt` declares
  GPLv3 for MI Linux build scripts. Its exact original declaration is retained
  in the separate recipe export, supplemented by a full GPLv3 text.
- Historical MI-only installer helper files do not carry individual copyright/
  license headers. The project build-script declaration and inherited upstream
  notices are preserved here; this export does not fabricate an authoritative
  standalone license declaration for those additions or assert that a build-script
  declaration overrides an upstream runtime license. Recording that explicit
  scope is a remaining provenance item.
- The new portable `repack-derivatives.py` export utility declares
  GPL-3.0-or-later. This new utility's notice does not relicense the historical
  runtime payload or any native source.
- Public keyring files in the unchanged runtime bundle are data used by APT.
  Their presence does not include secret keys or expand the license of other code.

The MI-modified runtime is dated November 5, 2026 in the historical manifests;
export-only build path changes are dated December 6, 2026 and identified by
old/new hashes in `EXPORT-MANIFEST.json`. No modification date is silently
inserted into the hash-pinned runtime files.
