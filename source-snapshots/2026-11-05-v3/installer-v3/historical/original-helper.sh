#!/bin/sh
# PRIVATE PROPOSAL: never run against a host root; no target writes.
set -eu
[ "$#" = 4 ] || exit 64
root=$1 bundle=$2 phase=$3 state=$4
[ "$root" != / ] && [ -d "$root/etc/apt" ] || exit 65
[ "$(sha256sum "$bundle/SHA256SUMS" | cut -d ' ' -f 1)" = f69399c455b729dc29369ea70a0d22a261909206f9ae20da22729b8969e09e27 ] || exit 66
(cd "$bundle" && sha256sum -c SHA256SUMS >/dev/null) || exit 67
# Policy paths are pinned in the reviewed manifest. Reject unknown active inputs.
for dir in etc/apt/sources.list.d etc/apt/preferences.d etc/apt/keyrings etc/apt/trusted.gpg.d etc/apt/apt.conf.d; do
 [ -d "$root/$dir" ] || continue
 for f in "$root/$dir"/*; do
  [ -e "$f" ] || [ -L "$f" ] || continue
  rel=${f#"$root/"}
  case "$rel" in
   etc/apt/apt.conf.d/00InstallRecommends)
    [ "$(cat "$f")" = 'APT::Install-Recommends "false";' ] || exit 72; continue ;;
   etc/apt/apt.conf.d/00aptitude)
    [ "$(cat "$f")" = 'Aptitude::Get-Root-Command "sudo:/usr/bin/sudo";' ] || exit 72; continue ;;
  esac
  case "$dir:$f" in
   etc/apt/sources.list.d:*.list|etc/apt/sources.list.d:*.sources|etc/apt/preferences.d:*|etc/apt/keyrings:*|etc/apt/trusted.gpg.d:*|etc/apt/apt.conf.d:*)
    grep -F "  $rel" "$bundle/SHA256SUMS" | grep -qxF "$(sha256sum "$f" | cut -d ' ' -f 1)  $rel" || exit 68 ;;
  esac
 done
done
for rel in etc/apt/sources.list etc/apt/preferences etc/apt/trusted.gpg etc/apt/apt.conf; do
 if [ -e "$root/$rel" ] || [ -L "$root/$rel" ]; then
  grep -qxF "$(sha256sum "$root/$rel" | cut -d ' ' -f 1)  $rel" "$bundle/SHA256SUMS" || exit 69
 fi
done
(cd "$root" && sha256sum -c "$bundle/SHA256SUMS" >/dev/null) || exit 70
previous=none
[ ! -f "$state" ] || previous=$(cat "$state")
case "$previous:$phase" in
 none:copied|copied:copied|copied:base-apt|base-apt:base-apt|base-apt:apt-setup|apt-setup:apt-setup|apt-setup:final|final:final) : ;;
 *) exit 71 ;;
esac
# Only this installer-RAM/fixture evidence state is written, never the target.
printf '%s\n' "$phase" > "$state"
