# Founder Preview source builds

For MI Linux 2027.1 Desktop and Server, use the [separate build and review tools](../next/README.md).

This is a contributor guide for isolated candidate work, not a recipe guaranteed
to reproduce the public historical ISO. Do not run builds on a working desktop
or in a checkout containing valuable uncommitted files. A build may run privileged
package tools, use significant disk/network resources and change its build tree.

## Prerequisites and review

Use an isolated Debian-compatible amd64 builder with `live-build`, Debian package
build tooling, and each package's declared Build-Depends. Read `auto/config`,
`auto/build`, `scripts/build-local-debs.sh`, package control files and hooks at
your exact revision before execution. Resolve dependencies against authenticated
archive metadata; third-party/local packages need separate source/license review.

Record the commit, dirty files, selected profile, repository/snapshot inputs and
exact local package bytes. Review the active source before treating a helper's
defaults as an approved release baseline. Package lists alone do not freeze all
bootstrap/chroot/binary inputs. Current source is not historical source closure.

## Source checks before a build

From a complete checkout, in a disposable workspace:

```sh
python3 -m unittest discover -s tests -v
```

The current `scripts/validate-tree.sh` delegates read-only source validation;
review helpers at your exact revision before running them, especially older
versions that cleaned Python caches. A passing source suite is not a boot or
installation pass.

For an individual package with its declared dependencies already installed:

```sh
(cd packages/mi-linux-default-settings && dpkg-buildpackage -us -uc -b)
```

Inspect resulting control metadata and payload before staging it. Package source
can use sibling paths, so keep the complete checkout. Do not replace a published
same-version binary with different bytes.

## Candidate execution boundary

`auto/build` delegates local package preparation and live-build. Its current helper
requires a staged reviewed ONLYOFFICE archive and `MI_LINUX_ONLYOFFICE_SHA256`
before clearing previous artifacts; it no longer implicitly downloads/repacks a
moving vendor payload. Review that exact helper before use. `auto/clean` purges
build state. The current `auto/config` defaults to `MI_LINUX_BUILD_PROFILE=live-only` (no
installer); `installer` explicitly requests Debian live installation with a
graphical frontend. Unknown profiles and direct installer-flag overrides are
rejected. These are source choices, not discovered historical ISO metadata.
Only execute the selected `auto/config` / `auto/build` sequence on the approved
disposable builder after checking the active profile and input contract; this
guide does not claim a successful image build from those commands.

The published historical image contains a boot-menu Debian-based graphical
installer with MI component modifications and a separate, unverified Calamares
desktop path. See [exact-image audit](IMAGE-AUDIT-2026-12-11.md) and the separate [working physical reference installation](BARE-METAL-VALIDATION.md). The current source default does not restrict installation of that historical ISO.
Newer source profile isolation/legacy-Calamares separation is future candidate
work, not a retroactive change to that image. Do not claim image metadata is fully known without an
actual discovery receipt for the exact candidate.

## Verification and troubleshooting

Inspect the resulting ISO and final SquashFS package state; record hashes and
source receipt. Then follow [Testing](TESTING.md) and [release process](RELEASE-PROCESS.md).
On dependency, archive, build or validation failure, retain logs and stop. Do not
silently substitute current packages, weaken trust or omit failed components.
See [source coverage](CORRESPONDING-SOURCE-2026-11-05-v3.md) for historical reconstruction gaps.
Upstream reference: [Debian Live Manual](https://live-team.pages.debian.net/live-manual/html/live-manual/index.en.html). Upstream general instructions do not substitute for this project's exact-input and acceptance records.