#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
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

ONLYOFFICE_DEB="$ROOT/config/packages.chroot/onlyoffice-desktopeditors_amd64.deb"
ONLYOFFICE_URL="https://download.onlyoffice.com/install/desktop/editors/linux/onlyoffice-desktopeditors_amd64.deb"
if [ ! -s "$ONLYOFFICE_DEB" ] || ! ar t "$ONLYOFFICE_DEB" >/dev/null 2>&1; then
  echo "Preparing ONLYOFFICE Desktop Editors for inclusion in the ISO..."
  tmp="$ONLYOFFICE_DEB.tmp"
  if [ -s "$ONLYOFFICE_DEB" ] && ! ar t "$ONLYOFFICE_DEB" >/dev/null 2>&1; then
    mv "$ONLYOFFICE_DEB" "$tmp"
  fi
  if [ ! -s "$tmp" ]; then
    curl -fL -C - --retry 3 --connect-timeout 30 -o "$tmp" "$ONLYOFFICE_URL"
  fi
  work=$(mktemp -d)
  dpkg-deb -R "$tmp" "$work"
  # Avoid optional font/EULA packages being pulled into unattended ISO builds.
  sed -i '/^Recommends:/d' "$work/DEBIAN/control"
  dpkg-deb -b "$work" "$tmp.repacked"
  rm -rf "$work"
  dpkg-deb -I "$tmp.repacked" >/dev/null
  ar t "$tmp.repacked" >/dev/null
  mv "$tmp.repacked" "$ONLYOFFICE_DEB"
  rm -f "$tmp"
fi
for pkg in "$ROOT"/packages/*; do
  [ -d "$pkg/debian" ] || continue
  (cd "$pkg" && dpkg-buildpackage -us -uc -b)
done
find "$ROOT/packages" -maxdepth 2 -type f \
  \( -name 'mi-linux-*.deb' -o -name 'mi-desktop-settings_*.deb' \) \
  -exec cp -f {} "$ROOT/config/packages.chroot/" \;
ls -lh "$ROOT/config/packages.chroot"/*.deb
