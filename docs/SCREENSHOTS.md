# Visual references and provenance

The README and website desktop images are **historical illustrations/reference
images with unverified provenance**, not verified OS screenshots. Their composition
must not be taken as proof of a real desktop capture, installed applications,
runtime behavior, or acceptance of the downloadable November 5, 2026 v3 image.

## Privacy-safe desktop references

- `docs/assets/historical-desktop.png` is the README's cropped historical illustration.
- `website/assets/tour/historical-desktop-reference.png` is the website's primary
  desktop illustration, cropped from the retained lossless reference encoding.
- `website/assets/tour/historical-desktop-reference-jpeg.png` retains the crop of
  the older JPEG encoding as a lossless PNG. The JPEG and original PNG decode to
  different pixels, so they are not represented as one identical image.
- Both website desktop variants remove the entire top **96 pixels** of the
  original 1280 × 800 image and retain a **1280 × 704** image. The central approved
  artwork and lower taskbar are preserved pixel-for-pixel relative to their
  respective decoded originals. No replacement or generated artwork was added.
- `website/assets/tour/historical-taskbar.png` is the neutrally renamed original
  taskbar reference. Its bytes are unchanged. It is an illustration/reference
  detail, not evidence of a verified desktop session.

The superseded annotated desktop encodings and redundant taskbar aliases have
been removed from the current website asset tree. Deployment must also remove
those obsolete public asset paths, not merely update the HTML, to prevent old
annotated files remaining reachable. Git history and historical release assets
are outside this source-only remediation; no history rewrite is implied.

## Older captures and artwork

The retained boot-menu, startup, user-selection and password-screen captures are
labeled as **older-build historical captures**. They do not establish current
installer or desktop behavior. The wallpaper is retained artwork, not a capture.
App icons, branding and behavior can differ between illustrations, older captures,
current source, and the exact released ISO. Older Calamares or Debian-branded
screenshots cannot establish which path was tested. The [December 11 exact-image
audit](IMAGE-AUDIT-2026-12-11.md) confirms a boot-menu Debian-based GTK installer
with MI component modifications and a separate Calamares desktop path present
but unverified. Neither is recommended; visual branding is not proof of an
unmodified engine or successful installation.

Future verified screenshots should record the source image hash, live/installed
mode, capture stage and version, with personal data removed before publication.
Keep provenance and date/scope visible in captions. Project artwork remains
subject to [Branding Rights](../BRANDING-RIGHTS.md).
