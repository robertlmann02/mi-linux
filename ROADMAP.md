# MI Linux roadmap

This is a direction and acceptance-gate list, not a dated delivery promise.
The public Founder Preview supports evaluation and installation with appropriate backups and hardware checks; a [physical reference installation](docs/BARE-METAL-VALIDATION.md) is observed working. No new version,
release or tag is announced here.

## First: extend and retain the tested foundation

- Investigate the desktop freeze in the tested VM configuration; retain the working physical-reference result separately, without confusing PAM authentication with desktop acceptance.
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
