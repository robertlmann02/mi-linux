# Release process and acceptance evidence

For 2027.1 Desktop and Server, see the [edition-specific release criteria](../next/RELEASE.md). The process below describes Founder Preview. No new release, version or tag is created by this documentation.

Founder Preview 2026-12-12 was an offline refresh of the historical November base. A [working physical installation](BARE-METAL-VALIDATION.md) is documented separately from the historical November VM transition; that transition is [pending validation on the December image](KNOWN-ISSUES.md#founder), not a confirmed December failure. Neither observation automatically satisfies every release gate.

## Candidate record

Maintain a public-safe record binding the candidate to its SHA256, size, source
revision, package-input manifests, actual discovered boot/installer structure,
and dated test evidence. Do not infer all ISO metadata from a recipe or filename;
retain an exact-image discovery receipt. Keep private infrastructure identifiers
and credentials out of publication records.

## Acceptance scopes

**Live evaluation** and **installation** are different scopes. Live acceptance
must not silently promote a candidate to installation-ready. An installed boot
to GDM is not a responsive logged-in desktop. Each failed/unverified gate remains
visible under the scope to which it belongs.

The release acceptance validator interface is:

```sh
python3 release/validate_acceptance.py REPORT.json --iso IMAGE.iso --scope live-evaluation
# Installation scope is separate (and is the default if --scope is omitted):
python3 release/validate_acceptance.py REPORT.json --iso IMAGE.iso --scope installation --evidence-root EVIDENCE_DIR
```

`REPORT.json` and `IMAGE.iso` are placeholders for the actual retained report and
image, not examples of fabricated passing evidence. Use the validator's actual
schema/diagnostics for live-evaluation or installation scope; do not invent JSON
fields or mark a test passed without execution. A validator pass checks operator-record structure and hash integrity only. It does
not independently execute or authenticate acceptance tests, perform a security
audit, or authorize promotion. Synthetic unit-test passes are not actual ISO acceptance.

## Publication gate

1. Complete [release checklist](RELEASE-CHECKLIST.md) for the explicitly approved scope.
2. Preserve historical artifacts and source/licensing notices; publish source coverage and gaps.
3. Generate matching checksum/signature assets with the established verified key.
4. Review release notes, warnings, screenshots and links against the final candidate.
5. Obtain maintainer publication approval; candidate construction is not approval.
6. After publication, read back exact metadata and artifact bytes from each promised destination.

Do not report all channels complete from an uploader exit or a successful HEAD
request. Do not call a docs-only push, package upload or historical source export
an ISO rebuild. Historical [release notes](RELEASE-NOTES-2026-11-05-v3.md) are not
a reusable acceptance receipt for new bytes.
## Manifest reference

See [`release/validate_acceptance.py`](../release/validate_acceptance.py) and
[`tests/test_release_acceptance.py`](../tests/test_release_acceptance.py) for the
schema and synthetic fixture. The fixture deliberately uses nonbootable bytes;
**do not publish its all-pass report as release evidence.**

- `schema_version`: integer `1`; `product`: exact string `MI Linux`.
- `artifact`: image `filename`, lowercase SHA256 `sha256`, integer `size_bytes`.
  The validator reads the actual image size and bytes, not just these declarations.
- `build`: `source_commit` (40 or 64 lowercase hex), `profile` identifier,
  `built_at` (`YYYY-MM-DD`), and four `{path, sha256}` references:
  `package_manifest`, `custom_package_manifest`, `configuration_manifest`,
  `environment_manifest`.
- `checks`: map of check names to `{status, artifact_sha256, evidence}`. Status is
  `pass`, `fail` or `unverified`. `evidence` contains `{path, sha256}` references.
  Every passing check needs retained evidence bound to the exact image hash.

For illustration only, an **unverified** check entry has this shape; angle-bracket
placeholders are intentionally not valid hashes and cannot be passing proof:

```json
{
  "live_boot": {
    "status": "unverified",
    "artifact_sha256": "<actual-image-sha256>",
    "evidence": []
  }
}
```

Live scope requires `iso_build`, `iso_checksum`, `release_signature`, `live_boot`,
`security_configuration`, `privacy_audit`, `licensing_sources`, `public_instructions`.
Installation adds `uefi_boot`, `installation`, `installed_boot`, `login`,
`desktop_interaction`, `logout_relogin`, `reboot_shutdown`, `package_updates`,
`core_applications`. Declared BIOS support additionally requires `bios_boot`.
Missing, failed or unverified required checks block that scope.

Evidence paths are relative beneath the trusted evidence root. Traversal,
symlinked paths, special files and duplicate JSON keys are rejected. Limits are
2 MiB for the manifest, 64 MiB per evidence reference and 512 MiB aggregate reads;
review implementation for additional count/type constraints. Default evidence
root is the report's parent directory. Exit `0` means the selected record's scope
requirements are met, `2` means blocked checks, `1` means invalid/inconsistent input.
None means “approved for publication.”
