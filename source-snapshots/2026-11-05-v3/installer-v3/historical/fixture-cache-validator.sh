#!/bin/sh
# Private source-policy content cache; installer RAM only, no phase state.
set -eu
pin=f69399c455b729dc29369ea70a0d22a261909206f9ae20da22729b8969e09e27
[ "$#" = 3 ] || exit 64
operation=$1 source=$2 cache=$3
case "$cache" in /build/mi-linux/approved-di-rebuild-20261105/media-bundle-cache-repair-20261105/fixtures/*/bundle) : ;; *) exit 75 ;; esac
parent=${cache%/*}
[ ! -L "$parent" ] && [ "$(readlink -f "$parent")" = "$parent" ] || exit 75
set -- $(LC_ALL=C ls -ldn "$parent")
case "$1:$3:$4" in drwxr-xr-x:0:0|drwx------:0:0) : ;; *) exit 75 ;; esac
physical () {
 p=$1
 while [ "$p" != / ] && [ -n "$p" ]; do
  [ ! -L "$p" ] && [ -d "$p" ] || return 1
  p=${p%/*}
 done
}
regular () {
 [ ! -L "$1" ] && [ -f "$1" ] || return 1
 set -- $(LC_ALL=C ls -ldn "$1")
 [ "$2" = 1 ]
}
verify () {
 v=$1
 physical "$v" || return 1
 regular "$v/SHA256SUMS" || return 1
 [ "$(sha256sum "$v/SHA256SUMS" | cut -d ' ' -f 1)" = "$pin" ] || return 1
 n=0
 while read -r digest rel; do
  case "$rel" in etc/apt/*|usr/share/keyrings/*) : ;; *) return 1 ;; esac
  case "$rel" in *..*|/*) return 1 ;; esac
  physical "${v}/${rel%/*}" && regular "$v/$rel" || return 1
  n=$((n+1))
 done < "$v/SHA256SUMS"
 [ "$n" = 45 ] || return 1
 (cd "$v" && sha256sum -c SHA256SUMS >/dev/null) || return 1
}
owned () {
 verify "$1" || return 1
 v=$1
 # Every cache entry is physical and privately owned; no extras or hardlinks.
 find "$v" -mindepth 0 | while IFS= read -r p; do
  [ ! -L "$p" ] || exit 1
  if [ -d "$p" ]; then
   set -- $(LC_ALL=C ls -ldn "$p")
   [ "$1:$3:$4" = drwx------:0:0 ] || exit 1
   if [ "$p" != "$v" ]; then
    rel=${p#"$v/"}
    grep -F "  $rel/" "$v/SHA256SUMS" >/dev/null || exit 1
   fi
  else
   set -- $(LC_ALL=C ls -ldn "$p")
   [ "$1:$2:$3:$4" = '-rw-r--r--:1:0:0' ] || exit 1
   rel=${p#"$v/"}
   [ "$rel" = SHA256SUMS ] || grep -qxF "$(sha256sum "$p" | cut -d ' ' -f 1)  $rel" "$v/SHA256SUMS" || exit 1
  fi
 done
}
case "$operation" in
 verify) owned "$cache" || exit 76 ;;
 init)
  # Never accept even a valid preexisting cache as initialization evidence.
  [ ! -e "$cache" ] && [ ! -L "$cache" ] || exit 77
  verify "$source" || exit 78
  umask 077
  stage=$(mktemp -d "$parent/.mi-founder-sources.XXXXXX") || exit 79
  trap 'rm -rf "$stage"' EXIT HUP INT TERM
  # Copy content only, not media metadata, and only manifest-allowlisted files.
  cat "$source/SHA256SUMS" > "$stage/SHA256SUMS"
  chmod 0644 "$stage/SHA256SUMS"
  while read -r digest rel; do
   mkdir -p "$stage/${rel%/*}"
   cat "$source/$rel" > "$stage/$rel"
   chmod 0644 "$stage/$rel"
  done < "$stage/SHA256SUMS"
  owned "$stage" || exit 80
  [ ! -e "$cache" ] && [ ! -L "$cache" ] || exit 77
  mv -T "$stage" "$cache" || exit 81
  trap - EXIT HUP INT TERM
  owned "$cache" || exit 76
  ;;
 *) exit 64 ;;
esac
