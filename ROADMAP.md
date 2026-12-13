# MI Linux roadmap

This is a direction and acceptance-gate list, not a dated delivery promise.
The public Founder Preview supports evaluation and installation with appropriate backups and hardware checks; a [physical reference installation](docs/BARE-METAL-VALIDATION.md) is observed working. No new version,
release or tag is announced here.

## Current status — December 13, 2026

**Resolved:** the December 12 download includes the launcher repair, opaque defaults, adaptive boot artwork and MI Settings presentation documented in the [status table](docs/KNOWN-ISSUES.md); the maintainer reports earlier system/desktop issues resolved. **Pending validation:** the historical November VM desktop transition has not been retested on this build. **Known active issue:** none confirmed for the latest system/desktop in the reviewed evidence. **Planned improvement:** the expanded features and infrastructure below are not implied delivered.

## First: extend and retain the tested foundation

### Completed in Founder Preview 2026-12-12

- **Status: Resolved — [#1 wallpaper synchronization retirement](https://github.com/robertlmann02/mi-linux/issues/1):** recurring synchronization and dedicated activation/privileges removed; the one-shot retirement migration and static appearance remain.
- **Status: Resolved — [#2 approved boot/shutdown artwork](https://github.com/robertlmann02/mi-linux/issues/2):** original artwork delivered with adaptive Plymouth and proportional GRUB presentation.

See the [technical resolution and validation record](docs/RESOLVED-ISSUES.md). These completed items are not outstanding roadmap work. Historical requests remain available in GitHub; future compatibility checks do not reopen the resolved implementation corrections.

### Remaining validation and improvements

- Revalidate the historical November VM desktop transition on the exact December 12 image; retain pass/fail evidence without assuming the historical failure is active or resolved. Keep physical-reference results and PAM authentication separate from desktop acceptance.
- Complete installer finish/cleanup evidence, installed-user safety and media-detached boot/desktop tests.
- Verify live-session responsiveness and actual application launch/interaction on the exact final image.
- Retain honest source coverage and close remaining whole-image source/licensing gaps.
- Validate signed package metadata, exact dependency transactions and real client updates independently of source merges.

## Next: make evaluation easier

- Replace older reference images with public-safe screenshots tied to a tested image hash.
- Improve Welcome, Update Manager and MI Settings clarity while keeping unimplemented actions explicit.
- Collect reproducible GPU, Wi-Fi, audio, suspend, printer and firmware reports.
- Test accessibility and document practical workarounds without promising certification.
- Validate recovery and backup guidance in disposable environments.

## Later: expand only after validation

- Test Secure Boot and optional Waydroid/kernel integration before claiming support.
- Improve optional gaming/app paths with component-specific acceptance evidence.
- Prepare quarterly candidates with curated feature inputs and expedited security review.
- Promote a replacement image only after its declared release gates pass or its
  narrower experimental scope is explicitly approved and disclosed.

See [current issues](docs/KNOWN-ISSUES.md), [update policy](docs/UPDATES.md),
[testing](docs/TESTING.md), and [release checklist](docs/RELEASE-CHECKLIST.md).
