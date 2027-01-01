# Quarterly decision record — one per edition
January, April, July and October 1 at 05:00 America/New_York annually. YYYY.1 through YYYY.4. 2027.1 begins development. Never auto-promote. All checks initially pending; attach artifacts by digest. Defer rather than waive.
- Confirm reviewed main commit, clean inputs, source correspondence, redistribution approval, package SBOM, provenance and independent rebuild comparison.
- Resolve security report and advisories; document tested kernel, firmware, drivers, dependencies, performance, stability and regression fixes.
- Review GNOME, native apps, accessibility, installer, server roles, recovery, upgrade path and hardware matrix for each applicable edition.
- Verify final images, BIOS/UEFI, Secure Boot, encryption, identity, offline access, installed boot and restore by hash. Review documentation, support dates, known limitations and release notes.
- Separate signer verifies immutable hashes and approval; sign SHA256/SHA512 and archive metadata. Independently verify staged downloads and negative tests. Keep previous generation. Require explicit promotion and post-publish verification; withdraw compromised generation and issue a higher signed correction, never silently replace bytes.
