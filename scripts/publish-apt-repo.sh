#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C.UTF-8
export LANG=C.UTF-8

# Publish the MI Linux apt repository to the configured public repository root.
# Default source is this repo's local ./packages directory for forky-founder.
# forky-tester is intentionally separate: it only publishes packages from
# TESTER_SRC_DIR (default: ./packages-tester) or TESTER_SRC_HOST:TESTER_SRC_DIR.
# Set SRC_HOST/SRC_DIR only when intentionally publishing founder packages from
# a remote builder.

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
PROJECT_ROOT=$(cd -- "$SCRIPT_DIR/.." && pwd)
REPO=${REPO:-/srv/mi-linux-apt}
GPGHOME=${GPGHOME:-/srv/mi-linux-archive-gpg}
SRC_HOST=${SRC_HOST:-}
SRC_DIR=${SRC_DIR:-$PROJECT_ROOT/packages}
TESTER_SRC_HOST=${TESTER_SRC_HOST:-}
TESTER_SRC_DIR=${TESTER_SRC_DIR:-$PROJECT_ROOT/packages-tester}
KEY_UID=${KEY_UID:-mi-linux-archive@mannindustries.org}
# Provisioning/rotating archive trust is a separate reviewed operation.
KEY_FINGERPRINT=${KEY_FINGERPRINT:-0094056963428AE05D79A4DB027156E99ED09243}
case "$KEY_FINGERPRINT" in
  *[!A-F0-9]*|'') echo 'Expected an uppercase archive key fingerprint' >&2; exit 2 ;;
esac
[ "${#KEY_FINGERPRINT}" -eq 40 ] || { echo 'Expected a 40-hex archive key fingerprint' >&2; exit 2; }

if ! sudo -n true 2>/dev/null; then
  echo "This publisher needs passwordless sudo on the repository host." >&2
  exit 1
fi

TMPDIR=$(mktemp -d)
trap 'rm -rf "$TMPDIR"' EXIT

# Check the existing primary secret-key fingerprint BEFORE touching the public
# repository. A missing key is a hard error, never a reason to create new trust.
actual_fp=$(sudo GNUPGHOME="$GPGHOME" gpg --batch --with-colons --list-secret-keys "$KEY_FINGERPRINT" |
  awk -F: '$1 == "fpr" && !seen { print $10; seen=1 }')
[ "$actual_fp" = "$KEY_FINGERPRINT" ] || {
  echo 'Archive signing key missing or fingerprint mismatch; provision separately.' >&2
  exit 1
}
KEY_UID=$KEY_FINGERPRINT


stage_deb() {
  local file=$1 dest=$2 name arch target
  name=$(dpkg-deb -f "$file" Package) || return 1
  arch=$(dpkg-deb -f "$file" Architecture) || return 1
  case "$name" in mi-linux-*|mi-desktop-settings) ;; *)
    echo "Refusing unexpected package: $name" >&2; return 1 ;;
  esac
  case "$arch" in all|amd64) ;; *)
    echo "Refusing unsupported architecture: $arch" >&2; return 1 ;;
  esac
  target="$dest/$(basename -- "$file")"
  if [ -e "$target" ]; then
    cmp -s -- "$file" "$target" || {
      echo "Conflicting artifacts with the same filename: $(basename -- "$file")" >&2
      return 1
    }
  else
    cp -- "$file" "$target"
  fi
}

copy_debs() {
  local host=$1
  local src=$2
  local dest=$3
  local file pattern remote_stage
  mkdir -p "$dest"
  if [ -n "$host" ]; then
    # Restrict collection to parent and one nested artifact layout. Missing
    # optional globs are normal; founder presence is checked before publishing.
    for pattern in 'mi-linux-*.deb' 'mi-desktop-settings_*.deb' \
                   '*/mi-linux-*.deb' '*/mi-desktop-settings_*.deb'; do
      remote_stage=$(mktemp -d "$TMPDIR/remote.XXXXXX")
      scp -q -o BatchMode=yes -o ConnectTimeout=10 "$host:$src/$pattern" "$remote_stage/" || true
      for file in "$remote_stage"/*.deb; do
        [ -f "$file" ] || continue
        stage_deb "$file" "$dest" || return 1
      done
    done
  else
    [ -d "$src" ] || return 0
    while IFS= read -r -d '' file; do
      stage_deb "$file" "$dest" || return 1
    done < <(find "$src" -maxdepth 2 -type f \
      \( -name 'mi-linux-*.deb' -o -name 'mi-desktop-settings_*.deb' \) -print0)
  fi
}

check_existing_debs() {
  local staged=$1 pool=$2 file target
  for file in "$staged"/*.deb; do
    [ -f "$file" ] || continue
    target="$pool/$(basename -- "$file")"
    if sudo test -e "$target" && ! sudo cmp -s -- "$file" "$target"; then
      echo "Refusing to overwrite published artifact: $(basename -- "$file"). Bump its version." >&2
      return 1
    fi
  done
}

sudo mkdir -p \
  "$REPO/pool/forky-founder/main/m/mi-linux" \
  "$REPO/pool/forky-tester/main/m/mi-linux" \
  "$REPO/dists/forky-founder/main/binary-amd64" \
  "$REPO/dists/forky-tester/main/binary-amd64" \
  "$GPGHOME"
sudo chown -R root:root "$REPO" "$GPGHOME"
sudo chmod 755 "$REPO"
sudo chmod 700 "$GPGHOME"

copy_debs "$SRC_HOST" "$SRC_DIR" "$TMPDIR/forky-founder"
if ! compgen -G "$TMPDIR/forky-founder/*.deb" >/dev/null; then
  if [ -n "$SRC_HOST" ]; then
    echo "No MI Linux founder .deb packages copied from $SRC_HOST:$SRC_DIR" >&2
  else
    echo "No MI Linux founder .deb packages found in $SRC_DIR" >&2
  fi
  exit 1
fi

copy_debs "$TESTER_SRC_HOST" "$TESTER_SRC_DIR" "$TMPDIR/forky-tester"

# Additive publication: preserve existing packages, especially an absent tester
# input. Never reuse a public filename for different bytes. Validate both suites
# before copying either one. Founder packages never automatically enter tester.
for suite in forky-founder forky-tester; do
  check_existing_debs "$TMPDIR/$suite" "$REPO/pool/$suite/main/m/mi-linux"
done
for suite in forky-founder forky-tester; do
  for file in "$TMPDIR/$suite"/*.deb; do
    [ -f "$file" ] || continue
    sudo install -m 0644 -- "$file" "$REPO/pool/$suite/main/m/mi-linux/"
  done
done

if ! sudo GNUPGHOME="$GPGHOME" gpg --batch --list-secret-keys "$KEY_FINGERPRINT" >/dev/null 2>&1; then
  echo 'Archive key disappeared before signing; refusing publication.' >&2
  exit 1
fi

sudo GNUPGHOME="$GPGHOME" gpg --export "$KEY_UID" | sudo gpg --dearmor -o "$REPO/mi-linux-archive-keyring.gpg.tmp"
sudo mv "$REPO/mi-linux-archive-keyring.gpg.tmp" "$REPO/mi-linux-archive-keyring.gpg"
sudo GNUPGHOME="$GPGHOME" gpg --armor --export "$KEY_UID" | sudo tee "$REPO/mi-linux-archive-keyring.asc" >/dev/null

make_release_conf() {
  local suite=$1
  cat >"$TMPDIR/apt-release-$suite.conf" <<CONFEOF
APT::FTPArchive::Release::Origin "Mann Industries";
APT::FTPArchive::Release::Label "MI Linux";
APT::FTPArchive::Release::Suite "$suite";
APT::FTPArchive::Release::Codename "$suite";
APT::FTPArchive::Release::Architectures "amd64";
APT::FTPArchive::Release::Components "main";
APT::FTPArchive::Release::Description "Mann Industries Linux $suite repository";
CONFEOF
}

for suite in forky-founder forky-tester; do
  sudo mkdir -p "$REPO/dists/$suite/main/binary-amd64"
  make_release_conf "$suite"
  (cd "$REPO" && sudo dpkg-scanpackages --arch amd64 "pool/$suite" /dev/null) | sudo tee "$REPO/dists/$suite/main/binary-amd64/Packages" >/dev/null
  sudo gzip -9c "$REPO/dists/$suite/main/binary-amd64/Packages" | sudo tee "$REPO/dists/$suite/main/binary-amd64/Packages.gz" >/dev/null
  (cd "$REPO" && sudo apt-ftparchive -c "$TMPDIR/apt-release-$suite.conf" release "dists/$suite") | sudo tee "$REPO/dists/$suite/Release" >/dev/null
  sudo GNUPGHOME="$GPGHOME" gpg --batch --yes --pinentry-mode loopback --default-key "$KEY_UID" --clearsign -o "$REPO/dists/$suite/InRelease" "$REPO/dists/$suite/Release" >/dev/null
  sudo GNUPGHOME="$GPGHOME" gpg --batch --yes --pinentry-mode loopback --default-key "$KEY_UID" -abs -o "$REPO/dists/$suite/Release.gpg" "$REPO/dists/$suite/Release" >/dev/null
done

sudo tee "$REPO/README.txt" >/dev/null <<'READMEEOF'
MI Linux apt repository

Deb822 source:
Types: deb
URIs: https://apt.mannindustries.org
Suites: forky-founder
Components: main
Signed-By: /usr/share/keyrings/mi-linux-archive-keyring.gpg

Testing channel for early package validation only:
Suites: forky-tester

Public key:
https://apt.mannindustries.org/mi-linux-archive-keyring.asc
READMEEOF

printf 'Published MI Linux apt repo to %s\n' "$REPO"
printf 'forky-founder package count: '
sudo find "$REPO/pool/forky-founder" -type f -name '*.deb' | wc -l
printf 'forky-tester package count: '
sudo find "$REPO/pool/forky-tester" -type f -name '*.deb' | wc -l
