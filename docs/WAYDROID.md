# Founder Preview — Waydroid optional integration scope

Waydroid runs an Android environment on a compatible Linux system. It is an
optional project direction, **not a validated capability of the historical
Founder Preview image**. Do not install the preview on a working computer
to evaluate it.

## What current source implements

The Welcome application's reviewed catalog can request installation of the
`waydroid` package through MI Update Manager. That uses the configured APT sources
and reports failure if the package or required dependencies are unavailable.
It does not automatically add an unreviewed repository, initialize Android,
enroll signing keys, or demonstrate a working Android session.

## Separate validation requirements

- The exact running kernel needs compatible Android Binder IPC and the device or
  binderfs integration required by the selected runtime; another installed
  compatible kernel is not enough. Static inspection of the public image found
  `CONFIG_ANDROID_BINDER_IPC=m` but `CONFIG_ANDROID_BINDERFS` not set. This is not
  accepted Waydroid integration; see the [exact-image audit](IMAGE-AUDIT-2026-12-11.md).
- Kernel modules, permissions, graphics acceleration, display/session support,
  container startup, Android image provenance and networking need testing.
- Secure Boot requires validation of the actual boot chain and any required
  third-party modules. Do not disable signature checking as an undocumented fix.
- Applications, proprietary Google services and account access have their own
  compatibility, licensing and privacy requirements. Their inclusion or support
  is not implied.

The project has not published an accepted end-to-end Waydroid setup for this
image. Installation of a package is not that acceptance. Use the
[hardware evidence matrix](HARDWARE.md), [gaming scope](GAMING.md), and
[release gates](RELEASE-CHECKLIST.md) to report results separately.

For platform requirements, consult the upstream
[Waydroid documentation](https://docs.waydro.id/). Upstream instructions do not
establish MI Linux image compatibility or authorize changes to a working system.
