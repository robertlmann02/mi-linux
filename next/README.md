# MI Linux 2027.1

Desktop and Server share a Debian 13 (Trixie) AMD64 Core. Desktop adds GNOME, Firefox ESR and Evolution. Server boots to a text login and does not install a graphical shell, SSH server or management console by default. This directory contains build and review tools, not an upgrade path from Founder Preview.

Looking for the published images? [Download Alpha 1](https://mi-linux.mannindustries.org/download.html#engineering-preview) and follow the [installation guide](https://mi-linux.mannindustries.org/install.html) for compatible 64-bit Intel or AMD physical computers and virtual machines with UEFI. The [testing guide](../docs/testing-program.md) explains how to share results. The developer checks below use separate builds.

## Check the packages

From `next/` on a disposable AMD64 Debian builder with Python 3 and dpkg:

```sh
python3 test.py
mkdir -p lab
python3 build.py lab/debs
```

The test builds all four packages twice and compares hashes and dependencies. Use a new output directory for each generation. The metapackages select dependencies; they are not a complete operating system.

## Exercise local staging

With apt, dpkg-dev, GnuPG and gpgv, as an unprivileged user in a private checkout without spaces:

```sh
chmod 700 staging
/usr/bin/python3 -I staging/stage.py refresh
/usr/bin/python3 -I staging/stage.py monitor
```

Each refresh uses a disposable signing identity and isolated APT state. Both suites must reject expired and modified metadata and retrieve exactly the expected packages before activation. Metadata lasts 72 hours. This is not a production trust root. Keep generated files outside commits.

## Live boot probes

Use a dedicated disposable Docker builder with noninteractive sudo for Docker, squashfs-tools, python3-apt and KVM. Review the scripts first. Run `bash alpha/toolbox.sh` once, then `bash alpha/build server` or `bash alpha/build desktop`. Never run `alpha/root.sh` on the host: it configures the container filesystem. The base image is pinned, but package archives move. The scripts retain build containers and output for inspection.

For a fresh output directory, set `run` to the generated directory basename and run:

```sh
bash alpha/media "$run"
/usr/bin/python3 -I alpha/audit.py "alpha/$run"
bash alpha/boot "$run" bios
bash alpha/boot "$run" uefi
```

The QEMU probes have no network or writable target disk. Inspect serial output; a timeout is not a pass. The Desktop probe recipe includes user-setup for live account creation. The Server probe has no provisioned administrator or installer. Neither probe establishes installation, Secure Boot, recovery or hardware compatibility. For the published Server ISO, see the [minimal installation using a serial console](https://mi-linux.mannindustries.org/install.html#server).

## Maintenance

`python3 units.py` generates and verifies five systemd user timer templates without installing them. Set `--workdir` to the absolute directory containing ops.py if different from `%h/mi-linux/next`. `--alert-script` accepts a local Python post-stop handler. Reviews cover advisory correlation every six hours, daily staging and dependency checks, weekly integrity and repeat builds, monthly Git restoration and quarterly [release criteria](RELEASE.md). A quarterly review cannot publish anything.

Keep `backup/images.json` private and include it and the reviewed scripts in `baseline.sha256`. Supply a JSON object mapping founder, core, desktop, server and mann to arrays of installed records (see `advisory.package`). Preserve each parent edition and ISO SHA-256 for shared Core rows. Founder uses Forky; Core, Desktop and Server use Trixie. Mann Industries packages require separate review. Missing inventories, absent advisories and unresolved coverage are not passes. Review `records/images-latest.json` alongside the current run status; an older report is not evidence of a successful refresh. Treat urgent findings independently of release dates. Run `bash next/ci/check.sh` from the repository root for offline source validation.

For an isolated review, first build and refresh staging as above. Create private `records/` and `backup/` directories. Supply a trusted Founder image's dpkg status as `backup/founder.status`, a bare repository at `backup/public.git` and matching `backup/history.bundle` with HEAD on main. Put the verified MI archive public keyring at `lab/mi.gpg`. Provide `lab/apt/apt.conf` with absolute isolated Etc, State, status, Cache and Log paths, empty dpkg status, AMD64 Trixie, updates and security sources with the Debian archive keyring, expiry checks and update error mode `any`. Record approved input hashes in `baseline.sha256` relative to this directory. Never use host APT state. Use a trusted, unprivileged account with python3-apt, curl, git, systemd and GnuPG.

Run `/usr/bin/python3 -I ops.py quarterly test` for a manual review. Replace quarterly with advisory, daily, weekly or monthly as appropriate. Manual runs still refresh local evidence. Advisory matches require human review; they do not prove vulnerability or remediation. Review reports locally; alert delivery, production keys and deployment settings are not included.
