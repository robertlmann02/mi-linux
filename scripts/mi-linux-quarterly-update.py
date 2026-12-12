#!/usr/bin/env python3
"""MI Linux quarterly delayed rolling-release automation helper.

This script is intentionally conservative. It computes the founder delayed
snapshot target plus the tester current target, checks the public update server,
verifies signed apt metadata, and writes an operator report. Publishing/rebuilding can be layered on top only when these gates
stay green.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import urllib.parse
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = REPO_ROOT / "out" / "quarterly-release"
APT_BASE = "https://apt.mannindustries.org"
KEY_FP = "0094056963428AE05D79A4DB027156E99ED09243"
SUITES = ["forky-founder", "forky-tester"]
DEBIAN_SNAPSHOT_BASE = "https://snapshot.debian.org/archive/debian"
DEBIAN_SECURITY_SNAPSHOT_BASE = "https://snapshot.debian.org/archive/debian-security"


def run(cmd: list[str], *, input_bytes: bytes | None = None, timeout: int = 120, env: dict | None = None) -> dict:
    p = subprocess.run(cmd, input=input_bytes, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout, env=env)
    return {"cmd": cmd, "returncode": p.returncode, "output": p.stdout.decode("utf-8", "replace")}


def fetch(url: str, timeout: int = 30) -> bytes:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or parsed.hostname not in ('apt.mannindustries.org', 'snapshot.debian.org') or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError('Only approved HTTPS metadata origins are permitted')
    req = urllib.request.Request(url, headers={"User-Agent": "mi-linux-quarterly-update/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        final = urllib.parse.urlsplit(r.geturl())
        if final.scheme != 'https' or final.hostname != parsed.hostname or final.port not in (None, 443):
            raise ValueError('Metadata redirect left the approved HTTPS origin')
        data = r.read(32 * 1024 * 1024 + 1)
        if len(data) > 32 * 1024 * 1024:
            raise ValueError("Repository metadata exceeds 32 MiB limit")
        return data


def subtract_months(day: dt.date, months: int) -> dt.date:
    month = day.month - months
    year = day.year
    while month <= 0:
        month += 12
        year -= 1
    # Release dates are the first of the month; keep day clamped for safety.
    last = [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return dt.date(year, month, min(day.day, last))


def quarter_name(day: dt.date) -> str:
    return f"{day.year}Q{((day.month - 1) // 3) + 1}"


def verify_index(release: bytes, payload: bytes, path: str) -> bool:
    """Bind downloaded index bytes to the authenticated Release SHA256 section."""
    section = False
    matches = []
    for line in release.decode('utf-8', 'strict').splitlines():
        if line == 'SHA256:':
            section = True
        elif line and not line[0].isspace():
            section = False
        elif section:
            fields = line.split()
            if len(fields) == 3 and fields[2] == path:
                matches.append(fields)
    return len(matches) == 1 and matches[0][0] == hashlib.sha256(payload).hexdigest() and matches[0][1] == str(len(payload))


def verify_archive_key(key: Path, home: Path) -> None:
    key_info = run(['gpg', '--batch', '--no-options', '--homedir', str(home), '--with-colons', '--show-keys', str(key)])
    primary_fingerprints = []
    primary = False
    for line in key_info['output'].splitlines():
        fields = line.split(':')
        if fields[0] == 'pub':
            primary = True
        elif fields[0] == 'sub':
            primary = False
        elif fields[0] == 'fpr' and primary:
            primary_fingerprints.append(fields[9])
            primary = False
    if key_info['returncode'] != 0 or primary_fingerprints != [KEY_FP]:
        raise ValueError('Downloaded archive key does not match pinned primary fingerprint')


def public_repo_checks() -> dict:
    result: dict[str, object] = {"base": APT_BASE, "suites": {}}
    key_gpg = fetch(f"{APT_BASE}/mi-linux-archive-keyring.gpg")
    key_asc = fetch(f"{APT_BASE}/mi-linux-archive-keyring.asc")
    result["key_gpg_bytes"] = len(key_gpg)
    result["key_asc_bytes"] = len(key_asc)
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        key = t / "key.gpg"
        key.write_bytes(key_gpg)
        verify_archive_key(key, t)
        for suite in SUITES:
            release = fetch(f"{APT_BASE}/dists/{suite}/Release")
            release_gpg = fetch(f"{APT_BASE}/dists/{suite}/Release.gpg")
            inrelease = fetch(f"{APT_BASE}/dists/{suite}/InRelease")
            packages_gz = fetch(f"{APT_BASE}/dists/{suite}/main/binary-amd64/Packages.gz")
            package_names = []
            (t / f"{suite}.Release").write_bytes(release)
            (t / f"{suite}.Release.gpg").write_bytes(release_gpg)
            sig = run(["gpgv", "--homedir", str(t), "--keyring", str(key), str(t / f"{suite}.Release.gpg"), str(t / f"{suite}.Release")])
            (t / f"{suite}.InRelease").write_bytes(inrelease)
            clear_sig = run(["gpgv", "--homedir", str(t), "--keyring", str(key), str(t / f"{suite}.InRelease")])
            index_ok = verify_index(release, packages_gz, 'main/binary-amd64/Packages.gz')
            if sig['returncode'] == 0 and index_ok:
                with gzip.GzipFile(fileobj=io.BytesIO(packages_gz)) as stream:
                    unpacked = stream.read(128 * 1024 * 1024 + 1)
                if len(unpacked) > 128 * 1024 * 1024:
                    raise ValueError('Decompressed package index exceeds 128 MiB limit')
                package_names = re.findall(r'^Package: (.+)$', unpacked.decode('utf-8', 'strict'), re.M)
            result["suites"][suite] = {
                "release_bytes": len(release),
                "inrelease_bytes": len(inrelease),
                "packages_gz_bytes": len(packages_gz),
                "package_count": len(package_names),
                "packages": package_names,
                "signature_ok": sig["returncode"] == 0 and clear_sig["returncode"] == 0 and index_ok,
                "index_hash_ok": index_ok,
                "inrelease_signature_ok": clear_sig["returncode"] == 0,
                "signature_output": sig["output"],
            }
    return result


def apt_client_check(founder_snapshot_date: dt.date | None = None, tester_snapshot_date: dt.date | None = None) -> dict:
    founder_stamp = (founder_snapshot_date or dt.date.today()).strftime("%Y%m%dT000000Z")
    tester_stamp = (tester_snapshot_date or dt.date.today()).strftime("%Y%m%dT000000Z")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        for rel in [
            "etc/apt/sources.list.d", "etc/apt/trusted.gpg.d", "etc/apt/keyrings", "etc/apt/preferences.d",
            "var/lib/apt/lists/partial", "var/cache/apt/archives/partial", "var/lib/dpkg", "etc/apt/apt.conf.d",
        ]:
            (root / rel).mkdir(parents=True, exist_ok=True)
        (root / "var/lib/dpkg/status").write_text("")
        (root / "etc/apt/apt.conf.d/99mi-linux-snapshot-policy").write_text("// Exceptions are source-scoped.\n")
        archive_key = root / "etc/apt/keyrings/mi-linux-archive-keyring.gpg"
        archive_key.write_bytes(fetch(f"{APT_BASE}/mi-linux-archive-keyring.gpg"))
        keyhome = root / "key-check"
        keyhome.mkdir(mode=0o700)
        verify_archive_key(archive_key, keyhome)
        debian_key = Path("/usr/share/keyrings/debian-archive-keyring.gpg")
        if debian_key.exists():
            (root / "etc/apt/keyrings/debian-archive-keyring.gpg").write_bytes(debian_key.read_bytes())
        (root / "etc/apt/sources.list.d/mi-linux.sources").write_text(
            "Types: deb\n"
            f"URIs: {APT_BASE}\n"
            "Suites: forky-founder\n"
            "Components: main\n"
            "Architectures: amd64\n"
            f"Signed-By: {root}/etc/apt/keyrings/mi-linux-archive-keyring.gpg\n"
        )
        (root / "etc/apt/sources.list.d/debian.sources").write_text(
            "Types: deb\n"
            f"URIs: {DEBIAN_SNAPSHOT_BASE}/{founder_stamp}/\n"
            "Suites: forky forky-updates\n"
            "Components: main contrib non-free non-free-firmware\n"
            "Architectures: amd64\n"
            "Check-Valid-Until: no\n"
            f"Signed-By: {root}/etc/apt/keyrings/debian-archive-keyring.gpg\n\n"
            "Types: deb\n"
            f"URIs: {DEBIAN_SECURITY_SNAPSHOT_BASE}/{founder_stamp}/\n"
            "Suites: forky-security\n"
            "Components: main contrib non-free non-free-firmware\n"
            "Architectures: amd64\n"
            "Check-Valid-Until: no\n"
            f"Signed-By: {root}/etc/apt/keyrings/debian-archive-keyring.gpg\n"
        )
        apt_config = root / "isolated-apt.conf"
        apt_config.write_text(
            f'Dir "{root}";\nDir::Etc::main "{root}/etc/apt/apt.conf";\n'
            f'Dir::Etc::parts "{root}/etc/apt/apt.conf.d";\n'
            'APT::Architecture "amd64";\n#clear APT::Architectures;\nAPT::Architectures { "amd64"; };\n'
        )
        apt_env = dict(os.environ, APT_CONFIG=str(apt_config))
        common = [
            "-o", f"Dir={root}",
            "-o", "Dir::Etc::sourcelist=sources.list",
            "-o", "Dir::Etc::sourceparts=sources.list.d",
            "-o", "Dir::Etc::trusted=trusted.gpg",
            "-o", "Dir::Etc::trustedparts=trusted.gpg.d",
            "-o", f"Dir::State::status={root}/var/lib/dpkg/status",
            "-o", "Apt::Architecture=amd64",
            "-o", "Debug::NoLocking=1",
            "-o", "APT::Update::Error-Mode=any",
            "-o", "Acquire::Retries=0",
            "-o", "Acquire::http::Timeout=30",
            "-o", "Acquire::https::Timeout=30",
        ]
        update = run(["apt-get", *common, "update"], timeout=240, env=apt_env)
        policy = run(["apt-cache", *common, "policy", "bash", "mi-linux-branding", "mi-linux-default-settings"], timeout=120, env=apt_env)
        list_names = []
        if (root / "var/lib/apt/lists").exists():
            list_names = sorted(p.name for p in (root / "var/lib/apt/lists").iterdir() if p.is_file())
        expected = [
            f"snapshot.debian.org_archive_debian_{founder_stamp}_dists_forky_InRelease",
            f"snapshot.debian.org_archive_debian_{founder_stamp}_dists_forky-updates_InRelease",
            f"snapshot.debian.org_archive_debian-security_{founder_stamp}_dists_forky-security_InRelease",
            "apt.mannindustries.org_dists_forky-founder_InRelease",
        ]
        raw_current_seen = any("deb.debian.org" in n or "security.debian.org" in n for n in list_names)
        expected_seen = all(any(n.startswith(e) or n == e for n in list_names) for e in expected)
        return {
            "update_ok": update["returncode"] == 0,
            "uses_expected_founder_snapshot": expected_seen,
            "raw_current_debian_seen": raw_current_seen,
            "founder_snapshot_stamp": founder_stamp,
            "tester_snapshot_stamp": tester_stamp,
            "apt_list_files_sample": list_names[:40],
            "update_output": update["output"],
            "policy_output": policy["output"],
        }


def kernel_policy_check() -> dict:
    # We can check the running/build host config when available. The actual quarterly
    # release gate should run this on the candidate build image/kernel before promotion.
    uname = run(["uname", "-r"])
    kernel = uname["output"].strip()
    cfg_paths = [Path(f"/boot/config-{kernel}"), Path("/proc/config.gz")]
    cfg_text = ""
    source = "unavailable"
    if cfg_paths[0].exists():
        cfg_text = cfg_paths[0].read_text(errors="replace")
        source = str(cfg_paths[0])
    elif cfg_paths[1].exists():
        cfg_text = gzip.decompress(cfg_paths[1].read_bytes()).decode("utf-8", "replace")
        source = str(cfg_paths[1])
    binder = "CONFIG_ANDROID_BINDER_IPC=y" in cfg_text or "CONFIG_ANDROID_BINDER_IPC=m" in cfg_text
    binderfs = "CONFIG_ANDROID_BINDERFS=y" in cfg_text or "CONFIG_ANDROID_BINDERFS=m" in cfg_text
    secureboot_tools = shutil.which("mokutil") is not None or Path("/sys/firmware/efi").exists()
    return {
        "running_kernel": kernel,
        "config_source": source,
        "binder_ipc_config_present": binder,
        "binderfs_config_present": binderfs,
        "secure_boot_probe_available": secureboot_tools,
        "policy": "select newest stable kernel that passes binder/binderfs and Secure Boot gates on the release candidate image",
    }


def write_report(release_date: dt.date, mode: str) -> tuple[Path, dict]:
    reviewed = run([sys.executable, str(REPO_ROOT / "scripts/build-inputs.py"), "release-date"])
    if reviewed["returncode"] != 0 or reviewed["output"].strip() != release_date.isoformat():
        raise ValueError("Release date/input policy mismatch; update and review the source recipe first")
    founder_snapshot_date = subtract_months(release_date, 6)
    tester_snapshot_date = release_date
    out = OUT_ROOT / release_date.isoformat()
    out.mkdir(parents=True, exist_ok=True)
    checks = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "mode": mode,
        "release_date": release_date.isoformat(),
        "quarter": quarter_name(release_date),
        "founder_snapshot_date": founder_snapshot_date.isoformat(),
        "tester_snapshot_date": tester_snapshot_date.isoformat(),
        "snapshot_policy": "forky-founder feature inputs are release date minus six months; forky-tester is current release date",
        "gate_scope": "Repository authentication and APT source selection only; not image, installer, security-service or release acceptance",
        "expedited_security_channel_implemented": False,
        "apt_repository": public_repo_checks(),
        "apt_client": apt_client_check(founder_snapshot_date, tester_snapshot_date),
        "kernel_policy": kernel_policy_check(),
    }
    checks["gates_green"] = bool(
        all(s["signature_ok"] for s in checks["apt_repository"]["suites"].values())
        and checks["apt_client"]["update_ok"]
        and checks["apt_client"].get("uses_expected_founder_snapshot")
        and not checks["apt_client"].get("raw_current_debian_seen")
    )
    report = out / "quarterly-update-report.json"
    report.write_text(json.dumps(checks, indent=2, sort_keys=True))
    md = out / "quarterly-update-report.md"
    pkgs = checks["apt_repository"]["suites"]["forky-founder"]["packages"]
    md.write_text(
        f"# MI Linux quarterly update report: {release_date.isoformat()}\n\n"
        f"- Quarter: {checks['quarter']}\n"
        f"- Founder delayed Debian snapshot target: {founder_snapshot_date.isoformat()}\n"
        f"- Tester current Debian/Forky target: {tester_snapshot_date.isoformat()}\n"
        f"- Default suite: forky-founder\n"
        f"- Tester suite: forky-tester\n"
        f"- Apt client update gate: {'PASS' if checks['apt_client']['update_ok'] else 'FAIL'}\n"
        f"- Founder Debian snapshot gate: {'PASS' if checks['apt_client'].get('uses_expected_founder_snapshot') and not checks['apt_client'].get('raw_current_debian_seen') else 'FAIL'}\n"
        f"- Repository signature gates: {'PASS' if all(s['signature_ok'] for s in checks['apt_repository']['suites'].values()) else 'FAIL'}\n"
        f"- Overall gates: {'PASS' if checks['gates_green'] else 'FAIL'}\n\n"
        "## Current published packages\n\n"
        + "\n".join(f"- `{p}`" for p in pkgs)
        + "\n\n## Kernel policy\n\n"
        f"Running/build host kernel observed: `{checks['kernel_policy']['running_kernel']}`.\n\n"
        "Quarterly promotion must use the newest stable kernel candidate that passes binder/binderfs and Secure Boot gates on the release candidate image.\n"
    )
    return report, checks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release-date", help="Quarterly release date, YYYY-MM-DD. Defaults to current quarter start.")
    ap.add_argument("--mode", default="prepare", choices=["prepare", "verify-only"])
    args = ap.parse_args()
    today = dt.date.today()
    release_date = dt.date.fromisoformat(args.release_date) if args.release_date else dt.date(today.year, ((today.month - 1) // 3) * 3 + 1, 1)
    if (args.release_date and args.release_date != release_date.isoformat()) or release_date > today or release_date.day != 1 or release_date.month not in (1, 4, 7, 10):
        ap.error('Release date must be a canonical current/past quarter start (YYYY-MM-DD)')
    report, checks = write_report(release_date, args.mode)
    print(report)
    print("gates_green=", checks["gates_green"])
    return 0 if checks["gates_green"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
