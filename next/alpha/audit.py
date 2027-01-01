import sys
import subprocess as s
import pathlib as pl

if not __debug__:
    raise RuntimeError("validation requires assertions")
P = pl.Path
p = P(sys.argv[1])
fs = p / "tree/live/filesystem.squashfs"


def cat(name):
    return s.check_output(["unsquashfs", "-processors", "1", "-cat", fs, name]).decode()


import apt_pkg

apt_pkg.init()
status = p / "installed.status"
status.write_text(cat("var/lib/dpkg/status"))
inv = {
    x["Package"]: x["Version"]
    for x in apt_pkg.TagFile(status.open())
    if x.get("Status") == "install ok installed"
}
recorded = {
    x.split("\t")[1].split(":")[0]: x.split("\t")[2]
    for x in (p / "inventory.tsv").read_text().splitlines()
    if x.startswith("ii ")
}
assert inv == recorded and "mi-linux-core" in inv and not cat("etc/machine-id").strip()
assert all(
    x.split(":")[1].startswith(("!", "*")) for x in cat("etc/shadow").splitlines()
)
src = cat("etc/apt/sources.list.d/debian.sources")
assert [l for l in src.splitlines() if l.startswith("URIs:")] == [
    "URIs: https://deb.debian.org/debian",
    "URIs: https://deb.debian.org/debian-security",
]
assert (
    src.count("Signed-By: /usr/share/keyrings/debian-archive-keyring.pgp") == 2
    and "Suites: trixie-security" in src
)
if "mi-linux-server" in inv:
    assert not {"openssh-server", "gnome-shell", "cockpit", "docker.io"} & inv.keys()
else:
    assert {
        "mi-linux-desktop",
        "mi-linux-gnome",
        "user-setup",
        "gnome-shell",
    } <= inv.keys()
print(len(inv), "installed; inventory, accounts, sources and profile checked")
