#!/bin/sh
# Source-local live-build extension. Never patch the host's live-build files.
. /usr/lib/live/build.sh
Create_apt_sources_list ()
{
    # Isolate the upstream function definition so recursion is impossible.
    (
        . /usr/share/live/build/functions/sourcelist.sh
        Create_apt_sources_list "$@"
    ) || return $?
    python3 "${LIVE_BUILD}/../../scripts/build-inputs.py" reconcile chroot/etc/apt
}
