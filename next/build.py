# SPDX-License-Identifier: GPL-3.0-only
import os
import sys
import subprocess
import tempfile
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir()
os.umask(0o022)
os.environ["SOURCE_DATE_EPOCH"] = "1798761600"
for slug, deps in {
    "core": "base-files, apt, ca-certificates, debian-archive-keyring, apparmor, nftables, unattended-upgrades, linux-image-amd64, systemd-sysv, debian-security-support",
    "gnome": "gnome-core, gdm3, network-manager, pipewire-audio, gnome-software, flatpak",
    "desktop": "mi-linux-core, mi-linux-gnome, firefox-esr, evolution",
    "server": "mi-linux-core, iproute2, systemd-resolved",
}.items():
    name = "mi-linux-" + slug
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        p = Path(tmp)
        p.chmod(0o755)
        (p / "DEBIAN").mkdir()
        d = p / "usr/share/doc" / name
        d.mkdir(parents=True)
        (d / "copyright").write_text(
            "Copyright 2027 Mann Industries\nGPL-3.0-only; see /usr/share/common-licenses/GPL-3\n"
        )
        if slug == "core":
            f = p / "usr/lib/mi-linux/release"
            f.parent.mkdir(parents=True)
            f.write_text(
                'NAME="MI Linux"\nID=mi-linux\nID_LIKE=debian\nVERSION_ID="2027.1~dev1"\nDEBIAN_CODENAME=trixie\n'
            )
        (p / "DEBIAN/control").write_text(f"""Package: {name}
Version: 2027.1~dev1
Architecture: amd64
Maintainer: Mann Industries <mi-linux-maintainers@mannindustries.org>
Section: metapackages
Priority: optional
Depends: {deps}
Description: MI Linux {slug} development profile for Debian 13
""")
        subprocess.run(
            [
                "dpkg-deb",
                "--root-owner-group",
                "--build",
                tmp,
                str(out / (name + ".deb")),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
