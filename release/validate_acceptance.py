#!/usr/bin/env python3
"""Check hash-bound release evidence; never build, install, sign or publish.

This validates an operator's evidence manifest, not the truth of a test report.
It does not execute the acceptance checks or authorize release promotion.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

MAX_MANIFEST_BYTES = 2 * 1024 * 1024
MAX_CHECKS = 128
MAX_EVIDENCE_BYTES = 64 * 1024 * 1024
MAX_TOTAL_EVIDENCE_BYTES = 512 * 1024 * 1024
MAX_EVIDENCE_PER_CHECK = 16
HASH = re.compile(r"[0-9a-f]{64}\Z")
IDENTIFIER = re.compile(r"[a-z][a-z0-9_-]{0,79}\Z")
LIVE_GATES = (
    "iso_build", "iso_checksum", "release_signature", "live_boot",
    "security_configuration", "privacy_audit", "licensing_sources",
    "public_instructions",
)
INSTALL_GATES = LIVE_GATES + (
    "uefi_boot", "installation", "installed_boot", "login",
    "desktop_interaction", "logout_relogin", "reboot_shutdown",
    "package_updates", "core_applications",
)
BUILD_INPUTS = (
    "package_manifest", "custom_package_manifest", "configuration_manifest",
    "environment_manifest",
)


class EvidenceError(ValueError):
    """Invalid or inconsistent evidence, with no raw payload in diagnostics."""


def require(condition, message):
    if not condition:
        raise EvidenceError(message)


def digest_file(path, expected_size):
    """Hash one regular file without following its final symlink."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | os.O_NONBLOCK
    descriptor = os.open(path, flags)
    try:
        before = os.fstat(descriptor)
        require(stat.S_ISREG(before.st_mode), "Evidence must be a regular file")
        require(before.st_size == expected_size, "ISO size does not match manifest")
        digest = hashlib.sha256()
        total = 0
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                total += len(chunk)
                require(total <= expected_size, "ISO changed while hashing")
                digest.update(chunk)
        after = os.fstat(descriptor)
        require(
            (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
            == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
            "File changed while hashing",
        )
        return digest.hexdigest(), after.st_size
    finally:
        os.close(descriptor)


def digest_evidence(root, relative, budget):
    """Walk beneath a trusted evidence root using no-follow directory handles."""
    require(isinstance(relative, str) and 0 < len(relative) <= 1024,
            "Invalid evidence path")
    require(not any(ord(char) < 32 or ord(char) == 127
                    or 0xD800 <= ord(char) <= 0xDFFF for char in relative),
            "Invalid evidence path characters")
    parts = PurePosixPath(relative).parts
    require(parts and not relative.startswith("/") and "\\" not in relative
            and all(part not in (".", "..") for part in relative.split("/"))
            and all(part for part in relative.split("/")), "Unsafe evidence path")
    require(hasattr(os, "O_NOFOLLOW"), "No-follow evidence reads require POSIX support")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(root, directory_flags)
    try:
        for part in parts[:-1]:
            child = os.open(part, directory_flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        leaf = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=descriptor)
        try:
            before = os.fstat(leaf)
            require(stat.S_ISREG(before.st_mode), "Evidence must be a regular file")
            require(before.st_size <= MAX_EVIDENCE_BYTES, "Evidence exceeds per-file size limit")
            budget[0] -= before.st_size
            require(budget[0] >= 0, "Evidence exceeds aggregate size limit")
            digest = hashlib.sha256()
            total = 0
            with os.fdopen(leaf, "rb", closefd=False) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    total += len(chunk)
                    require(total <= before.st_size, "Evidence changed while hashing")
                    digest.update(chunk)
            after = os.fstat(leaf)
            require((before.st_size, before.st_mtime_ns, before.st_ctime_ns)
                    == (after.st_size, after.st_mtime_ns, after.st_ctime_ns),
                    "Evidence changed while hashing")
            return digest.hexdigest()
        finally:
            os.close(leaf)
    finally:
        os.close(descriptor)


def check_reference(reference, root, budget):
    require(isinstance(reference, dict), "Evidence reference must be an object")
    expected = reference.get("sha256")
    require(isinstance(expected, str) and HASH.fullmatch(expected), "Invalid evidence SHA256")
    try:
        actual = digest_evidence(root, reference.get("path"), budget)
    except OSError as error:
        raise EvidenceError("Evidence file is missing, inaccessible or unsafe") from error
    require(actual == expected, "Evidence SHA256 does not match")


def validate(document, *, evidence_root, iso_path, scope="installation"):
    require(scope in ("installation", "live-evaluation"), "Unknown acceptance scope")
    require(isinstance(document, dict), "Acceptance manifest must be an object")
    require(type(document.get("schema_version")) is int and document["schema_version"] == 1,
            "Unsupported manifest schema")
    require(document.get("product") == "MI Linux", "Unexpected product")
    artifact = document.get("artifact")
    require(isinstance(artifact, dict), "Missing artifact identity")
    name = artifact.get("filename")
    require(isinstance(name, str) and name.endswith(".iso") and name == Path(name).name
            and "/" not in name and "\\" not in name and name not in (".iso", "..iso"),
            "Invalid ISO filename")
    expected = artifact.get("sha256")
    require(isinstance(expected, str) and HASH.fullmatch(expected), "Invalid ISO SHA256")
    require(type(artifact.get("size_bytes")) is int and artifact["size_bytes"] > 0,
            "Invalid ISO size")
    iso = Path(iso_path)
    require(iso.name == name and not iso.is_symlink(), "ISO filename or file type mismatch")
    try:
        actual, size = digest_file(iso, artifact["size_bytes"])
    except OSError as error:
        raise EvidenceError("ISO is missing, inaccessible or unsafe") from error
    require(actual == expected and size == artifact["size_bytes"], "ISO bytes do not match manifest")

    build = document.get("build")
    require(isinstance(build, dict), "Missing build provenance")
    commit = build.get("source_commit")
    require(isinstance(commit, str) and re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", commit),
            "Invalid source commit")
    require(isinstance(build.get("profile"), str) and IDENTIFIER.fullmatch(build["profile"]),
            "Invalid build profile")
    try:
        built_at = build["built_at"]
        require(isinstance(built_at, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", built_at),
                "Invalid build date")
        datetime.date.fromisoformat(built_at)
    except (KeyError, TypeError, ValueError) as error:
        raise EvidenceError("Invalid build date") from error
    budget = [MAX_TOTAL_EVIDENCE_BYTES]
    for field in BUILD_INPUTS:
        check_reference(build.get(field), evidence_root, budget)

    checks = document.get("checks")
    require(isinstance(checks, dict) and len(checks) <= MAX_CHECKS, "Invalid acceptance checks")
    for name, check in checks.items():
        require(isinstance(name, str) and IDENTIFIER.fullmatch(name), "Invalid check identifier")
        require(isinstance(check, dict) and check.get("status") in ("pass", "fail", "unverified"),
                "Invalid acceptance status")
        require(check.get("artifact_sha256") == expected, "Check refers to another ISO")
        references = check.get("evidence", [])
        require(isinstance(references, list) and len(references) <= MAX_EVIDENCE_PER_CHECK,
                "Invalid evidence list")
        require(check["status"] != "pass" or references, "Passing checks require evidence")
        for reference in references:
            check_reference(reference, evidence_root, budget)

    gates: list[str] = list(INSTALL_GATES if scope == "installation" else LIVE_GATES)
    firmware = build.get("supported_firmware", ["uefi"])
    require(isinstance(firmware, list) and firmware
            and all(isinstance(item, str) and item in ("bios", "uefi") for item in firmware)
            and len(firmware) == len(set(firmware)), "Invalid firmware scope")
    if "bios" in firmware:
        gates.append("bios_boot")
    blocked = [gate for gate in gates if checks.get(gate, {}).get("status") != "pass"]
    return {
        "schema_version": 1,
        "product": "MI Linux",
        "artifact_sha256": expected,
        "source_commit": commit,
        "scope": scope,
        "scope_requirements_met": not blocked,
        "blocked_checks": blocked,
        "checked_evidence_references": sum(len(c.get("evidence", [])) for c in checks.values())
        + len(BUILD_INPUTS),
        "independently_executed_acceptance_checks": False,
        "release_promotion_authorized": False,
    }


def load_manifest(path):
    require(hasattr(os, "O_NOFOLLOW"), "No-follow manifest reads require POSIX support")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "Manifest must be a regular file")
        raw = stream.read(MAX_MANIFEST_BYTES + 1)
    require(len(raw) <= MAX_MANIFEST_BYTES, "Manifest exceeds size limit")
    try:
        # Duplicate object keys otherwise allow a later status to conceal a failure.
        def pairs(items):
            result = {}
            for key, value in items:
                require(key not in result, "Duplicate JSON object key")
                result[key] = value
            return result
        return json.loads(raw, object_pairs_hook=pairs)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise EvidenceError("Invalid JSON manifest") from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--iso", type=Path, required=True, help="Exact immutable image being assessed")
    parser.add_argument("--evidence-root", type=Path, help="Private evidence directory; defaults to report parent")
    parser.add_argument("--scope", choices=("installation", "live-evaluation"), default="installation")
    args = parser.parse_args(argv)
    try:
        result = validate(load_manifest(args.report), evidence_root=args.evidence_root or args.report.parent,
                          iso_path=args.iso, scope=args.scope)
    except (EvidenceError, OSError, RecursionError) as error:
        message = str(error) if isinstance(error, EvidenceError) else "Evidence could not be read"
        print(json.dumps({"valid_manifest": False, "error": message}), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["scope_requirements_met"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
