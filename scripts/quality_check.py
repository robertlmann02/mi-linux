#!/usr/bin/env python3
"""Read-only public-source quality gates; never builds images or publishes.

Historical source snapshots are syntax-inspected and reported, not silently fixed
or used as current first-party lint gates. Optional external tools are mandatory
with --lint. Findings contain locations/rule IDs, never matching secret values.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = "source-snapshots/"
SECRET_PATTERNS = (
    re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(rb"github_pat_[A-Za-z0-9_]{30,}"),
    re.compile(rb"AKIA[A-Z0-9]{16}"),
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(rb"-----BEGIN PGP " rb"PRIVATE KEY BLOCK-----"),
)


def public_files(root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=root, check=True, capture_output=True,
    )
    return sorted({root / p.decode() for p in result.stdout.split(b"\0") if p})


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.targets: list[str] = []
        self.ids: set[str] = set()
        self.canonicals: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        for key in ("href", "src"):
            if values.get(key):
                self.targets.append(values[key])
        if tag == "link" and values.get("rel") == "canonical":
            self.canonicals.append(values.get("href", ""))


def local_target(root: Path, source: Path, target: str) -> Path | None:
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    # Root-relative website links belong to the website, not the repository root.
    base = root / "website" if source.is_relative_to(root / "website") else root
    return ((base / parsed.path.lstrip("/")) if parsed.path.startswith("/")
            else source.parent / unquote(parsed.path)).resolve()


def inspect_tree(root: Path, files: list[Path]) -> list[dict]:
    findings: list[dict] = []

    def add(path: Path, rule: str, severity: str = "error", **extra: object) -> None:
        findings.append({"path": str(path.relative_to(root)), "rule": rule,
                         "severity": severity, **extra})

    for path in files:
        if path.is_symlink():
            if not path.resolve().is_relative_to(root):
                add(path, "source-symlink-escapes-root")
            continue
        if not path.is_file():
            continue
        rel = str(path.relative_to(root))
        historical = rel.startswith(HISTORICAL)
        severity = "warning" if historical else "error"
        data = path.read_bytes()
        if any(pattern.search(data) for pattern in SECRET_PATTERNS):
            add(path, "credential-pattern")
        if rel == "scripts/publish-mi-linux-r2.sh" and re.search(rb"(?m)^\s*eval\s", data):
            add(path, "publisher-command-string-eval", original_severity="HIGH", release_blocker=True)
        first = data.split(b"\n", 1)[0]
        python = path.suffix == ".py" or (first.startswith(b"#!") and b"python" in first)
        if python:
            try:
                compile(data, rel, "exec")
            except (SyntaxError, ValueError) as exc:
                add(path, "python-syntax", severity, line=getattr(exc, "lineno", 0))
        shell = first.startswith((b"#!/bin/sh", b"#!/bin/bash", b"#!/usr/bin/env bash", b"#!/usr/bin/env sh"))
        if shell:
            interpreter = "bash" if b"bash" in first else "sh"
            result = subprocess.run([interpreter, "-n", str(path)], capture_output=True)
            if result.returncode:
                add(path, "shell-syntax", severity)
        if historical:
            continue
        targets: list[str] = []
        if path.suffix == ".md":
            # Ignore code blocks; sample links are not rendered navigation.
            text = re.sub(r"```.*?```", "", data.decode(errors="replace"), flags=re.S)
            targets.extend(re.findall(r"!?\[[^\]]*\]\(<?([^\s)>]+)>?(?:\s+[^)]*)?\)", text))
            targets.extend(re.findall(r"(?m)^\[[^\]]+\]:\s*<?([^\s>]+)", text))
            parser = Links()
            parser.feed(text)
            targets.extend(parser.targets)
        elif path.suffix == ".html":
            parser = Links()
            parser.feed(data.decode(errors="replace"))
            targets = parser.targets
            if path.parent == root / "website":
                expected = "https://mi-linux.mannindustries.org/" + ("" if path.name == "index.html" else path.name)
                if parser.canonicals != [expected]:
                    add(path, "website-canonical")
                if "MI Linux" not in data.decode(errors="replace"):
                    add(path, "website-product-identity")
        for target in targets:
            dest = local_target(root, path, target)
            if dest is not None and (not dest.is_relative_to(root) or not dest.exists()):
                generated_apt = rel == "apt-repo/index.html" and target in {
                    "/mi-linux-archive-keyring.asc", "/mi-linux-archive-keyring.gpg",
                    "/dists/forky-founder/InRelease", "/dists/forky-tester/InRelease",
                    "/dists/forky-founder/main/binary-amd64/Packages.gz",
                    "/dists/forky-tester/main/binary-amd64/Packages.gz",
                }
                add(path, "deployment-only-link" if generated_apt else "broken-local-link",
                    "warning" if generated_apt else "error", target=target)
            elif path.suffix == ".html" and urlsplit(target).fragment and not urlsplit(target).scheme:
                fragment = unquote(urlsplit(target).fragment)
                anchor_file = dest if dest is not None else path
                if anchor_file.is_file() and anchor_file.suffix == ".html":
                    anchors = Links()
                    anchors.feed(anchor_file.read_text())
                    if fragment not in anchors.ids:
                        add(path, "broken-local-anchor", target=target)
    for package in sorted((root / "packages").glob("*/debian")):
        for name in ("control", "changelog", "rules"):
            if not (package / name).is_file():
                add(package / name, "missing-package-metadata")
        control = package / "control"
        if control.exists():
            text = control.read_text()
            for field in ("Source:", "Maintainer:", "Build-Depends:", "Package:", "Architecture:", "Description:"):
                if not re.search(r"^" + re.escape(field), text, re.M):
                    add(control, "missing-control-field", field=field)
        copyright_file = package / "copyright"
        if not copyright_file.is_file():
            add(package, "missing-package-copyright", "warning", release_blocker=True)
        elif "License: LicenseRef-PermissionNotSpecified" in copyright_file.read_text():
            add(copyright_file, "unresolved-package-permission", "warning", release_blocker=True)
    return findings


def lint(root: Path, files: list[Path]) -> list[dict]:
    findings: list[dict] = []
    primary = [p for p in files if p.is_file() and not p.is_symlink()
               and not str(p.relative_to(root)).startswith(HISTORICAL)]
    python = [str(p) for p in primary if p.suffix == ".py" or
              (p.read_bytes().split(b"\n", 1)[0].startswith(b"#!") and b"python" in p.read_bytes().split(b"\n", 1)[0])]
    shell = [str(p) for p in primary if p.read_bytes().startswith(
        (b"#!/bin/sh", b"#!/bin/bash", b"#!/usr/bin/env bash", b"#!/usr/bin/env sh"))]
    commands = [
        ("ruff", ["check", "--no-cache", "--isolated", "--select", "E9,F63,F7,F82", "--output-format=json", *python]),
        ("bandit", ["--format", "json", *python]),
        ("shellcheck", ["--format=json", *shell]),
        ("detect-secrets", ["scan", "--all-files", "--no-verify", *[str(p) for p in files if p.is_file() and not p.is_symlink()]]),
    ]
    for tool, arguments in commands:
        executable = shutil.which(tool)
        if executable is None:
            findings.append({"rule": "missing-tool", "tool": tool, "severity": "error"})
            continue
        result = subprocess.run([executable, *arguments], cwd=root, capture_output=True, text=True)
        try:
            output = json.loads(result.stdout)
        except json.JSONDecodeError:
            findings.append({"rule": "tool-output-error", "tool": tool, "severity": "error"})
            continue
        if result.returncode not in (0, 1):
            findings.append({"rule": "tool-execution-error", "tool": tool, "severity": "error"})
        if tool == "detect-secrets":
            for path, secrets in output["results"].items():
                for secret in secrets:
                    heuristic = secret["type"] in {
                        "Hex High Entropy String", "Base64 High Entropy String", "Secret Keyword",
                    }
                    findings.append({"tool": tool, "rule": secret["type"],
                                     "path": str((root / path).relative_to(root)),
                                     "line": secret["line_number"],
                                     "severity": "warning" if heuristic else "error"})
            continue
        entries = output["results"] if tool == "bandit" else output
        if tool == "bandit" and output.get("errors"):
            findings.append({"rule": "bandit-parse-errors", "severity": "error"})
        for entry in entries:
            if tool == "bandit":
                severity = "error" if entry["issue_severity"] == "HIGH" else "warning"
                rule, path, line = entry["test_id"], entry["filename"], entry["line_number"]
            elif tool == "shellcheck":
                severity = "error" if entry["level"] == "error" else "warning"
                rule, path, line = f"SC{entry['code']}", entry["file"], entry["line"]
            else:
                severity = "error"
                rule, path, line = entry["code"], entry["filename"], entry["location"]["row"]
            findings.append({"tool": tool, "rule": rule, "path": str((root / path).relative_to(root)),
                             "line": line, "severity": severity,
                             "original_severity": entry.get("issue_severity", entry.get("level", severity))})
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lint", action="store_true", help="require Ruff, Bandit, ShellCheck and detect-secrets")
    parser.add_argument("--json", type=Path, help="write redacted location/rule report")
    args = parser.parse_args(argv)
    files = public_files(ROOT)
    findings = inspect_tree(ROOT, files)
    if args.lint:
        findings.extend(lint(ROOT, files))
    errors = sum(x["severity"] == "error" for x in findings)
    release_blockers = sum(bool(x.get("release_blocker")) for x in findings)
    report = {"files": len(files), "errors": errors, "release_blockers": release_blockers,
              "findings": findings}
    if args.json:
        args.json.write_text(json.dumps(report, indent=2) + "\n")
    for item in findings:
        if item["severity"] == "error":
            print(f"error: {item.get('path', item.get('tool', 'tree'))}: {item['rule']}")
    reviews: dict[str, int] = {}
    for item in findings:
        if item["severity"] != "error":
            key = f"{item.get('tool', 'tree')}:{item['rule']}"
            reviews[key] = reviews.get(key, 0) + 1
    for rule, count in sorted(reviews.items()):
        print(f"review: {rule}: {count}")
    print(f"Checked {len(files)} public files; {errors} source errors; "
          f"{len(findings) - errors} review findings; {release_blockers} release blockers")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
