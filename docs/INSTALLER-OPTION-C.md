# Historical installer proposal: Option C

**Historical design reference, not instructions for the public November 5 v3 ISO.**
The [December 11 exact-image audit](IMAGE-AUDIT-2026-12-11.md) confirms a boot-menu
Debian-based graphical installer with MI-modified components **and** a separate
Calamares desktop path. The latter remains unverified. A [working physical reference installation](BARE-METAL-VALIDATION.md) is documented separately; its installer path is not established. This proposal does not establish either path's actual acceptance.
See the [Founder installation guide](INSTALL.md#founder) and [Founder known issues](KNOWN-ISSUES.md#founder).

The earlier proposal kept Debian/live-build and polished Calamares rather than
porting Fedora's Anaconda tooling. Its source changes proposed a 960×680 window,
`prompt-install: true`, `disable-cancel-during-exec: true`, 4 GB/32 GB welcome
thresholds, and a three-slide flow explaining choices, target-disk risk and the
final confirmation. Those UI thresholds were not measured MI Linux requirements.

Historical paths included `config/includes.chroot/etc/calamares/settings.conf`,
`branding/mi-linux/branding.desc`, `modules/welcome.conf` and
`branding/mi-linux/show.qml` beneath that directory. Their presence in history or
current source is not evidence of the installer used by any specific ISO.

Do not revert current code or restore old installer behavior by copying this
proposal. New installer work must identify the approved engine and exact image,
then verify real target account safety, late cleanup, media-detached boot and
responsive login/desktop. See [release checklist](RELEASE-CHECKLIST.md).
