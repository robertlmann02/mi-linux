# Founder Preview testing and what a pass means

For 2027.1 Desktop and Server, see the [testing program](testing-program.md) and [developer checks](../next/README.md).

Tests must identify the exact source revision or image SHA256, scope, environment,
command and result. Use disposable fixtures/VM disks, not another person's desktop.

## Source regression checks

From the repository root with declared test dependencies available:

```sh
python3 -m unittest discover -s tests -v
```

Targeted examples:

```sh
python3 -m unittest discover -s tests -p 'test_mi*.py' -v
python3 -m unittest discover -s tests -p 'test_wallpaper_sync_retirement.py' -v
```

These check source/model/package behavior. A mock, parsed file, widget-construction
smoke test or dependency simulation is not GUI interaction, real package delivery,
ISO boot or installation acceptance. Missing GTK/display dependencies should be
reported as skips/blockers, not invented passes.

## Image and installation checks

**December 13, 2026 status:** the maintainer reports earlier system/desktop issues resolved. The historical November VM desktop transition has not been retested on the December 12 image and is Pending validation, not a confirmed current failure or verified resolution. Exact payload inspection and the remaining runtime gates are separated in [release status](KNOWN-ISSUES.md).

Record independently: static image discovery; BIOS and UEFI live boot;
responsive actual desktop; app interaction; installer completion including late
finish hooks; installed-user safety; media-detached installed boot; desktop
login/handoff; update-source/trust preservation; and hardware/Secure Boot results.
Tie every result to the final bytes. Rebuilding invalidates earlier image acceptance.

For the public November 5 v3 image, installed UEFI boot/account audit passed
separately in the tested VM configuration, but that VM desktop froze after PAM authentication. A [physical reference installation](BARE-METAL-VALIDATION.md) was independently observed working on December 12, 2026; its exact original ISO and installer path are not established. This is not
a password-failure diagnosis. Secure Boot and complete late cleanup evidence remain
unverified. [Known issues](KNOWN-ISSUES.md) retain the full distinction.

## Before publication

Use [release checklist](RELEASE-CHECKLIST.md) and [release process](RELEASE-PROCESS.md).
Report failed, incomplete and unverified items individually. A build exit code,
checksum or completed plan does not authorize publication. A narrower experimental
live-evaluation scope does not imply installation acceptance.
