# MI Linux screenshots and visual provenance

The [2027.1 Alpha 1 tour](https://mi-linux.mannindustries.org/tour-2027.html) shows the Desktop live session and installer, Server boot menu and a cropped login prompt from an updated Server installation. These are virtual machine captures, not Founder images.

## Founder Preview archive

**December 13, 2026 clarification:** this page retains the physical-reference capture provenance, not exact-download GUI acceptance. The December 12 image includes MI Settings 0.1.0-2's improved summaries/details, while the reference recording shows 0.1.0-1. The historical VM result below is not a current failure label; see [release status](KNOWN-ISSUES.md).

## Installed physical desktop — December 12, 2026

The README and the first desktop image on the website tour now use a **real
GNOME Wayland screenshot from an installed MI Linux physical reference system**.
The maintainer triggered the native GNOME capture; the resulting image was
retrieved directly and visually reviewed before publication.

![Installed MI Linux desktop captured December 12, 2026](assets/installed-desktop-2026-12.png)

- Original capture: **3440 × 1440**, December 12, 2026.
- README asset: `docs/assets/installed-desktop-2026-12.png`.
- Website asset: `website/assets/tour/installed-desktop-2026-12.png`.
- Published desktop images are identical **1920 × 804** proportional resizes of
  that capture, converted to RGB and saved without inherited image metadata.
- `website/assets/tour/installed-taskbar-2026-12.png` is a **1200 × 56** native-pixel
  crop from the same capture. It is a detail, not a second independent screenshot.
- The existing MI Linux artwork, branding, Home/Trash/Steam desktop icons and
  bottom taskbar were captured as displayed. No generated interface, replacement
  artwork, added annotation or simulated application was composited into the image.
- Full-image and full-resolution corner/taskbar inspection found no visible
  personal names, private hostnames, document titles, notifications or addresses.
  No pixel redaction was required. Private transfer paths are not published.

The inspected system identified itself as MI Linux Founder Preview, with GNOME
`49.5-1`, Mutter `49.4-1`, GLib `2.88.0-1`, GJS `1.88.0-1`, kernel
`6.19.8+deb14-amd64` and Intel Arc Pro B50 graphics using `xe`.

This is an **existing installed reference system**, not a capture of a newly
rebuilt ISO. Its exact original installation-media hash and installer path were
not recovered. Read [physical installation and VM results](BARE-METAL-VALIDATION.md)
for the distinction between observed physical operation, the maintainer's
successful installation/use report, and the retained VM-specific freeze.
Visible app icons are not proof of game compatibility or a complete application
test matrix.

## Installed desktop screencast

[Watch the recorded desktop interaction](assets/installed-desktop-demo-2026-12.mp4)
(MP4, approximately two minutes), captured by the maintainer on December 12, 2026.
The recording shows real desktop navigation and windows for GNOME Settings,
Files, Evolution's first-run wizard, Welcome and MI Settings on the inspected physical
installation. User-installed applications and games in the menu are not a list
of the downloadable image's default contents or proof of game performance.

The full recording duration is retained. For publication it is resized to
1920 × 804, encoded at 30 fps, and has clearly labeled privacy masks over local
account/device information, the Wi-Fi name and personal screen-time statistics.
Metadata is removed and web-friendly fast-start enabled. The recording contains
no audio stream. One-second full-frame samples and native-resolution application
samples were reviewed to identify the redactions. No application interface was
simulated or replaced, and no footage was trimmed. The applications shown are the
reference system's installed versions, not a preview of newer source-only UI changes.
Displayed security status is application output, not an independent security audit.
This demonstrates the recorded interactions, not a replay of installation or a
complete application, mail-account or gaming acceptance matrix.

## Retained historical references

Older assets are retained for provenance, not presented as current captures:

- `docs/assets/historical-desktop.png` and the website's
  `historical-desktop-reference*.png` remain historical illustrations/reference
  images with unverified capture provenance. They are no longer the README or
  primary tour desktop image.
- Their earlier privacy-safe crops removed the upper 96-pixel annotation while
  preserving the central artwork and taskbar. The two source encodings have
  different pixels and are not represented as identical captures.
- `website/assets/tour/historical-taskbar.png` remains an older reference detail,
  distinct from the newly captured installed-session taskbar.
- The website's boot-menu, startup, user-selection and password-screen captures
  remain individually labeled **historical**. The retained wallpaper is artwork.

Superseded annotated desktop variants were removed from the current asset tree
and their deployed URLs. This did not rewrite Git history or delete historical
release assets. No claim is made that old screenshots prove the current ISO's
installer behavior, installed applications, or a fix for the tested VM failure.

The [exact-image audit](IMAGE-AUDIT-2026-12-11.md) separately records the downloadable
image's boot-menu Debian-based GTK installer modifications and Calamares desktop
path. The physical screenshot is not a replay of either installation sequence.
Project artwork remains subject to [Branding Rights](../BRANDING-RIGHTS.md).
