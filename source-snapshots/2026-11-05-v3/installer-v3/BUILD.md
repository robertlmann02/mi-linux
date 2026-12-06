# Installer v3 source and reconstruction

This is historical experimental source, not an accepted installer or a supported
installed-desktop release. The eight runtime files under `historical/replacement/`
are unchanged from the source archive bound to the published ISO hash. Do not run
them against the build host's root filesystem.

## Authenticated original Debian inputs

Obtain the following unmodified udebs from the Debian pool or its historical
snapshot and verify **both size and SHA256** before using them:

| Relative Debian pool path | Bytes | SHA256 |
|---|---:|---|
| pool/main/b/base-installer/base-installer_1.226_all.udeb | 42020 | 6bb0ec5e9465c336601945628c4f7b7b841d487cf55350d5967d5ae681f690d5 |
| pool/main/l/live-installer/live-installer_58_amd64.udeb | 28144 | b60df57cd03c6a13b853ef78360ea563020cf7fe04d4de999e1465d38a954b72 |
| pool/main/a/apt-setup/apt-setup-udeb_0.198_amd64.udeb | 80204 | a56fda4905de64e3cb03c62c77187f9049099b0d3cf448d77e5482afa3e6c06a |

The SHA256 values and package identities were independently checked against the
retained historical inputs during export. They are not replacement trust anchors
for arbitrary similarly named downloads.

`upstream/` contains the complete Debian native source archives and signed `.dsc`
files downloaded from `https://deb.debian.org/debian/pool/main/`:

- `b/base-installer/base-installer_1.226.{dsc,tar.xz}`
- `l/live-installer/live-installer_58.{dsc,tar.xz}`
- `a/apt-setup/apt-setup_0.198.{dsc,tar.xz}` (source epoch is 1)

All three `.dsc` signatures were verified with the Debian developer keyring.
Every tarball's size and SHA256 match its signed descriptor. This check is
independent of the unrelated Debian archive-signing keyring in the runtime bundle.
See `UPSTREAM-SOURCE-VERIFICATION.json` for the actual bytes and hashes.

Inspect/extract native source on an isolated Debian amd64 machine:

```sh
cd upstream
for dsc in *.dsc; do
    gpgv --keyring /usr/share/keyrings/debian-keyring.gpg "$dsc"
    dpkg-source -x "$dsc"
done
```

The native sources contain their `debian/control`, `debian/rules`, copyright,
translations and build machinery. Install each package's declared Build-Depends
in a disposable build environment, then run `dpkg-buildpackage -us -uc -b` inside
its extracted source tree for upstream compilation. Those upstream builds alone
are not the MI derivative: the historical modification method overlays the
following scripts onto the exact original udebs and changes their Version field.

## Exact modification method

`historical/package-adapter.py` preserves the original method (with only generic
workspace prefixes). `repack-derivatives.py` is a new portable export helper that
uses the same assignment, original input hash checks, runtime manifest, modes,
version changes and `dpkg-deb --root-owner-group -Zgzip -b` command.

- base-installer: `usr/lib/base-installer/library.sh`, source-policy verifier,
  RAM-cache initializer, marker and the early/late finish hooks.
- live-installer: `DEBIAN/postinst`, sourced from
  `historical/replacement/var/lib/dpkg/info/live-installer.postinst`.
- apt-setup-udeb: `usr/bin/apt-setup`.

The rest of each original package, including native compiled payloads, is unchanged.
The version fields become `1.226+mi20261105.4`, `58+mi20261105.4` and
`1:0.198+mi20261105.4` respectively. `PACKAGE-SOURCE-COVERAGE.json` records the
**entire** original-versus-derivative contents/type/mode/ownership/link comparison,
not a selected-line check.

In an extracted installer source directory, place the authenticated udebs in a
separate directory and first run the non-writing check:

```sh
python3 repack-derivatives.py /path/to/authenticated-stock-udebs
```

To deliberately reconstruct packages in an isolated workspace:

```sh
TMPDIR=/path/to/disposable-temp python3 repack-derivatives.py \
    /path/to/authenticated-stock-udebs --build --output rebuilt-udebs
```

The tool refuses different stock bytes and existing output files. It prints the
historical and rebuilt checksums separately. File timestamps/toolchain versions
can change the rebuilt archive hashes, so neither the script nor this export
asserts byte-identical package rebuilding. The build mode was **not run** during
this export; the read-only input/overlay check was run successfully. Upstream
compilation and new package/ISO builds were outside the authorized export scope.

## Policy bundle, historical scripts and fixture inputs

`historical/bundle/SHA256SUMS` remains the original manifest, SHA256
`f69399c455b729dc29369ea70a0d22a261909206f9ae20da22729b8969e09e27`.
All **45** manifest entries were counted and rehashed; none is missing or extra.
They are public APT sources/policy and public signing key material, not private
keys or account credentials. The runtime verifier intentionally pins the manifest.
Do not regenerate it just to accommodate altered inputs.

The original archive's orchestration and fixture scripts are retained under
`historical/`, not turned into empty scaffolding. Their former absolute workspace
prefix is transparently replaced by `/build/mi-linux`. Their expected sibling
directories and previous trees must be populated with the actual historical
inputs before replay. They include predecessor `dispatch-compat-20261105`,
`finalize-recovery-20261105`, installer-media recovery metadata, original stock
finish hooks/initrd and previous ISO/filesystem inputs. These dependencies are
**not supplied by this export**. The BusyBox test binary itself is omitted;
the required exact SHA256 is documented in the top-level README. Do not substitute
host GNU tools and call the original BusyBox suite reproduced.

`historical/REPORT.md` is retained as a historical construction narrative, not a
fresh test log or the current publication status. No private machine logs, QA
accounts, credentials, disks or firmware state are included. Runtime failure and
acceptance gates are stated in the top-level README and current release notes.
