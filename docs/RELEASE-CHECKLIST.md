# Founder Preview release checklist

For 2027.1 Desktop and Server, see the [edition-specific release criteria](../next/RELEASE.md).

Use this checklist for a new candidate; unchecked items are not historical passes.
No new release is authorized by this page. See [release process](RELEASE-PROCESS.md).

## Identity and inputs

- [ ] Record approved scope: live evaluation or installation.
- [ ] Record source commit, dirty inputs, local package identities/hashes and authenticated archive metadata.
- [ ] Discover exact image size/hash, boot menus, installer engine and final SquashFS package state; retain the receipt.
- [ ] Verify current wallpaper-sync retirement in final payload where claimed; do not infer it changed the public historical ISO.
- [ ] Preserve licenses, notices and public-safe corresponding source; disclose remaining gaps.

## Live evaluation

- [ ] Test BIOS and UEFI boot separately where in scope.
- [ ] Verify responsive actual desktop and branding after sustained use, not just a boot picture.
- [ ] Interact with Welcome, Settings/fallback, Update Manager and selected apps in the real session.
- [ ] Record failures, missing dependencies and unverified hardware separately.

## Installation scope only

- [ ] Identify and test the actual installer, not an assumed Calamares path.
- [ ] Complete installation and all late finish/cleanup hooks with retained evidence.
- [ ] Audit target users, groups, sudo/root state, live-account removal and autologin.
- [ ] Boot without installation media; test BIOS/UEFI installed modes separately where claimed.
- [ ] Authenticate and reach a responsive desktop; PAM success alone is insufficient.
- [ ] Verify preserved sources, architectures, archive key/trust and effective desktop policy.
- [ ] Perform a disposable real client update, including dependency additions/holds and old-updater transition where relevant.
- [ ] Verify backup/recovery paths without claiming a snapshot is an independent backup.

## Optional advertised capabilities

- [ ] Test Secure Boot on the exact signed boot chain before claiming support.
- [ ] Verify Waydroid kernel/runtime integration and optional drivers before claiming readiness.
- [ ] Verify effective firewall, update and scan configuration plus actual outcomes, not package presence alone.
- [ ] Tie each hardware/game/accessibility claim to recorded tests.

## Publication

- [ ] Validate acceptance report against exact final image; disclose narrower experimental scope and blockers.
- [ ] Publish matching SHA256/SHA512 and signatures only with verified key/fingerprint.
- [ ] Review warnings before download links, release notes, known issues and screenshot provenance.
- [ ] Obtain maintainer approval. Do not create a release/tag as a side effect of documentation work.
- [ ] Read back promised public artifacts/metadata and compare bytes/hashes.

For the existing November 5 v3 preview, consult [release notes](RELEASE-NOTES-2026-11-05-v3.md),
not this blank checklist. Desktop acceptance failed in the tested VM configuration; a [working physical reference installation](BARE-METAL-VALIDATION.md) was observed separately. Neither result fills every unchecked gate.
