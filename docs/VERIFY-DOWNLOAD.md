# Verify an MI Linux download before writing a USB

[Desktop](#desktop) · [Server](#server) · [Founder Preview](#founder)

The Alpha byte counts and hashes were checked on Linux using GNU tools, shasum and PowerShell 7. Native Windows and macOS validation is pending. Use the section for your exact release. **Stop before writing or booting if the byte count, checksum or signing key differs, or if signature verification fails.** A hash checks file contents. A signature ties a checksum list to a key. Neither establishes who controls that key without independent confirmation, or whether the image works on your hardware.

<a id="desktop"></a>

## Desktop 2027.1 Alpha 1

From [Desktop downloads](https://mi-linux.mannindustries.org/download.html#desktop), save `mi-linux-desktop-2027.1-alpha1-amd64.iso`, `SHA256SUMS`, `SHA256SUMS.asc` and `development.asc` together in a new Desktop download folder. [Authenticate the manifest](#signatures) and compare its Desktop ISO row with the following values and your local result.

- Bytes: `2439137280`
- SHA256: `b9d2a2db9df0cf51fd99f61fc3fa9e37a8916cab3f4f35293e493620eeeebeb1`

Open a terminal in that folder. Run only the block for your operating system.

**Linux**

```sh
wc -c < mi-linux-desktop-2027.1-alpha1-amd64.iso
sha256sum mi-linux-desktop-2027.1-alpha1-amd64.iso
```

**macOS Terminal**

```sh
wc -c < mi-linux-desktop-2027.1-alpha1-amd64.iso
shasum -a 256 mi-linux-desktop-2027.1-alpha1-amd64.iso
```

**Windows PowerShell**

```powershell
(Get-Item -LiteralPath .\mi-linux-desktop-2027.1-alpha1-amd64.iso).Length
(Get-FileHash -LiteralPath .\mi-linux-desktop-2027.1-alpha1-amd64.iso -Algorithm SHA256).Hash
```

Once the exact size, all hash digits and the signature check agree, [prepare the Desktop USB](CREATE-BOOTABLE-USB.md#desktop).

<a id="server"></a>

## Server 2027.1 Alpha 1

Use [Server downloads](https://mi-linux.mannindustries.org/download.html#server). Put `mi-linux-server-2027.1-alpha1-amd64.iso` and the Server copies of `SHA256SUMS`, `SHA256SUMS.asc` and `development.asc` in their own folder. The manifest filenames are identical across editions but the contents differ. [Verify the Server signature](#signatures) before trusting the ISO row.

- Bytes: `621084672`
- SHA256: `a39ce47c5e8d0fe865327fcd97297a902daef309f4567d7f453503e6a4543d73`

From the Server folder, check the downloaded bytes and digest on the machine preparing the USB:

**Linux**

```sh
wc -c < mi-linux-server-2027.1-alpha1-amd64.iso
sha256sum mi-linux-server-2027.1-alpha1-amd64.iso
```

**macOS Terminal**

```sh
wc -c < mi-linux-server-2027.1-alpha1-amd64.iso
shasum -a 256 mi-linux-server-2027.1-alpha1-amd64.iso
```

**Windows PowerShell**

```powershell
(Get-Item -LiteralPath .\mi-linux-server-2027.1-alpha1-amd64.iso).Length
(Get-FileHash -LiteralPath .\mi-linux-server-2027.1-alpha1-amd64.iso -Algorithm SHA256).Hash
```

Check the full result against both the signed Server entry and the values above before [creating Server media](CREATE-BOOTABLE-USB.md#server).

<a id="signatures"></a>

## Authenticate the Alpha 1 manifests

These commands use GnuPG (`gpg`) in a Linux or macOS terminal or Windows PowerShell. If it is unavailable, use a trusted GnuPG installation before continuing. In the selected edition’s folder, inspect the key **before importing it**:

```sh
gpg --show-keys --fingerprint development.asc
```

The Alpha 1 development key fingerprint is `529FB742F3CA7174D028D8F97E397368006F928A`. Confirm the full fingerprint through a separately trusted channel, such as a previously authenticated communication with the maintainer. This page and a key downloaded alongside the ISO are not independent proof. Stop if you cannot authenticate it or if unexpected keys appear.

```sh
gpg --import development.asc
gpg --verify SHA256SUMS.asc SHA256SUMS
```

Require a successful verification and a good signature from the expected key. A trust warning is not proof of ownership. Open `SHA256SUMS` as text and locate the exact ISO filename, not a source archive, key or notes entry. Compare all 64 hexadecimal digits, ignoring letter case only. The signature covers the list, not the ISO directly. You need not download the other listed assets to compare the ISO manually.

For an additional SHA512 check, download that edition’s `SHA512SUMS` and `SHA512SUMS.asc`. Run `gpg --verify SHA512SUMS.asc SHA512SUMS`. Use the same filename as above with `sha512sum` on Linux, `shasum -a 512` on macOS or `Get-FileHash -Algorithm SHA512` in PowerShell. Compare the entire digest with the authenticated SHA512 row.

<a id="founder"></a>

## Founder Preview — December 12, 2026

Download the [Founder prerelease](https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261212) into a separate directory. Founder uses different filenames and signing material from Alpha 1.

- File: `mi-linux-forky-founder-amd64.iso`
- Bytes: `3055550464` (3,055,550,464)
- SHA256: `be646dcaa2c2e3146ef9f1ed4a4af84eeceb91feca4ad0d75b2fe2909ad52d09`

**Linux terminal**

```sh
wc -c < mi-linux-forky-founder-amd64.iso
sha256sum mi-linux-forky-founder-amd64.iso
```

**macOS Terminal**

```sh
wc -c < mi-linux-forky-founder-amd64.iso
shasum -a 256 mi-linux-forky-founder-amd64.iso
```

**Windows PowerShell**

```powershell
(Get-Item -LiteralPath .\mi-linux-forky-founder-amd64.iso).Length
(Get-FileHash -LiteralPath .\mi-linux-forky-founder-amd64.iso -Algorithm SHA256).Hash
```

Compare the full digest and byte count. The [December 11 audit](IMAGE-AUDIT-2026-12-11.md) recorded fingerprint `0094056963428AE05D79A4DB027156E99ED09243` with undefined owner trust for the earlier image. That audit does not authenticate the December 12 refresh. Independently confirm the key for your release before importing it. With the matching Founder signature files and trusted key, check the ISO directly or verify the checksum signature and compare the signed entry:

```sh
gpg --verify mi-linux-forky-founder-amd64.iso.sig mi-linux-forky-founder-amd64.iso
gpg --verify mi-linux-forky-founder-amd64.iso.sha256.asc mi-linux-forky-founder-amd64.iso.sha256
```

Do not count missing evidence as a verified signature. See [Founder installation](INSTALL.md#founder) for physical installation and live evaluation.

## If a check fails

Check for incomplete downloads, browser-added suffixes, mixed editions or an HTML error page saved as a file. Download a fresh set from the official release into an empty folder and retry. Never edit a manifest to make a check pass. [Report repeated failures](https://github.com/robertlmann02/mi-linux/issues) with the edition, filename, byte count, digest and error, excluding credentials and private URLs.
