import fcntl
import hashlib
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from email.utils import formatdate, parsedate_to_datetime

ROOT = Path(__file__).resolve().parent
INPUT = ROOT.parent / "lab/debs"
SUITES = {
    "mi-desktop-staging": ["core", "desktop", "gnome"],
    "mi-server-staging": ["core", "server"],
}
TTL = 72 * 3600
INDEX = "main/binary-amd64/Packages"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def call(*cmd, cwd=None, data=None, reject=None):
    p = subprocess.run(
        cmd,
        cwd=cwd or work,
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=90,
        env=env,
    )
    msg = (p.stdout + p.stderr).decode(errors="replace")
    if reject:
        require(p.returncode == 100 and reject in msg, f"unexpected rejection: {msg}")
        return msg
    require(p.returncode == 0, f"{cmd}: {msg}")
    return p.stdout


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    files = sorted(INPUT.glob("*.deb"))
    require(
        {p.name for p in files}
        == {f"mi-linux-{n}.deb" for roles in SUITES.values() for n in roles},
        "unexpected input set",
    )
    require(all(p.is_file() and not p.is_symlink() for p in files), "unsafe input")
    return "".join(f"{digest(p)}  {p.name}\n" for p in files)


def metadata(dist, issued):
    date = lambda n: formatdate(n, usegmt=True)
    index = dist / INDEX
    return (
        f"Origin: MI Linux Dev\nLabel: MI Linux Staging\nSuite: {dist.name}\nCodename: {dist.name}\n"
        f"Date: {date(issued)}\nValid-Until: {date(issued + TTL)}\nArchitectures: amd64\nComponents: main\n"
        f"SHA256:\n {digest(index)} {index.stat().st_size} {INDEX}\n"
    ).encode()


def apt(gen, suite, roles, reject=None):
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        d = Path(tmp)
        for path in [
            "etc/apt.conf.d",
            "etc/sources.list.d",
            "etc/preferences.d",
            "etc/trusted.gpg.d",
            "state/lists/partial",
            "cache/archives/partial",
            "log",
        ]:
            (d / path).mkdir(parents=True)
        (d / "state/status").touch()
        (d / "etc/sources.list").write_text(
            f"deb [arch=amd64 signed-by={gen}/dev.gpg check-valid-until=yes] file:{gen}/repo {suite} main\n"
        )
        cfg = d / "config"
        cfg.write_text(f'''Dir::Etc "{d}/etc";
Dir::State "{d}/state";
Dir::State::status "{d}/state/status";
Dir::Cache "{d}/cache";
Dir::Log "{d}/log";
APT::Architecture "amd64";
APT::Architectures {{ "amd64"; }};
APT::Update::Error-Mode "any";
Acquire::Languages "none";
Acquire::Check-Date "true";
Acquire::Check-Valid-Until "true";
Acquire::AllowInsecureRepositories "false";
''')
        env["APT_CONFIG"] = str(cfg)
        log = call("apt-get", "update", cwd=d, reject=reject)
        if reject:
            return log
        visible = call("apt-cache", "pkgnames", cwd=d).decode().splitlines()
        names = ["mi-linux-" + n for n in roles]
        require(sorted(visible) == sorted(names), f"wrong suite contents: {visible}")
        download = call("apt-get", "download", *names, cwd=d)
        require(
            sorted(map(digest, d.glob("*.deb")))
            == sorted(digest(INPUT / (n + ".deb")) for n in names),
            "download mismatch",
        )
        return (
            (log + download).decode()
            + "APT authenticated "
            + suite
            + ": "
            + ", ".join(visible)
            + "\n"
        )


def verify(gen, suite, roles):
    dist = gen / "repo/dists" / suite
    release = (dist / "Release").read_bytes()
    fp = (gen / "fingerprint").read_text().strip()
    for args in [("Release.gpg", "Release"), ("--output", "-", "InRelease")]:
        result = call(
            "gpgv", "--keyring", gen / "dev.gpg", "--status-fd", "1", *args, cwd=dist
        )
        require(f"[GNUPG:] VALIDSIG {fp} ".encode() in result, "unexpected signer")
        if args[-1] == "InRelease":
            require(release in result, "signed content mismatch")
    issued = parsedate_to_datetime(
        release.decode().split("Date: ")[1].splitlines()[0]
    ).timestamp()
    require(metadata(dist, issued) == release, "release/index mismatch")
    left = issued + TTL - time.time()
    require(0 < left <= TTL, "expired or future release")
    log = apt(gen, suite, roles)
    print(f"{suite}: authenticated, {left / 3600:.2f} hours left")
    return log, left


def refresh(gen):
    manifest = inputs()
    (gen / "SHA256SUMS").write_text(manifest)
    password = (secrets.token_hex(32) + "\n").encode()
    gpg = [
        "gpg",
        "--no-options",
        "--batch",
        "--yes",
        "--pinentry-mode",
        "loopback",
        "--passphrase-fd",
        "0",
    ]
    call(
        *gpg,
        "--quick-generate-key",
        "MI Staging DEV ONLY <dev@invalid.example>",
        "ed25519",
        "sign",
        "7d",
        data=password,
    )
    fp = (
        call("gpg", "--batch", "--with-colons", "--list-keys")
        .decode()
        .split("fpr:::::::::")[1]
        .split(":")[0]
    )
    (gen / "fingerprint").write_text(fp + "\n")
    (gen / "dev.gpg").write_bytes(call("gpg", "--export", fp))
    for suite, roles in SUITES.items():
        repo = gen / "repo"
        pool = repo / "pool" / suite
        pool.mkdir(parents=True)
        for role in roles:
            p = INPUT / f"mi-linux-{role}.deb"
            shutil.copyfile(p, pool / p.name)
            require(
                call("dpkg-deb", "-f", pool / p.name, "Package", "Architecture")
                .decode()
                .splitlines()
                == [f"Package: mi-linux-{role}", "Architecture: amd64"],
                "package identity mismatch",
            )
        dist = repo / "dists" / suite
        (dist / INDEX).parent.mkdir(parents=True)
        (dist / INDEX).write_bytes(
            call("dpkg-scanpackages", "--hash", "sha256", "pool/" + suite, cwd=repo)
        )

        def sign(when):
            (dist / "Release").write_bytes(metadata(dist, when))
            for mode, dest in [
                ("--clearsign", "InRelease"),
                ("--detach-sign", "Release.gpg"),
            ]:
                call(
                    *gpg,
                    "--local-user",
                    fp,
                    "--armor",
                    "--output",
                    dest,
                    mode,
                    "Release",
                    cwd=dist,
                    data=password,
                )

        sign(int(time.time()) - TTL - 3600)
        call("gpgv", "--keyring", gen / "dev.gpg", dist / "InRelease")
        log = apt(gen, suite, roles, "is expired")
        sign(int(time.time()))
        signed = (dist / "InRelease").read_bytes()
        (dist / "InRelease").write_bytes(
            signed.replace(b"MI Linux Dev", b"MI Linux Bad")
        )
        log += apt(gen, suite, roles, "BADSIG") + "tamper rejected\n"
        (dist / "InRelease").write_bytes(signed)
        log += verify(gen, suite, roles)[0]
        (gen / (suite + ".log")).write_text(log)
    require(inputs() == manifest, "inputs changed during refresh")


def main():
    global work, env
    os.umask(0o077)
    require(
        os.getuid() != 0 and ROOT.stat().st_mode & 0o077 == 0,
        "run unprivileged in private directory",
    )
    with (
        (ROOT / ".lock").open("a") as lock,
        tempfile.TemporaryDirectory(dir=ROOT, prefix=".run-") as tmp,
    ):
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            sys.exit("staging busy: lock held")
        work = Path(tmp)
        env = dict(
            PATH="/usr/bin:/bin", LC_ALL="C", HOME=tmp, TMPDIR=tmp, GNUPGHOME=tmp
        )
        current = ROOT / "current"
        if sys.argv[1:] == ["monitor"]:
            gen = current.resolve(strict=True)
            require(
                gen.parent == ROOT and gen.name.startswith("gen-"), "invalid generation"
            )
            require(inputs() == (gen / "SHA256SUMS").read_text(), "lab input drift")
            remaining = min(verify(gen, s, r)[1] for s, r in SUITES.items())
            if remaining <= 86400:
                sys.exit("WARNING: refresh required within 24h")
        elif sys.argv[1:] == ["refresh"]:
            gen = work / "candidate"
            gen.mkdir()
            try:
                refresh(gen)
            finally:
                call("gpgconf", "--kill", "gpg-agent")
            dest = ROOT / ("gen-" + secrets.token_hex(6))
            gen.rename(dest)
            (work / "next").symlink_to(dest.name)
            (work / "next").replace(current)
            print("activated", dest.name)
        else:
            sys.exit("use refresh or monitor")


if __name__ == "__main__":
    main()
