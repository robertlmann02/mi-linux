# Licenses and branding

## Current owner-authorized component scope

On December 12, 2026, the project owner authorized **GNU GPL version 3 only**
for original MI-owned code, configuration, packaging and project-owned public-key
material. The full, unmodified license text is in
[MI-owned components GPLv3](../LICENSES/MI-OWNED-COMPONENTS-GPL-3.0.txt).
The scope declaration is this document and each package's `debian/copyright`,
not an assertion that the entire image or repository history is GPL-licensed.

- Build scripts retain [GPLv3](../LICENSES/BUILD-SCRIPTS-GPL-3.0.txt).
- MI Settings retains its existing **GPL-3-or-later** notice, unchanged.
- Documentation retains [CC BY-SA 4.0](../LICENSES/DOCUMENTATION-CC-BY-SA-4.0.txt).
- MI Linux/Mann Industries names, logos, boot and shutdown images, wallpapers
  and visual identity remain **All Rights Reserved / Mann Industries-owned**,
  under [Branding Rights](../BRANDING-RIGHTS.md).
- Third-party software retains its own licenses, copyright and attribution.
  Dependencies selected by MI packages are not relicensed by the MI owner grant.

The owner authorized project-owned artwork for official MI Linux distribution;
this does not grant unofficial remix branding rights or GPL-license the images.
Unofficial remixes must remove MI Linux/Mann Industries branding and must not
present themselves as official builds. Plymouth code/configuration is distinct
from the reserved PNG/SVG images it displays. The project public key is unchanged;
its grant does not cover other archives' keys or involve a signing-key rotation.

## Component inventories and release boundaries

All nine Debian source packages have component-specific `debian/copyright`
inventories. The eight previously unresolved MI-owned permission records are
resolved for the current component scope by the owner's December 12 grant.
The third-party Hyundai photograph and its GNOME catalog entry are excluded from
current candidate source inputs and future package payloads. No permission for
that photograph is inferred; historical Git/source-snapshot records are retained.
All other MI wallpapers and normal default references remain intact.

These changes do not modify the existing public ISO or installed systems and do
not establish new media acceptance. A successful package build or source CI run
does not prove native/vendor license completeness, whole-ISO corresponding
source, installer readiness or security coverage. Preserve upstream notices and
source archives. Published recipe and installer exports are partial historical
corresponding-source work, not complete whole-ISO source closure or a
byte-identical reproducibility claim. Read the exact
[historical coverage and unresolved items](CORRESPONDING-SOURCE-2026-11-05-v3.md).
