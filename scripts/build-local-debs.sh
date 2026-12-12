#!/bin/sh
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
# Validate the separately reviewed local vendor input BEFORE removing artifacts.
# A moving download URL is not a reproducible input or a trust anchor.
ONLYOFFICE_DEB="$ROOT/config/packages.chroot/onlyoffice-desktopeditors_amd64.deb"
: "${MI_LINUX_ONLYOFFICE_SHA256:?Set the reviewed SHA256 of the staged ONLYOFFICE deb}"
case "$MI_LINUX_ONLYOFFICE_SHA256" in *[!a-f0-9]*|'') echo 'Invalid ONLYOFFICE SHA256' >&2; exit 2 ;; esac
[ "${#MI_LINUX_ONLYOFFICE_SHA256}" -eq 64 ] || { echo 'Expected 64-hex SHA256' >&2; exit 2; }
[ -f "$ONLYOFFICE_DEB" ] && [ ! -L "$ONLYOFFICE_DEB" ] || { echo 'Stage the reviewed ONLYOFFICE deb first' >&2; exit 2; }
printf '%s  %s\n' "$MI_LINUX_ONLYOFFICE_SHA256" "$ONLYOFFICE_DEB" | sha256sum -c -
dpkg-deb -I "$ONLYOFFICE_DEB" >/dev/null
[ "$(dpkg-deb -f "$ONLYOFFICE_DEB" Package)" = onlyoffice-desktopeditors ] || { echo 'Unexpected vendor package identity' >&2; exit 2; }
[ "$(dpkg-deb -f "$ONLYOFFICE_DEB" Architecture)" = amd64 ] || { echo 'Unexpected vendor package architecture' >&2; exit 2; }
mkdir -p "$ROOT/config/packages.chroot"

# Keep live-build from seeing stale lower-version local packages.
# If both 0.1.0-1 and a newer rebuilt .deb are present, apt can select the
# stale one during binary archives and fail with a downgrade error.
# Most packages emit into packages/; MI Settings emits inside its source dir.
# Clean both layouts before building, including the live-build staging area.
find "$ROOT/packages" -maxdepth 2 -type f \
  \( -name 'mi-linux-*.deb' -o -name 'mi-linux-*.buildinfo' -o -name 'mi-linux-*.changes' \
     -o -name 'mi-desktop-settings_*.deb' -o -name 'mi-desktop-settings_*.buildinfo' \
     -o -name 'mi-desktop-settings_*.changes' \) -delete
rm -f "$ROOT"/config/packages.chroot/mi-linux-*.deb "$ROOT"/config/packages.chroot/mi-desktop-settings_*.deb

# Vendor input is staged and hash-reviewed separately; never fetch/repack a
# moving upstream payload implicitly as part of the distro package build.
for pkg in "$ROOT"/packages/*; do
  [ -d "$pkg/debian" ] || continue
  (cd "$pkg" && dpkg-buildpackage -us -uc -b)
done
find "$ROOT/packages" -maxdepth 2 -type f \
  \( -name 'mi-linux-*.deb' -o -name 'mi-desktop-settings_*.deb' \) \
  -exec cp -f {} "$ROOT/config/packages.chroot/" \;
ls -lh "$ROOT/config/packages.chroot"/*.deb
