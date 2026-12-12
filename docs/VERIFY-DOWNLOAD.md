# How to verify a download

**Founder Preview supports live evaluation and installation with appropriate backups.** Verify
before writing a USB. Download only through the
[project download page](https://mi-linux.mannindustries.org/download.html) or the
[Founder Preview release](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212).

- Expected file: `mi-linux-forky-founder-amd64.iso`
- Expected bytes: **3,055,550,464**
- Expected SHA256: `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`

## Windows PowerShell

Open PowerShell in the download folder:

```powershell
Get-FileHash .\mi-linux-forky-founder-amd64.iso -Algorithm SHA256
(Get-Item .\mi-linux-forky-founder-amd64.iso).Length
```

Compare the hash (case does not matter) and byte count above.

## macOS Terminal

```sh
shasum -a 256 mi-linux-forky-founder-amd64.iso
wc -c < mi-linux-forky-founder-amd64.iso
```

## Linux terminal

```sh
sha256sum mi-linux-forky-founder-amd64.iso
wc -c < mi-linux-forky-founder-amd64.iso
```

With the matching downloaded checksum file in the same folder:

```sh
sha256sum -c mi-linux-forky-founder-amd64.iso.sha256
```

Continue only if the bytes and hash match. These are instructions, not a claim
that a new download was checked on your machine.

## Signatures and audited availability

The [December 11 exact-image audit](IMAGE-AUDIT-2026-12-11.md) verified both the
published detached ISO signature and SHA256-manifest signature for the unchanged
public image. The observed key fingerprint was
`0094056963428AE05D79A4DB027156E99ED09243`; GnuPG reported `TRUST_UNDEFINED`.
This establishes signature/key consistency, not independently authenticated owner
trust. Do not treat a fingerprint copied from the same project-controlled source
as an independent trust anchor.

A checksum detects changed bytes but cannot by itself authenticate the publisher.
If a detached signature and public key are published, compare the full key
fingerprint with an independently trusted project source before trusting it.
Do not trust a key solely because it came from the same download location.

With GnuPG installed and the independently verified key imported:

```sh
gpg --verify mi-linux-forky-founder-amd64.iso.sig mi-linux-forky-founder-amd64.iso
# Or verify the detached checksum signature, then the file:
gpg --verify mi-linux-forky-founder-amd64.iso.sha256.asc mi-linux-forky-founder-amd64.iso.sha256
```

Do not invent a key fingerprint or treat a missing signature as verified. A good
signature still does not prove a usable or secure OS. [Release notes](RELEASE-NOTES-2026-12-12.md)
state the actual runtime limits.

## Troubleshooting

On a mismatch, stop. Check the filename, release and completed byte count, then
retry through the official page. Do not write a mismatched file or edit the
checksum to make it pass. Report repeated mismatches without sharing private
browser/download credentials. Next: [write a USB](CREATE-BOOTABLE-USB.md).
