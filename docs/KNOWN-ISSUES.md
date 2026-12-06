# Known issues — Founder Preview 2026-11-05 v3

> **Experimental live USB evaluation only. Not production-ready or installation-ready. The maintainer reports a successful physical live-USB boot; installation was NOT tested by the maintainer. VM installed-system login/desktop handoff freezes despite successful PAM authentication.**

Built November 5, 2026; released December 5, 2026. Exact ISO SHA256: `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`.

## Physical live USB

Maintainer-reported successful boot. Full ISO-length USB read-back matches the published SHA256. This is not an installation pass.

## Installed UEFI boot

Passed separately: media-detached VM boot reached GDM through the installed EFI loader.

## Installed account audit

Passed separately: stock-created UID/GID 1000 account, sudo membership, locked root, no retained live account or enabled GDM autologin. This does not establish a usable desktop.

## Installed login / desktop

FAILED acceptance: GDM handoff visually froze. Retained logs prove PAM authenticated and GNOME Shell started; this is not a wrong-password diagnosis. Root cause remains unresolved.

## MI Settings / Evolution GUI

Unverified in the actual installed user desktop; no successful launch/interaction acceptance is claimed.

## Late installer cleanup audit

Incomplete: final apt-get clean and apt-cache gencaches boundaries were not retained. Earlier passed source/account/boot checks remain valid but do not fill this gap.

## Secure Boot / hardware coverage

Secure Boot unverified. One physical USB boot is not broad firmware, GPU, Wi-Fi, suspend, BIOS-installed boot or hardware compatibility certification.

## Package baseline / security

Historical frozen package baseline, built November 5, 2026; publication on December 5, 2026 is not a new security update, APT rollout or fresh image rebuild.

## POSIX ACL preservation

SquashFS creation warned about unrecognised system.posix_acl attributes in TPM state and journal paths. ACL preservation is not claimed; no permission repair is claimed.

## Installer presentation

The graphical installer retains stock Debian branding. Older Calamares instructions/screenshots do not describe this preview installer.

## Optional installer requests

Offline optional console-setup, console-setup-linux, kbd, qemu-guest-agent and liburing2 requests failed and were not added. Snapshot/Founder DNS failures and an optional debian-tor group warning remain recorded; they are not claimed fixed.

## Corresponding source

The public repository contains project source, but is not yet the complete corresponding source for this exact ISO. The build recipe revision is bd188be0fbf11b58d822dfebf20fe5743bacfbf6, which is not present in public main. Frozen source-policy/live-build adapters, account/schema guards, installer integration and v3 installer-source-cache derivatives are not fully published. Do not treat a checkout of main or a GitHub source archive as a reproducible recipe for this ISO. A reviewed corresponding-source export remains outstanding; private build logs and workspaces are not published.

See [release notes](RELEASE-NOTES-2026-11-05-v3.md) and [live USB guidance](INSTALL.md).
