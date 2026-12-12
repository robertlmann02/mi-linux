# Licenses and branding

The existing project declarations are:

- Build scripts: [GPLv3](../LICENSES/BUILD-SCRIPTS-GPL-3.0.txt).
- Documentation: [CC BY-SA 4.0](../LICENSES/DOCUMENTATION-CC-BY-SA-4.0.txt).
- MI Linux/Mann Industries identity and artwork: **All Rights Reserved / Mann Industries-owned**,
  under [Branding Rights](../BRANDING-RIGHTS.md).

Third-party software retains its own licenses, copyright and attribution notices.
These declarations do not relicense inherited code or settle ambiguous individual
file scope. Unofficial remixes must remove MI Linux/Mann Industries branding and
must not present themselves as official builds.

## Component inventories and remaining permissions

Each of the nine Debian source packages now has a component-specific
`debian/copyright` inventory. MI Settings retains its existing GPL-3-or-later
notice. Build-script and documentation declarations do not automatically license
other application code, configuration, archive-key data, or third-party artwork.

Eight package inventories still identify files for which an authoritative
permission determination has not been established. `LicenseRef-PermissionNotSpecified`
records that unresolved status; it is not a new license or redistribution grant.
New binary distribution of affected components remains blocked until the relevant
owner/upstream permissions are clarified. A successful package build or source CI
run does not clear that gate. Reserved Mann Industries branding terms likewise do
not establish ownership of third-party material merely because it is bundled.

Preserve source archives and notices when redistributing. Published recipe and
installer exports are partial corresponding-source work, not complete whole-ISO
source closure or a byte-identical reproducibility claim. Read the exact
[historical coverage and unresolved items](CORRESPONDING-SOURCE-2026-11-05-v3.md).
This page summarizes existing notices; it does not grant new branding rights.
