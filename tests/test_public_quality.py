"""Offline regressions for public-source QA; no network or host mutation."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("public_quality", ROOT / "scripts/quality_check.py")
assert SPEC is not None and SPEC.loader is not None
quality = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quality)


class PublicQualityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def inspect(self, *paths):
        return quality.inspect_tree(self.root, list(paths))

    def test_compilation_is_read_only(self):
        path = self.write("app.py", "value = 1\n")
        self.assertEqual(self.inspect(path), [])
        self.assertFalse((self.root / "__pycache__").exists())

    def test_python_syntax_failure_is_fatal(self):
        result = self.inspect(self.write("app.py", "def broken(:\n"))
        self.assertEqual(result[0]["rule"], "python-syntax")
        self.assertEqual(result[0]["severity"], "error")

    def test_historical_syntax_is_reported_not_repaired(self):
        path = self.write("source-snapshots/app.py", "def broken(:\n")
        before = path.read_bytes()
        self.assertEqual(self.inspect(path)[0]["severity"], "warning")
        self.assertEqual(path.read_bytes(), before)

    def test_extensionless_python_is_compiled(self):
        result = self.inspect(self.write("bin/app", "#!/usr/bin/python3\ndef broken(:\n"))
        self.assertEqual(result[0]["rule"], "python-syntax")

    def test_shell_errors_are_fatal(self):
        result = self.inspect(self.write("auto/build", "#!/bin/sh\nif\n"))
        self.assertEqual(result[0]["rule"], "shell-syntax")

    def test_broken_markdown_link_is_fatal(self):
        result = self.inspect(self.write("README.md", "[guide](docs/missing.md)"))
        self.assertEqual(result[0]["rule"], "broken-local-link")

    def test_external_links_are_not_fetched(self):
        path = self.write("README.md", "[web](https://example.org/) [email](mailto:team@example.org)")
        self.assertEqual(self.inspect(path), [])

    def test_code_block_examples_are_not_navigation(self):
        path = self.write("README.md", "```md\n[example](missing.md)\n```\n")
        self.assertEqual(self.inspect(path), [])

    def test_reference_style_links_are_checked(self):
        result = self.inspect(self.write("README.md", "[guide][g]\n[g]: docs/missing.md\n"))
        self.assertEqual(result[0]["rule"], "broken-local-link")

    def test_local_link_cannot_escape_repository(self):
        path = self.write("README.md", "[outside](../)")
        self.assertEqual(self.inspect(path)[0]["rule"], "broken-local-link")

    def test_root_relative_website_link(self):
        self.write("website/guide.html", "MI Linux")
        page = self.write("website/nested/page.html", '<a href="/guide.html">MI Linux</a>')
        self.assertEqual(self.inspect(page), [])

    def test_html_anchor_is_checked(self):
        page = self.write("page.html", '<a href="#missing">MI Linux</a>')
        self.assertEqual(self.inspect(page)[0]["rule"], "broken-local-anchor")
        page.write_text('<a href="#main">MI Linux</a><main id="main"></main>')
        self.assertEqual(self.inspect(page), [])

    def test_synthetic_secret_is_redacted_in_finding(self):
        token = "gh" + "p_" + "A" * 36
        result = self.inspect(self.write("example.txt", token))
        self.assertEqual(result[0]["rule"], "credential-pattern")
        self.assertNotIn(token, str(result))

    def test_public_key_header_is_allowed(self):
        path = self.write("key.asc", "-----BEGIN PGP PUBLIC KEY BLOCK-----")
        self.assertEqual(self.inspect(path), [])

    def test_missing_linter_cannot_pass(self):
        with patch.object(quality.shutil, "which", return_value=None):
            result = quality.lint(self.root, [])
        self.assertEqual(len(result), 4)
        self.assertTrue(all(x["severity"] == "error" for x in result))

    def test_secret_lint_normalizes_relative_paths_and_preserves_review_findings(self):
        import json
        from types import SimpleNamespace
        payloads = [[], {"results": [], "errors": []}, [], {"results": {
            "example.txt": [
                {"type": "Hex High Entropy String", "line_number": 1},
                {"type": "Private Key", "line_number": 2},
            ],
        }}]
        outputs = [SimpleNamespace(returncode=0, stdout=json.dumps(item)) for item in payloads]
        with patch.object(quality.shutil, "which", return_value="fake"), patch.object(
            quality.subprocess, "run", side_effect=outputs,
        ):
            result = quality.lint(self.root, [])
        self.assertEqual([r["path"] for r in result], ["example.txt", "example.txt"])
        self.assertEqual([r["severity"] for r in result], ["warning", "error"])

    def test_external_source_symlink_is_rejected_without_reading_payload(self):
        path = self.root / "outside.py"
        path.symlink_to(self.root.parent / "nonexistent-private.py")
        result = self.inspect(path)
        self.assertEqual(result[0]["rule"], "source-symlink-escapes-root")

    def test_internal_source_symlink_is_not_followed_by_compiler(self):
        target = self.write("target.py", "def broken(:\n")
        alias = self.root / "alias.py"
        alias.symlink_to(target)
        self.assertEqual(self.inspect(alias), [])

    def test_confirmed_publisher_eval_risk_is_a_fatal_release_blocker(self):
        path = self.write("scripts/publish-mi-linux-r2.sh", 'run() {\n  eval "$@"\n}\n')
        result = self.inspect(path)
        self.assertEqual(result[0]["rule"], "publisher-command-string-eval")
        self.assertEqual(result[0]["severity"], "error")
        self.assertEqual(result[0]["original_severity"], "HIGH")
        self.assertTrue(result[0]["release_blocker"])
        path.write_text('run() {\n  "$@"\n}\n')
        self.assertEqual(self.inspect(path), [])

    def test_permission_placeholder_is_a_release_blocker_not_a_grant(self):
        path = self.write("packages/demo/debian/copyright",
                          "Files: *\nLicense: LicenseRef-PermissionNotSpecified\n")
        result = self.inspect(path)
        notices = [x for x in result if x["rule"] == "unresolved-package-permission"]
        self.assertEqual(len(notices), 1)
        self.assertTrue(notices[0]["release_blocker"])
        self.assertEqual(notices[0]["severity"], "warning")

    def test_package_metadata_and_license_gaps_are_distinct(self):
        path = self.write("packages/demo/debian/control", "Source: demo\n")
        result = self.inspect(path)
        self.assertTrue(any(x["rule"] == "missing-control-field" and x["severity"] == "error" for x in result))
        self.assertTrue(any(x["rule"] == "missing-package-copyright" and x["severity"] == "warning" for x in result))


if __name__ == "__main__":
    unittest.main()
