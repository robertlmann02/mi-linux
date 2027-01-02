# Founder Preview quarterly ISO candidate automation

`scripts/quarterly-iso-rebuild.sh` prepares a candidate. Its presence does not
prove the timer is installed, the builder is reachable, an image completed or a
quarterly release occurred. Current public media is unchanged by documentation.

## Intended schedule and boundaries

The design schedules candidate work after the quarter's package preparation,
on the second day of January, April, July and October. Review the active script
and timer definitions before setting a real schedule. No public replacement is
authorized solely by a successful build.

## Review before execution

The wrapper can fetch source, reset/clean a remote builder checkout, prepare a
quarterly plan, invoke privileged live-build, copy candidate artifacts and compute
checksums. Use a dedicated disposable amd64 builder and explicitly configured
runner/builder locations. **Do not run it against a valuable working checkout.**
Review `MI_LINUX_RELEASE_DATE`, builder/user/repository, local candidate root and
public-staging options in the actual script; do not assume its defaults are your
approved environment. An off-cycle run must explicitly select the intended
quarter rather than accidentally selecting a future target.

## Required evidence

Retain source/input receipts, actual stage completion, final ISO metadata,
checksum read-back after transfer and blockers. A timer firing, worker dispatch,
copy completion or checksum is not image acceptance. Follow [Testing](TESTING.md)
and [release process](RELEASE-PROCESS.md), distinguishing live evaluation from
installation. Identify the actual installer from the image rather than assuming
Calamares. Do not call an experimental preview “stable” because it has a fixed filename.

On failure, preserve logs and the existing public download. Do not change the
snapshot cohort, signing trust or required features merely to complete automation.
