import os
import sys
import subprocess as sp
import json
import datetime as dt
import fcntl
import hashlib
import re
import tempfile
import apt_pkg
import xml.etree.ElementTree as ET
from pathlib import Path as P
from zoneinfo import ZoneInfo

os.chdir(P(__file__).resolve().parent)
os.umask(0o077)
if not __debug__ or os.getuid() == 0:
    sys.exit("use unprivileged Python with assertions enabled")
mode = sys.argv[1]
test = sys.argv[2:] == ["test"]
assert mode in ("advisory", "daily", "weekly", "monthly", "quarterly")
r = P("records")
lock = open(r / "lock", "a")
fcntl.flock(lock, fcntl.LOCK_EX)
now = dt.datetime.now(ZoneInfo("America/New_York"))
q = f"{now.year}.{(now.month - 1) // 3 + 1}"
slot = {
    "advisory": str(int(now.timestamp()) // 21600),
    "weekly": now.strftime("%G-W%V"),
    "daily": now.date().isoformat(),
    "monthly": now.strftime("%Y-%m"),
    "quarterly": q,
}[mode]
file = r / f"{mode}-{slot}.json"
if not test and (now.year < 2027 or file.exists()):
    sys.exit(0)


def run(*cmd):
    return sp.check_output(cmd, timeout=200, text=True, stderr=sp.PIPE)


def fetch(url, limit=140000000):
    return sp.check_output(
        [
            "curl",
            "-fsSL",
            "--proto",
            "=https",
            "--max-time",
            "300",
            "--compressed",
            "--max-filesize",
            str(limit),
            url,
        ],
        timeout=315,
    )


def save(p, data):
    t = p.with_suffix(".tmp")
    t.write_text(json.dumps(data, sort_keys=True, indent=1) + "\n")
    t.replace(p)


checks = {}
gaps = [
    "Installed endpoint update coverage is not established; Founder snapshot frozen."
]
j = dict(
    mode=mode,
    time=now.isoformat(),
    cycle=q,
    publish=False,
    gaps=gaps,
    checks=checks,
    status="Attention Required",
    test=test,
)
apt_pkg.init()
os.environ["APT_CONFIG"] = str(P("lab/apt/apt.conf").resolve())


def main():
    run("sha256sum", "-c", "baseline.sha256")
    checks["baseline"] = "hashes matched"
    import runpy
    engine = runpy.run_path('advisory.py')
    if mode == "daily":
        if not P("lab/apt/apt.conf").is_file():
            raise RuntimeError("isolated APT configuration required")
        run("/usr/bin/python3", "-I", "staging/stage.py", "refresh")
    if mode in ("daily", "advisory"):
        checks["staging"] = run("/usr/bin/python3", "-I", "staging/stage.py", "monitor")
    inv = {}
    binary = {}
    for a in apt_pkg.TagFile(open("backup/founder.status")):
        if a.get("Status") != "install ok installed":
            continue
        src = a.get("Source", a["Package"]).split()
        ver = src[1].strip("()") if len(src) > 1 else a["Version"]
        inv.setdefault(src[0], set()).add(ver)
        binary[a["Package"] + ":" + a["Architecture"]] = [a["Version"], src[0], ver]
    j["inventory"] = len(binary)
    save(r / "founder-inventory.json", binary)
    if mode == "advisory":
        kev = json.loads(
            fetch(
                "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
            )
        )
        ids = {v["cveID"] for v in kev["vulnerabilities"]}
        checks["kev_date"] = kev["dateReleased"]
        dsa = ET.fromstring(fetch("https://www.debian.org/security/dsa-long"))
        titles = [
            n.text
            for n in dsa.findall(".//{*}title")
            if n.text and n.text.startswith("DSA-")
        ]
        assert titles and ids
        checks["dsa_matches"] = [
            x for x in titles if len(x.split()) > 1 and x.split()[1] in inv
        ]
        db = json.loads(fetch("https://security-tracker.debian.org/tracker/data/json"))
        assert "linux" in db and "glibc" in db
        path = P('backup/images.json')
        images = json.loads(path.read_text()) if path.is_file() else {}
        report = engine['review'](images, db, ids)
        save(r / 'images-latest.json', report)
        checks['unknown_coverage'] = report['unknown']
        checks['urgent'] = {ed: [row for row in data['findings']
                                if row[5] or row[4] in ('critical', 'high')]
                            for ed, data in report['results'].items()}
        if report['unknown']:
            gaps.append('Unknown coverage: ' + ', '.join(report['unknown']))
            j['status'] = 'Unknown'
        if any(checks['urgent'].values()):
            j['status'] = 'Action Required'
        hits = []
        pending = []
        for src, versions in inv.items():
            for cve, d in db.get(src, {}).items():
                item = d["releases"].get("forky", {})
                fixed = item.get("fixed_version")
                status = item.get("status")
                for ver in versions:
                    if fixed == "0" or (
                        fixed and apt_pkg.version_compare(ver, fixed) >= 0
                    ):
                        continue
                    if status in ("open", "undetermined") or fixed or cve in ids:
                        row = [src, ver, cve, fixed, item.get("urgency"), cve in ids]
                        pending.append(row)
                        if cve in ids:
                            hits.append(row)
        checks.update(
            review=len(pending),
            kev_candidates=hits,
            unmapped=sorted(inv.keys() - db.keys()),
        )
        save(r / "review-latest.json", pending)
        gaps.append(
            "Version candidates only; review backports, historical scope, upstream and MI-specific dependencies. No automated closure."
        )
        if hits:
            j["status"] = "Action Required"
    if mode in ("daily", "weekly", "monthly"):
        for suite in ("forky-founder", "forky-tester"):
            prefix = "https://apt.mannindustries.org/dists/" + suite + "/"
            f = r / (suite + ".signed")
            f.write_bytes(fetch(prefix + "InRelease", 2000000))
            run("gpgv", "--keyring", str(P("lab/mi.gpg").resolve()), str(f))
            text = f.read_text()
            assert "\nCodename: " + suite + "\n" in text
            payload = fetch(prefix + "main/binary-amd64/Packages", 10000000)
            assert re.search(
                r"^ "
                + hashlib.sha256(payload).hexdigest()
                + r"\s+"
                + str(len(payload))
                + r" main/binary-amd64/Packages$",
                text,
                re.M,
            )
            state = engine['expiry'](text, now)
            checks[suite + '_expiry'] = state
            if state != 'current':
                gaps.append(suite + ' expiration: ' + state)
                j['status'] = 'Action Required'
            if state == 'expired':
                raise RuntimeError('expired repository')
            checks[suite] = payload.count(b"Package: ")
    if mode == "daily":
        run("apt-get", "update")
        checks["authenticated_refresh"] = True
        for ed in ("desktop", "server"):
            names = ["core", ed] + (["gnome"] if ed == "desktop" else [])
            log = run(
                "apt-get",
                "-s",
                "--no-remove",
                "--no-install-recommends",
                "install",
                *["./lab/debs/mi-linux-" + n + ".deb" for n in names],
            )
            (r / (ed + ".log")).write_text(log)
            assert "0 to remove" in log and "Inst mi-linux-" + ed + " " in log
            if ed == "server":
                assert not re.search(
                    "^Inst (gnome-shell|gdm3|cockpit|openssh-server|docker.io) ",
                    log,
                    re.M,
                )
            checks[ed] = len(re.findall("^Inst ", log, re.M))
            checks[ed + "_security_origin"] = [
                l.split()[1]
                for l in log.splitlines()
                if l.startswith("Inst ") and "stable-security" in l
            ]
        gaps.append(
            "No installed-target update/restart, end-of-support or unattended transaction evidence."
        )
    if mode in ("weekly", "monthly", "quarterly"):
        run("git", "-C", "backup/public.git", "fsck", "--full")
        run("/usr/bin/python3", "test.py")
        checks["rebuild"] = "metapackages matched"
        checks["prior_failures"] = sorted(f.name for f in r.glob("*.failed.json"))[-20:]
        checks["open_actions"] = sum(
            x.startswith("- [ ]") for x in P("ROADMAP.md").read_text().splitlines()
        )
        gaps.append(
            "Endpoint service, access, drift, firewall, firmware and kernel review requires test installations."
        )
    if mode == "monthly":
        with tempfile.TemporaryDirectory(dir="lab") as tmp:
            run(
                "git", "clone", "--quiet", "--no-checkout", "backup/history.bundle", tmp
            )
            run("git", "-C", tmp, "fsck", "--full")
            assert run("git", "-C", tmp, "rev-parse", "HEAD") == run(
                "git", "-C", "backup/public.git", "rev-parse", "main"
            )
            checks["restore"] = "clean Git clone verified"
        checks["key_expiry"] = (
            run("gpg", "--batch", "--show-keys", "--with-colons", "lab/mi.gpg")
            .splitlines()[0]
            .split(":")[6]
            or "none"
        )
        gaps.append(
            "Signing recovery, dependency lifecycle and encrypted off-host restoration pending."
        )
    if mode == "quarterly":
        checks["editions"] = ["Desktop", "Server"]
        checks["gates"] = P("RELEASE.md").read_text().splitlines()
        j["status"] = "Blocked"
        gaps.append("Planning only. No image, signature or promotion authority.")


try:
    main()
except Exception as error:
    j.update(status="Unknown", error=type(error).__name__)
    save(r / (file.stem + ".failed.json"), j)
    print("MI Linux", mode, "failed; review private report", file.stem, file=sys.stderr)
    sys.exit(1)
save(r / ("test-" + mode + ".json") if test else file, j)
print(json.dumps(j))
