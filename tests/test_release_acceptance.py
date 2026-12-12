"""Release evidence validator tests; synthetic bytes are not ISO acceptance."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "release/validate_acceptance.py"
SPEC = importlib.util.spec_from_file_location("release_acceptance", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.iso = self.root / "synthetic.iso"
        self.iso.write_bytes(b"synthetic validator fixture, not a bootable ISO")
        self.sha = hashlib.sha256(self.iso.read_bytes()).hexdigest()
        self.evidence = self.root / "evidence.json"
        self.evidence.write_text('{"fixture": true}\n')
        self.reference = {"path": "evidence.json", "sha256": hashlib.sha256(self.evidence.read_bytes()).hexdigest()}
        self.report = {
            "schema_version": 1,
            "product": "MI Linux",
            "artifact": {"filename": self.iso.name, "sha256": self.sha, "size_bytes": self.iso.stat().st_size},
            "build": {
                "source_commit": "a" * 40, "profile": "live-preview", "built_at": "2026-01-01",
                **{key: copy.deepcopy(self.reference) for key in MODULE.BUILD_INPUTS},
            },
            "checks": {key: {"status": "pass", "artifact_sha256": self.sha,
                             "evidence": [copy.deepcopy(self.reference)]} for key in MODULE.INSTALL_GATES},
        }

    def validate(self, report=None, scope="installation"):
        return MODULE.validate(self.report if report is None else report,
                               evidence_root=self.root, iso_path=self.iso, scope=scope)

    def test_complete_fixture_checks_manifest_but_never_authorizes_promotion(self):
        result = self.validate()
        self.assertTrue(result["scope_requirements_met"])
        self.assertFalse(result["independently_executed_acceptance_checks"])
        self.assertFalse(result["release_promotion_authorized"])

    def test_every_required_gate_blocks_on_fail_unverified_or_absence(self):
        for gate in MODULE.INSTALL_GATES:
            for status in ("fail", "unverified", None):
                with self.subTest(gate=gate, status=status):
                    report = copy.deepcopy(self.report)
                    if status is None:
                        del report["checks"][gate]
                    else:
                        report["checks"][gate]["status"] = status
                    self.assertEqual(self.validate(report)["blocked_checks"], [gate])

    def test_live_scope_does_not_imply_installation(self):
        report = copy.deepcopy(self.report)
        report["checks"] = {key: value for key, value in report["checks"].items() if key in MODULE.LIVE_GATES}
        self.assertTrue(self.validate(report, "live-evaluation")["scope_requirements_met"])
        self.assertFalse(self.validate(report, "installation")["scope_requirements_met"])

    def test_bios_support_requires_its_own_receipt(self):
        self.report["build"]["supported_firmware"] = ["bios", "uefi"]
        self.assertEqual(self.validate()["blocked_checks"], ["bios_boot"])

    def test_bios_scope_cannot_remove_installation_uefi_gate(self):
        self.report["build"]["supported_firmware"] = ["bios"]
        del self.report["checks"]["uefi_boot"]
        self.assertIn("uefi_boot", self.validate()["blocked_checks"])

    def test_invalid_firmware_scope_is_rejected(self):
        for value in ([], ["bios", "bios"], ["unknown"], [["uefi"]], "uefi", [True]):
            with self.subTest(value=value):
                self.report["build"]["supported_firmware"] = value
                with self.assertRaises(MODULE.EvidenceError):
                    self.validate()

    def test_another_iso_cannot_reuse_passing_checks(self):
        self.report["checks"]["login"]["artifact_sha256"] = "b" * 64
        with self.assertRaisesRegex(MODULE.EvidenceError, "another ISO"):
            self.validate()

    def test_iso_same_size_tamper_is_rejected(self):
        self.iso.write_bytes(b"X" * self.iso.stat().st_size)
        with self.assertRaisesRegex(MODULE.EvidenceError, "ISO bytes"):
            self.validate()

    def test_iso_size_checked_before_hashing(self):
        self.report["artifact"]["size_bytes"] += 1
        with self.assertRaisesRegex(MODULE.EvidenceError, "ISO size"):
            self.validate()

    def test_passing_without_receipt_is_rejected(self):
        self.report["checks"]["login"]["evidence"] = []
        with self.assertRaisesRegex(MODULE.EvidenceError, "require evidence"):
            self.validate()

    def test_tampered_evidence_fails(self):
        self.evidence.write_text("tampered")
        with self.assertRaisesRegex(MODULE.EvidenceError, "Evidence SHA256"):
            self.validate()

    def test_reference_hash_type_and_format(self):
        for value in (None, False, "ABC", "A" * 64):
            self.report["build"]["package_manifest"]["sha256"] = value
            with self.assertRaises(MODULE.EvidenceError):
                self.validate()

    def test_missing_build_inputs_fail(self):
        for key in MODULE.BUILD_INPUTS:
            report = copy.deepcopy(self.report)
            del report["build"][key]
            with self.subTest(key=key), self.assertRaises(MODULE.EvidenceError):
                self.validate(report)

    def test_path_traversal_absolute_and_ambiguous_paths_fail(self):
        for value in ("../evidence.json", str(self.evidence), "folder/../evidence.json", "./evidence.json",
                      "folder//evidence.json", "folder\\evidence.json", "", None):
            with self.subTest(value=value):
                self.report["build"]["package_manifest"]["path"] = value
                with self.assertRaises(MODULE.EvidenceError):
                    self.validate()

    def test_control_and_surrogate_evidence_paths_fail_closed(self):
        for path in ("bad\x00path", "bad\ud800path", "bad\udfffpath", "bad\npath", "bad\x7fpath"):
            with self.subTest(path=repr(path)):
                self.report["build"]["package_manifest"]["path"] = path
                with self.assertRaises(MODULE.EvidenceError):
                    self.validate()

    def test_cli_rejects_malformed_evidence_without_traceback(self):
        path = self.root / "report.json"
        for value in ("nul\x00name", "surrogate\ud800name"):
            self.report["build"]["package_manifest"]["path"] = value
            path.write_text(json.dumps(self.report))
            result = subprocess.run([sys.executable, str(SCRIPT), str(path), "--iso", str(self.iso)],
                                    text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(json.loads(result.stderr)["valid_manifest"])

    def test_symlinked_evidence_leaf_fails(self):
        alias = self.root / "alias.json"
        alias.symlink_to(self.evidence)
        self.report["build"]["package_manifest"]["path"] = alias.name
        with self.assertRaises(MODULE.EvidenceError):
            self.validate()

    def test_symlinked_parent_fails_even_within_evidence_root(self):
        (self.root / "alias").symlink_to(self.root, target_is_directory=True)
        self.report["build"]["package_manifest"]["path"] = "alias/evidence.json"
        with self.assertRaises(MODULE.EvidenceError):
            self.validate()

    def test_evidence_directory_is_not_a_file(self):
        (self.root / "directory").mkdir()
        self.report["build"]["package_manifest"]["path"] = "directory"
        with self.assertRaises(MODULE.EvidenceError):
            self.validate()

    def test_fifo_is_rejected_without_blocking(self):
        os.mkfifo(self.root / "pipe")
        self.report["build"]["package_manifest"]["path"] = "pipe"
        with self.assertRaises(MODULE.EvidenceError):
            self.validate()

    def test_per_file_size_budget(self):
        with mock.patch.object(MODULE, "MAX_EVIDENCE_BYTES", 1):
            with self.assertRaisesRegex(MODULE.EvidenceError, "per-file"):
                self.validate()

    def test_aggregate_size_budget(self):
        with mock.patch.object(MODULE, "MAX_TOTAL_EVIDENCE_BYTES", self.evidence.stat().st_size):
            with self.assertRaisesRegex(MODULE.EvidenceError, "aggregate"):
                self.validate()

    def test_evidence_count_bound(self):
        self.report["checks"]["login"]["evidence"] = [self.reference] * (MODULE.MAX_EVIDENCE_PER_CHECK + 1)
        with self.assertRaisesRegex(MODULE.EvidenceError, "evidence list"):
            self.validate()

    def test_unknown_or_malformed_status_fails(self):
        for value in ("skipped", "success", True, None):
            self.report["checks"]["login"]["status"] = value
            with self.assertRaises(MODULE.EvidenceError):
                self.validate()

    def test_invalid_source_commit_or_date_fails(self):
        for field, value in (("source_commit", "main"), ("source_commit", "A" * 40),
                             ("built_at", "2026-02-30"), ("built_at", 20260101),
                             ("profile", "../unsafe")):
            report = copy.deepcopy(self.report)
            report["build"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(MODULE.EvidenceError):
                self.validate(report)

    def test_bool_schema_and_size_are_not_integers(self):
        for field in ("schema_version", "size_bytes"):
            report = copy.deepcopy(self.report)
            if field == "schema_version":
                report[field] = True
            else:
                report["artifact"][field] = True
            with self.assertRaises(MODULE.EvidenceError):
                self.validate(report)

    def test_duplicate_json_keys_fail_closed(self):
        path = self.root / "duplicate.json"
        path.write_text('{"checks": {}, "checks": {}}')
        with self.assertRaisesRegex(MODULE.EvidenceError, "Duplicate"):
            MODULE.load_manifest(path)

    def test_manifest_size_is_bounded(self):
        path = self.root / "large.json"
        path.write_bytes(b" " * (MODULE.MAX_MANIFEST_BYTES + 1))
        with self.assertRaisesRegex(MODULE.EvidenceError, "size limit"):
            MODULE.load_manifest(path)

    def test_manifest_symlink_and_fifo_are_not_read(self):
        alias = self.root / "alias.json"
        alias.symlink_to(self.evidence)
        with self.assertRaises(OSError):
            MODULE.load_manifest(alias)
        pipe = self.root / "pipe"
        os.mkfifo(pipe)
        with self.assertRaises(MODULE.EvidenceError):
            MODULE.load_manifest(pipe)

    def test_cli_exit_codes_valid_blocked_and_invalid(self):
        path = self.root / "report.json"
        for status, expected_code in (("pass", 0), ("unverified", 2), ("success", 1)):
            self.report["checks"]["login"]["status"] = status
            path.write_text(json.dumps(self.report))
            result = subprocess.run([sys.executable, str(SCRIPT), str(path), "--iso", str(self.iso)],
                                    text=True, capture_output=True, timeout=10)
            self.assertEqual(result.returncode, expected_code, result.stderr)
            if expected_code != 1:
                self.assertFalse(json.loads(result.stdout)["release_promotion_authorized"])


if __name__ == "__main__":
    unittest.main()
