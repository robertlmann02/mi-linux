# Founder Preview — physical installation and VM test results

**December 13, 2026 current-status cross-reference:** the observations below are preserved as a dated physical-reference and historical November-VM record. The maintainer now reports earlier system/desktop issues resolved; revalidation of the historical VM desktop transition on the December 12 image is pending, with no retest or proven current failure/resolution. See [current release status](KNOWN-ISSUES.md) and [December release notes](RELEASE-NOTES-2026-12-12.md). Historical wording below is not a latest-image defect label.

## Working physical installation — December 12, 2026

The maintainer reports successfully installing MI Linux on a physical PC and using
it successfully. A read-only inspection independently confirmed an installed
**MI Linux Founder Preview** system running from an internal NVMe/ext4 partition,
not a virtual machine or a mounted live-USB session.

The inspected session was active and unlocked. GNOME's display-configuration
service returned the current 3440 × 1440 desktop configuration. This is direct
physical-system evidence, not an inference from SSH reachability alone. The
maintainer then captured the actual desktop using GNOME's native screenshot UI;
the retrieved image visibly shows the installed desktop, MI Linux branding,
bottom taskbar and desktop icons. See [screenshots and provenance](SCREENSHOTS.md).

A separate approximately two-minute native screencast shows desktop navigation
and application windows on the same physical installation: GNOME Settings, Files,
Evolution's first-run wizard, Welcome and MI Settings. The full-duration public
copy masks local identifying details and personal usage statistics. This provides
direct evidence of those rendered windows and recorded interactions, not full
mail-account, settings-change, gaming, installer or broad hardware acceptance.

Observed software and graphics:

| Component | Installed version or observation |
|---|---|
| MI Linux | Founder Preview, Debian/Forky-based |
| Kernel | `6.19.8+deb14-amd64` |
| Desktop | GNOME `49.5-1`, Wayland |
| Compositor components | Mutter `49.4-1` |
| Runtime components | GLib `2.88.0-1`, GJS `1.88.0-1` |
| Graphics | Intel Arc Pro B50, `xe` kernel driver |
| MI applications | Welcome `0.1.0-7`, Update Manager `0.1.0-5`, MI Settings `0.1.0-1` installed |

These results support the maintainer's report of a working bare-metal installation.
They do not support the earlier blanket assertion that MI Linux can only be used
as live-USB media or cannot provide an installed desktop.

## Separate issue: tested virtual-machine configuration

A retained VM test reached the installed boot/login stages but encountered a
GNOME desktop handoff freeze after successful authentication. That observation
belongs to the **tested virtual-machine configuration**. Its root cause remains
unresolved; the working physical installation means it must not be described as
an established failure of all MI Linux installations.

The inspected physical installation uses the same listed GNOME/Mutter/GLib/GJS
versions involved in that investigation. This comparison does not establish
which VM device, driver, configuration or other factor caused the failure.

## What this inspection does and does not establish

- The maintainer's successful physical installation and use are recorded as
  owner-reported results; installed-system identity, storage, virtualization state,
  active session and functional display query were independently inspected.
- This was an existing reference installation, not a new unattended installation
  test. The installation-media information file was unavailable, so no exact
  original ISO hash or installer-path provenance is inferred from this inspection.
- It does not certify every PC, GPU, game, Secure Boot configuration, installer
  pathway, recovery operation or update transition.
- The existing downloadable image has not been rebuilt or replaced by these
  documentation changes. Its [identity and static audit](IMAGE-AUDIT-2026-12-11.md)
  remain separate from current source and this physical-system observation.
- Back up important data before installing, verify the download, and check the
  destination drive carefully. See [Founder installation guidance](INSTALL.md#founder),
  [hardware notes](HARDWARE.md) and [VM-specific known issues](KNOWN-ISSUES.md).

## Documentation correction

Earlier documentation generalized the VM result into product-wide
“live-USB evaluation only” and “installation not recommended” conclusions, and
incorrectly said the maintainer had not tested installation. Those statements
are superseded by this physical-installation record. The original VM evidence
is retained with its environment scope rather than erased or called repaired.

Preview status, security-baseline limitations, corresponding-source gaps and
unresolved redistribution permissions are independent questions. They are not
resolved merely by a working desktop, and they must not be used to misstate
what was observed on physical hardware.
