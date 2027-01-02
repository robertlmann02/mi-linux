# MI Linux roadmap

## MI Linux 2027.1

Desktop and Server move through testing separately. Both Alpha 1 editions support installation on compatible physical computers and in virtual machines. Our [published installation results](https://mi-linux.mannindustries.org/release-notes.html) cover virtual machines.

- **Alpha · Available now.** We’re testing installation, startup, networking and updates. Reports from physical computers and virtual machines help us identify what to fix next.
- **Beta.** We plan to test more hardware and expand checks for encrypted storage, upgrades and recovery.
- **Release candidate.** We’ll repeat installation and upgrade tests, review security findings and verify downloads and documentation for each edition.
- **Stable release.** We’ll publish each edition’s support period and maintenance details when it meets the [release requirements](next/RELEASE.md).

We review MI Linux quarterly on January 1, April 1, July 1 and October 1. Urgent security issues are reviewed as they arise. Testing determines release dates. A quarterly review doesn’t necessarily produce a new ISO.

[See the testing guide](docs/testing-program.md) · [Share a test result](https://github.com/robertlmann02/mi-linux/issues/new/choose)

## Founder Preview · December 2026

The [physical reference installation](docs/BARE-METAL-VALIDATION.md) and [December 12 corrections](docs/KNOWN-ISSUES.md) belong to the Founder generation. The following checks and plans are separate from 2027.1.

### Completed in Founder Preview 2026-12-12

- **Status: Resolved — [#1 wallpaper synchronization retirement](https://github.com/robertlmann02/mi-linux/issues/1):** recurring synchronization and dedicated activation/privileges removed; the one-shot retirement migration and static appearance remain.
- **Status: Resolved — [#2 approved boot/shutdown artwork](https://github.com/robertlmann02/mi-linux/issues/2):** original artwork delivered with adaptive Plymouth and proportional GRUB presentation.

See the [technical resolution and validation record](docs/RESOLVED-ISSUES.md). These completed items are not outstanding roadmap work. Historical requests remain available in GitHub; future compatibility checks do not reopen the resolved implementation corrections.

### Remaining validation and improvements

- Pending validation: repeat the historical November VM desktop transition on the exact December 12 image; retain pass/fail evidence without assuming the historical failure is active or resolved. Keep physical-reference results and PAM authentication separate from desktop acceptance.
- Complete installer finish/cleanup evidence, installed-user safety and media-detached boot/desktop tests.
- Verify live-session responsiveness and actual application launch/interaction on the exact final image.
- Retain honest source coverage and close remaining whole-image source/licensing gaps.
- Validate signed package metadata, exact dependency transactions and real client updates independently of source merges.

### Next: make evaluation easier

- Replace older reference images with public-safe screenshots tied to a tested image hash.
- Improve Welcome, Update Manager and MI Settings clarity while keeping unimplemented actions explicit.
- Collect reproducible GPU, Wi-Fi, audio, suspend, printer and firmware reports.
- Test accessibility and document practical workarounds without promising certification.
- Validate recovery and backup guidance in disposable environments.

### Later: expand only after validation

- Test Secure Boot and optional Waydroid/kernel integration before claiming support.
- Improve optional gaming/app paths with component-specific acceptance evidence.
- Prepare quarterly candidates with curated feature inputs and expedited security review.
- Promote a replacement image only after its declared release gates pass or its
  narrower experimental scope is explicitly approved and disclosed.

See [current issues](docs/KNOWN-ISSUES.md), [update policy](docs/UPDATES.md),
[testing](docs/TESTING.md), and [release checklist](docs/RELEASE-CHECKLIST.md).
