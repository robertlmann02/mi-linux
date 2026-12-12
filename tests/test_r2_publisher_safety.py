"""R2 publisher safety with synthetic files and local recording executables only.

No real rclone, Wrangler, network, cloud credentials or ISO images are used.
The private RED check may point SCRIPT at a historical scratch copy; production
code has no test-only bypass or configuration hook.
"""
import hashlib
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/publish-mi-linux-r2.sh"
BASH = "/bin/bash"

RECORDER = '''#!/usr/bin/python3 -I
import json
import os
from pathlib import Path
import sys
kind = 'rclone' if 'rclone' in Path(sys.argv[0]).name else 'wrangler'
args = sys.argv[1:]
log = Path(os.environ['R2_FIXTURE_LOG'])
previous = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
operation = args[2] if kind == 'rclone' else ' '.join(args[:4] if args[:3] == ['r2', 'bucket', 'dev-url'] else args[:3])
ordinal = 1 + sum(row['kind'] == kind and row['operation'] == operation for row in previous)
with log.open('a') as stream:
    stream.write(json.dumps({'kind': kind, 'args': args, 'operation': operation, 'ordinal': ordinal}) + '\\n')
if os.environ.get('R2_FIXTURE_FAIL') == f'{kind}:{operation}:{ordinal}':
    raise SystemExit(37)
print('local fixture command completed')
'''


def run_helper_source():
    text = SCRIPT.read_text()
    match = re.search(r"(?ms)^run\(\) \{\n.*?^\}", text)
    if match is None:
        raise AssertionError("Publisher run helper was not found")
    return match.group()


class R2PublisherSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="r2-publisher-fixture-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        # PATH contains only explicitly selected local utilities and fake cloud
        # executables: npx/curl/wget/ssh and actual publishers are unreachable.
        for name in ("awk", "basename", "cat", "cp", "date", "python3", "sha256sum", "stat"):
            executable = shutil.which(name, path="/usr/bin:/bin")
            assert executable is not None, name
            (self.bin / name).symlink_to(executable)
        for name in ("rclone", "wrangler", "fake rclone ' executable", "fake wrangler ' executable"):
            path = self.bin / name
            path.write_text(RECORDER)
            path.chmod(0o755)
        self.log = self.root / "commands.jsonl"
        self.website = self.root / "website"
        self.website.mkdir()
        self.page = self.website / "download.html"
        self.page.write_text("https://downloads.example.com/mi-linux/founder-preview/image.iso\n")
        self.iso = self.root / "fixture.iso"
        self.make_artifacts(self.iso)
        self.env = {
            "PATH": str(self.bin), "HOME": str(self.root), "TMPDIR": str(self.root),
            "LANG": "C.UTF-8", "R2_FIXTURE_LOG": str(self.log),
            "RCLONE": str(self.bin / "rclone"), "WRANGLER": str(self.bin / "wrangler"),
            "MI_LINUX_ISO": str(self.iso), "MI_LINUX_WEBSITE_DIR": str(self.website),
            "R2_ACCOUNT_ID": "fixture-account-not-a-real-account",
            "R2_ACCESS_KEY_ID": "fixture-access-not-a-credential",
            "R2_SECRET_ACCESS_KEY": "fixture-value-not-a-credential",
            "CLOUDFLARE_API_TOKEN": "fixture-value-not-a-token",
        }

    def make_artifacts(self, iso):
        iso.write_bytes(b"Synthetic package-publisher test fixture, not an ISO")
        digest = hashlib.sha256(iso.read_bytes()).hexdigest()
        Path(str(iso) + ".sha256").write_text(f"{digest}  {iso.name}\n")
        Path(str(iso) + ".sha512").write_text("synthetic SHA512 sidecar fixture\n")
        Path(str(iso) + ".sig").write_text("synthetic detached-signature sidecar fixture\n")

    def invoke(self, *args, updates=None):
        env = dict(self.env)
        env.update(updates or {})
        return subprocess.run([BASH, str(SCRIPT), *args], cwd=self.root, env=env,
                              capture_output=True, text=True, timeout=20)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def test_run_helper_keeps_command_injection_payload_literal(self):
        marker = self.root / "injection-sentinel"
        payload = "literal; printf injected > " + shlex.quote(str(marker)) + "; #"
        source = "set -eu\nDRY_RUN=0\n" + run_helper_source()
        source += "\nrun /usr/bin/printf '%s\\n' " + shlex.quote(payload) + "\n"
        result = subprocess.run([BASH, "-c", source], env=self.env, capture_output=True,
                                text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists(), "A literal argument executed a second shell command")
        self.assertTrue(result.stdout.endswith(payload + "\n"), result.stdout)

    def test_run_helper_propagates_failure_exit_status(self):
        source = "set -eu\nDRY_RUN=0\n" + run_helper_source()
        source += "\nrun /bin/bash -c 'exit 37'\nprintf unreachable\n"
        result = subprocess.run([BASH, "-c", source], env=self.env, capture_output=True,
                                text=True, timeout=10)
        self.assertEqual(result.returncode, 37)
        self.assertNotIn("unreachable", result.stdout)

    def test_run_helper_dry_run_does_not_execute(self):
        marker = self.root / "dry-run-sentinel"
        source = "set -eu\nDRY_RUN=1\n" + run_helper_source()
        source += "\nrun /bin/bash -c " + shlex.quote("printf executed > " + shlex.quote(str(marker))) + "\n"
        result = subprocess.run([BASH, "-c", source], env=self.env, capture_output=True,
                                text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists())

    def test_complete_fake_publish_preserves_all_operations_and_options(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls()
        self.assertEqual([row["kind"] for row in calls],
                         ["wrangler", "rclone", "rclone", "rclone", "rclone", "rclone", "wrangler", "wrangler"])
        self.assertEqual(calls[0]["args"], ["r2", "bucket", "create", "mi-linux-downloads"])
        for index, suffix in enumerate(("", ".sha256", ".sha512", ".sig"), start=1):
            args = calls[index]["args"]
            self.assertEqual(args[:3], ["--config", "/dev/null", "copyto"])
            self.assertEqual(args[3], str(self.iso) + suffix)
            self.assertEqual(args[4], "MI_R2:mi-linux-downloads/founder-preview/fixture.iso" + suffix)
            self.assertIn("--s3-no-check-bucket", args)
        self.assertEqual(calls[1]["args"][5:], ["--s3-upload-cutoff", "64M", "--s3-chunk-size", "64M",
                                                "--s3-no-check-bucket", "--progress"])
        self.assertEqual(calls[5]["args"], ["--config", "/dev/null", "ls", "MI_R2:mi-linux-downloads/founder-preview",
                                           "--s3-no-check-bucket"])
        self.assertEqual(calls[6]["args"], ["r2", "bucket", "dev-url", "enable", "mi-linux-downloads"])
        self.assertEqual(calls[7]["args"], ["r2", "bucket", "dev-url", "get", "mi-linux-downloads"])

    def test_default_executables_use_literal_argv_and_null_rclone_config(self):
        result = self.invoke(updates={"RCLONE": "", "WRANGLER": ""})
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 8)
        self.assertEqual(calls[0]["kind"], "wrangler")
        self.assertEqual(calls[1]["args"][:3], ["--config", "/dev/null", "copyto"])

    def test_spaces_apostrophes_and_shell_characters_are_literal_arguments(self):
        marker = self.root / "argument-sentinel"
        # Both substitution syntax and a quote/semicolon payload must be inert.
        name = "fixture space ' ; $(printf injected > argument-sentinel) [*].iso"
        iso = self.root / name
        self.make_artifacts(iso)
        bucket = "fixture bucket ' ; $(printf injected > argument-sentinel)"
        prefix = "fixture prefix ' ; $(printf injected > argument-sentinel)"
        result = self.invoke(updates={"MI_LINUX_ISO": str(iso), "MI_LINUX_R2_BUCKET": bucket,
                                      "MI_LINUX_R2_PREFIX": prefix,
                                      "RCLONE": str(self.bin / "fake rclone ' executable"),
                                      "WRANGLER": str(self.bin / "fake wrangler ' executable")})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(marker.exists())
        calls = self.calls()
        self.assertEqual(calls[0]["args"][-1], bucket)
        self.assertEqual(calls[1]["args"][3], str(iso))
        self.assertEqual(calls[1]["args"][4], f"MI_R2:{bucket}/{prefix}/{name}")
        self.assertEqual(calls[-1]["args"][-1], bucket)

    def test_each_upload_failure_stops_and_propagates(self):
        for ordinal in range(1, 5):
            with self.subTest(upload=ordinal):
                self.log.unlink(missing_ok=True)
                result = self.invoke(updates={"R2_FIXTURE_FAIL": f"rclone:copyto:{ordinal}",
                                              "UPDATE_WEBSITE": "1", "MI_LINUX_R2_PUBLIC_BASE": "https://example.invalid"})
                self.assertEqual(result.returncode, 37, result.stderr)
                self.assertEqual(sum(row["operation"] == "copyto" for row in self.calls()), ordinal)
                self.assertFalse(any(row["operation"] == "ls" for row in self.calls()))
                self.assertEqual(len(list(self.website.iterdir())), 1)

    def test_listing_failure_stops_before_public_url_operations(self):
        result = self.invoke(updates={"R2_FIXTURE_FAIL": "rclone:ls:1"})
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertFalse(any(row["operation"].startswith("r2 bucket dev-url") for row in self.calls()))

    def test_public_url_get_failure_propagates(self):
        result = self.invoke(updates={"R2_FIXTURE_FAIL": "wrangler:r2 bucket dev-url get:1"})
        self.assertEqual(result.returncode, 37, result.stderr)

    def test_optional_bucket_creation_failure_preserves_legacy_best_effort(self):
        result = self.invoke(updates={"R2_FIXTURE_FAIL": "wrangler:r2 bucket create:1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.calls()), 8)
        self.assertIn("Bucket creation", result.stderr)

    def test_optional_public_url_enable_failure_preserves_legacy_best_effort(self):
        result = self.invoke(updates={"R2_FIXTURE_FAIL": "wrangler:r2 bucket dev-url enable:1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls()[-1]["operation"], "r2 bucket dev-url get")
        self.assertIn("public URL", result.stderr)

    def test_without_optional_cloudflare_token_only_rclone_is_used(self):
        result = self.invoke(updates={"CLOUDFLARE_API_TOKEN": ""})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([row["kind"] for row in self.calls()], ["rclone"] * 5)

    def test_dry_run_runs_no_cloud_commands_and_writes_no_website_files(self):
        before = self.page.read_bytes()
        result = self.invoke("--dry-run", updates={"UPDATE_WEBSITE": "1", "MI_LINUX_R2_PUBLIC_BASE": "https://example.invalid"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.page.read_bytes(), before)
        self.assertEqual(list(self.website.iterdir()), [self.page])

    def test_dry_run_without_credentials_never_executes_or_updates(self):
        result = self.invoke("--dry-run", updates={"R2_ACCESS_KEY_ID": "", "R2_SECRET_ACCESS_KEY": "",
                                                   "R2_ACCOUNT_ID": "", "UPDATE_WEBSITE": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(list(self.website.iterdir()), [self.page])

    def test_real_mode_missing_credentials_stops_before_cloud_commands(self):
        result = self.invoke(updates={"R2_ACCESS_KEY_ID": ""})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.calls(), [])

    def test_checksum_mismatch_blocks_before_cloud_commands(self):
        Path(str(self.iso) + ".sha256").write_text("0" * 64 + "  fixture.iso\n")
        result = self.invoke()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.calls(), [])

    def test_website_update_preserves_backup_and_replacement_behavior(self):
        before = self.page.read_bytes()
        result = self.invoke(updates={"UPDATE_WEBSITE": "1", "MI_LINUX_R2_PUBLIC_BASE": "https://example.invalid/"})
        self.assertEqual(result.returncode, 0, result.stderr)
        backups = list(self.website.glob("*.pre-r2.*.bak"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), before)
        self.assertEqual(self.page.read_text(), "https://example.invalid/founder-preview/image.iso\n")

    def test_command_override_is_one_executable_not_shell_code(self):
        marker = self.root / "override-sentinel"
        override = str(self.bin / "rclone") + "; printf injected > " + str(marker)
        result = self.invoke(updates={"RCLONE": override, "CLOUDFLARE_API_TOKEN": ""})
        self.assertEqual(result.returncode, 127, result.stderr)
        self.assertFalse(marker.exists())
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
