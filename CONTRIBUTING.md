# Contributing to MI Linux

Useful contributions include beginner-friendly documentation, redacted hardware
reports, focused bug fixes, translations, accessibility reports and reproducible tests.
Mann Industries maintains MI Linux. Follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Before opening an issue

Read [known issues](docs/KNOWN-ISSUES.md) and search existing issues. Identify
whether you tested the historical ISO, a package upgrade, or current source.
Use the bug, hardware, feature or documentation template. Do not install this
experimental preview on a working system to produce a report.

Include exact image SHA256/source commit, mode (live/installed/source), firmware
mode, relevant component versions, expected/actual behavior, and safe reproduction
steps. Redact logs under the [privacy guidance](PRIVACY.md). Report vulnerabilities
through [Security](SECURITY.md), not a detailed public bug.

## Sending a change

1. Fork the repository and create a focused branch from `main`.
2. Read [architecture](docs/ARCHITECTURE.md) and the relevant component documentation.
3. Keep code, tests, user documentation and package metadata consistent. Preserve
   upstream notices and existing user data, preferences and desktop-policy locks.
4. Run the targeted tests described in [Testing](docs/TESTING.md). Record exact
   commands, outcomes and environment limitations in your pull request.
5. Explain user impact, scope, regression risks and how to verify the change.

Source checks do not prove an ISO boots, a graphical app works, an installer
succeeds, or an APT upgrade reaches users. State which checks were actually run.
Do not include built images, secrets, private host configuration, personal logs,
or generated build debris in a pull request. Historical `source-snapshots/`
are release evidence: do not silently rewrite them to match current code.

## Releases and review

Changes require maintainer review. Contributors must not represent unaccepted
builds as official releases, replace a published filename with different bytes,
or publish new tags/releases as part of an ordinary documentation or code change.
See [release gates](docs/RELEASE-CHECKLIST.md). No acceptance or response time is guaranteed.

## Licensing

Contribute only material you have permission to share under the applicable
existing project/component license. Documentation uses CC BY-SA 4.0; build scripts
use GPLv3. Preserve third-party licenses and read [Branding Rights](BRANDING-RIGHTS.md):
permission to modify code does not grant rights to reuse official visual identity
in unofficial remixes. Raise unclear license scope rather than inventing a grant.
