#!/usr/bin/env bash
# Build a fresh MI Linux ISO every quarterly release cycle.
# Intended runner: an always-on automation host/user timer.
# Intended builder: an x86_64 Linux host reachable over SSH.
set -euo pipefail

export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

RUNNER_REPO="${MI_LINUX_RUNNER_REPO:-${MI_LINUX_PI_REPO:-$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)}}"
BUILDER_HOST="${MI_LINUX_BUILDER_HOST:-builder.example.internal}"
BUILDER_USER="${MI_LINUX_BUILDER_USER:-builder}"
BUILDER_REPO="${MI_LINUX_BUILDER_REPO:-/srv/mi-linux-build/mi-linux}"
REMOTE_URL="${MI_LINUX_REMOTE_URL:-https://github.com/robertlmann02/mi-linux.git}"
BRANCH="${MI_LINUX_BRANCH:-main}"
LOCAL_CANDIDATE_ROOT="${MI_LINUX_LOCAL_CANDIDATE_ROOT:-$RUNNER_REPO/out/quarterly-candidates}"
LOG_ROOT="${MI_LINUX_LOG_ROOT:-$RUNNER_REPO/out/quarterly-rebuild-logs}"
PUBLISH_CANDIDATE_TO_PUBLIC="${MI_LINUX_PUBLISH_CANDIDATE_TO_PUBLIC:-0}"
PUBLIC_CANDIDATE_ROOT="${MI_LINUX_PUBLIC_CANDIDATE_ROOT:-/srv/mi-linux-downloads/quarterly-candidates}"

mkdir -p "$LOG_ROOT" "$LOCAL_CANDIDATE_ROOT"
RUN_STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
LOG_FILE="$LOG_ROOT/quarterly-iso-rebuild-$RUN_STAMP.log"
exec > >(tee -a "$LOG_FILE") 2>&1

log() { printf '[%s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"; }
fail() { log "ERROR: $*"; exit 1; }

quarter_release_date() {
  python3 - <<'PY'
import datetime as dt
now = dt.date.today()
# Manual invocations use the current quarter, never a future feature cohort.
print(dt.date(now.year, ((now.month - 1) // 3) * 3 + 1, 1).isoformat())
PY
}

RELEASE_DATE="${MI_LINUX_RELEASE_DATE:-$(quarter_release_date)}"
# Values below cross a remote shell boundary: refuse metacharacters and
# destructive/path-traversal destinations before contacting the builder.
for value in "$BUILDER_HOST" "$BUILDER_USER" "$BUILDER_REPO" "$REMOTE_URL" "$BRANCH"; do
  case "$value" in ''|*[!a-zA-Z0-9_./:@+-]*) fail 'Unsafe remote build parameter' ;; esac
done
case "$BUILDER_REPO" in /|*/../*|*/..) fail 'Unsafe builder repository path' ;; /*) ;; *) fail 'Builder repository must be absolute' ;; esac
python3 - "$RELEASE_DATE" <<'PY'
import datetime as dt
import sys
day = dt.date.fromisoformat(sys.argv[1])
if day.isoformat() != sys.argv[1] or day.day != 1 or day.month not in (1, 4, 7, 10) or day > dt.date.today():
    raise SystemExit('Release date must be a current/past canonical quarter start')
PY
: "${MI_LINUX_ONLYOFFICE_SHA256:?Stage and pin the reviewed ONLYOFFICE input on the builder}"
case "$MI_LINUX_ONLYOFFICE_SHA256" in *[!a-f0-9]*|'') fail 'Invalid vendor SHA256' ;; esac
[ "${#MI_LINUX_ONLYOFFICE_SHA256}" -eq 64 ] || fail 'Invalid vendor SHA256 length'
RELEASE_COMPACT="${RELEASE_DATE//-/}"
REMOTE="${BUILDER_USER}@${BUILDER_HOST}"
REMOTE_OUT="${BUILDER_REPO}/out/quarterly-iso/${RELEASE_DATE}"
ISO_NAME="mi-linux-forky-founder-amd64-${RELEASE_COMPACT}.iso"
LOCAL_OUT="$LOCAL_CANDIDATE_ROOT/$RELEASE_DATE"
mkdir -p "$LOCAL_OUT"

log "MI Linux quarterly ISO rebuild starting"
log "release_date=$RELEASE_DATE"
log "builder=$REMOTE"
log "builder_repo=$BUILDER_REPO"
log "local_candidate_out=$LOCAL_OUT"

cd "$RUNNER_REPO"
REVIEWED_RELEASE=$(python3 ./scripts/build-inputs.py release-date)
[ "$RELEASE_DATE" = "$REVIEWED_RELEASE" ] || fail 'Release date is not the version-controlled reviewed input cohort'
git fetch origin "$BRANCH"
LOCAL_HEAD="$(git rev-parse HEAD)"
ORIGIN_HEAD="$(git rev-parse FETCH_HEAD)"
log "runner_repo_head=$LOCAL_HEAD origin_$BRANCH=$ORIGIN_HEAD"

CHECK_FILE=$(mktemp "$LOG_ROOT/builder-check.XXXXXXXX")
trap 'rm -f -- "$CHECK_FILE"' EXIT
if ! ssh -o BatchMode=yes -o ConnectTimeout=20 "$REMOTE" 'hostname; uname -m' >"$CHECK_FILE" 2>&1; then
  cat "$CHECK_FILE" || true
  rm -f -- "$CHECK_FILE"
  fail "builder is unreachable; leaving existing public ISO untouched"
fi
cat "$CHECK_FILE"
rm -f -- "$CHECK_FILE"

ssh "$REMOTE" "set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
arch=\$(uname -m)
[ \"\$arch\" = x86_64 ] || { echo \"Builder must be x86_64, got \$arch\" >&2; exit 2; }
mkdir -p \"$(dirname "$BUILDER_REPO")\"
if [ ! -d \"$BUILDER_REPO/.git\" ]; then
  git clone \"$REMOTE_URL\" \"$BUILDER_REPO\"
fi
cd \"$BUILDER_REPO\"
[ -z \"\$(git status --porcelain --untracked-files=normal)\" ] || { echo 'Builder working tree is dirty' >&2; exit 2; }
git fetch origin \"$BRANCH\"
git checkout \"$BRANCH\"
git merge --ff-only \"origin/$BRANCH\"
[ \"\$(git rev-parse HEAD)\" = \"$ORIGIN_HEAD\" ] || { echo 'Builder source does not match fetched runner revision' >&2; exit 2; }
[ -z \"\$(git status --porcelain --untracked-files=normal)\" ] || { echo 'Builder working tree is dirty; preserve and review it' >&2; exit 2; }
printf 'builder_head='
git rev-parse HEAD
./scripts/validate-tree.sh
python3 ./scripts/mi-linux-quarterly-update.py --release-date \"$RELEASE_DATE\" --mode prepare
sudo -n ./auto/clean
sudo -n ./auto/config
sudo -n env MI_LINUX_ONLYOFFICE_SHA256=\"$MI_LINUX_ONLYOFFICE_SHA256\" ./auto/build
mkdir -p \"$REMOTE_OUT\"
iso=''
for candidate in live-image-amd64.hybrid.iso mi-linux-live-image-amd64.hybrid.iso mi-linux-forky-founder-amd64.iso; do
  if [ -s \"\$candidate\" ]; then iso=\"\$candidate\"; break; fi
done
[ -n \"\$iso\" ] || { echo 'No ISO output found after build' >&2; exit 3; }
cp -f \"\$iso\" \"$REMOTE_OUT/$ISO_NAME\"
cd \"$REMOTE_OUT\"
sha256sum \"$ISO_NAME\" > \"$ISO_NAME.sha256\"
sha512sum \"$ISO_NAME\" > \"$ISO_NAME.sha512\"
cp -f \"$BUILDER_REPO/out/quarterly-release/$RELEASE_DATE/quarterly-update-report.md\" . 2>/dev/null || true
cp -f \"$BUILDER_REPO/out/quarterly-release/$RELEASE_DATE/quarterly-update-report.json\" . 2>/dev/null || true
printf 'remote_iso='; realpath \"$ISO_NAME\"
cat \"$ISO_NAME.sha256\"
"

rsync -av --delete "$REMOTE:$REMOTE_OUT/" "$LOCAL_OUT/"
(cd "$LOCAL_OUT" && sha256sum -c "$ISO_NAME.sha256" && sha512sum -c "$ISO_NAME.sha512")
log "local_checksums_verified=yes"

if [ "$PUBLISH_CANDIDATE_TO_PUBLIC" = "1" ] && sudo -n true 2>/dev/null; then
  log "copying verified candidate artifacts into public-staging candidate directory"
  sudo mkdir -p "$PUBLIC_CANDIDATE_ROOT/$RELEASE_DATE"
  sudo rsync -a --delete "$LOCAL_OUT/" "$PUBLIC_CANDIDATE_ROOT/$RELEASE_DATE/"
  sudo find "$PUBLIC_CANDIDATE_ROOT/$RELEASE_DATE" -type f -exec chmod 0644 {} +
  sudo find "$PUBLIC_CANDIDATE_ROOT/$RELEASE_DATE" -type d -exec chmod 0755 {} +
  log "public_candidate_out=$PUBLIC_CANDIDATE_ROOT/$RELEASE_DATE"
else
  log "public candidate copy skipped; either disabled or passwordless sudo unavailable"
fi

log "MI Linux quarterly ISO rebuild complete"
log "log_file=$LOG_FILE"
log "iso=$LOCAL_OUT/$ISO_NAME"
