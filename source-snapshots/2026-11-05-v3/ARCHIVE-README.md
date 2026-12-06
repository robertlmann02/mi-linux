# MI Linux November 5 v3 — historical source export

**Experimental live-USB evaluation only. Not stable or installed-desktop-ready.**

This export accompanies the historical ISO of 3,011,379,200 bytes, SHA256
`1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`.
It is additive archival material, not the current/default build recipe, a new
security baseline, an installation acceptance result, or proof of a byte-reproducible ISO.
The physical USB boot was user-reported successful; the installed desktop handoff
failed after authentication, target audit evidence is incomplete, and Secure Boot
is unverified. See the current public release notes rather than historical reports
for publication status and known issues.

## Contents and exact coverage

- `recipe/`: audited build-source export of tracked commit
  `bd188be0fbf11b58d822dfebf20fe5743bacfbf6`. All 264 tracked blobs/symlinks
  were checked against their Git object IDs before export. 222 build/source,
  asset, test, license and relevant build-documentation entries are retained;
  42 non-build publication/site/general-documentation entries are explicitly
  omitted. `recipe/EXPORT-MANIFEST.json` lists every original entry, original
  Git blob, original SHA256, export SHA256 and any transformation/omission.
- `installer-v3/`: all 70 non-binary files from the exact original v3 archive
  (original SHA256 `294fc3c68d59e05e2498aef096998a3cf95deb66ec8bad1580c4e630bd483033`),
  plus complete native Debian sources and signed source descriptors for
  base-installer 1.226, live-installer 58 and apt-setup 1:0.198; upstream
  copyrights; full GPL texts; a portable reconstruction utility; and a
  whole-package contents/mode/ownership/link comparison.
- `NATIVE-PACKAGE-SOURCE-REFERENCES.json`: 1,774 installed package/version/
  architecture declarations and upstream source lookup references, read from
  the retained filesystem's dpkg status. These are lookup references, **not**
  claims that all those upstream source archives were downloaded or authenticated.
  MI package source refers to `recipe/packages/`; the vendor ONLYOFFICE entry
  is explicitly separate from Debian snapshot references.

The three modified installer packages are:

| Binary package | Version | Historical binary SHA256 |
|---|---|---|
| base-installer | 1.226+mi20261105.4 | ccefb47ca266e3dff7e60efe03444721d597d7cce038bccd824571d59c4aa5ab |
| live-installer | 58+mi20261105.4 | 523999b9fbda2bbce82c83a3c0d2c0ebddabef9d400cec7bb32fd79b786d3851 |
| apt-setup-udeb | 1:0.198+mi20261105.4 | 62535348c79503afb3d48d1da6240b4fba2aa4b0725d660d2ca6594ef78883df |

Every non-control payload/maintainer-script change against the three exact
original Debian udebs is represented by readable, **byte-unchanged** runtime
source in `installer-v3/historical/replacement/`. Version-only control changes
are represented by the original packaging script and portable utility. All
unchanged upstream code, including live-installer's compiled portion, is covered
by the complete native source archives. See `PACKAGE-SOURCE-COVERAGE.json`.

## Transparent privacy transformations

No functional source is blanked or replaced with pretend implementations.
Absolute build-only workspace locations are changed to the documented generic
prefix `/build/mi-linux`; one historical fixture command uses generic `builduser`.
A historical builder attribution is replaced with `generic build host`. The
export manifests bind original and transformed hashes without exposing private
original locations. Runtime payloads, the 45-entry policy bundle and its original
checksum manifest remain byte-unchanged. The historical executable logic is retained.

The original BusyBox **test binary** is omitted, not relabeled as source.
Its required SHA256 is
`c6ba3ec53d605b831068d4ec71954974bbb9da18f78b59e244a772bf3273dc90`.
It is not needed by the portable reconstruction checker. To run the historical
fixture suite, recover the exact installer runtime and missing fixtures as described
in `installer-v3/BUILD.md`; no stand-in binary or test output is supplied here.

Historical `mannpro` policy filenames are functional identifiers retained by the
recipe and its tests, not exported host addresses or a claim about the current
builder. Existing public project repository URLs and legitimate upstream/project
copyright and maintainer identities are preserved.

## Build/reconstruction instructions

For the historical live-build recipe, use an isolated Debian amd64 build machine
with live-build (the recorded builder used 1:20250814), dpkg-dev, debhelper,
ordinary image tools, debootstrap, squashfs-tools,
xorriso and the bootloader tools selected by live-build. Do not run historical
refresh/publish scripts against an installed desktop or production service.

From an extracted, disposable `recipe/` copy:

```sh
python3 -m unittest discover -s tests -v
./auto/config
sudo ./auto/build
```

The recipe's loader symlinks intentionally target `/usr/lib/live/build` and
`/usr/share/live/build` supplied by the build host. The two package-local user
systemd symlinks are relative within the source tree. No other symlinks are
included in this export's recipe. See `docs/founder-build-sources.md` for loader
source reconciliation and `auto/config` for the frozen April 1, 2026 snapshot.
The installer source is a subsequent image-component change: the default recipe
sets `--debian-installer none`; it does **not** by itself reconstruct the v3 ISO.
The local package script also downloads ONLYOFFICE from a moving vendor URL;
substitute the historical authenticated input, not the current download, when
researching the historical image. The provided native package map is the historical
cohort reference, not authorization to upgrade/downgrade packages.

See `installer-v3/BUILD.md` for exact derivative inputs, source rebuild and
historical overlay reconstruction commands. No build or new VM test was run in
preparing this source export; only read-only checks and syntax checks were run.
All 34 Python files parsed. Of 34 shebang-selected shell syntax checks, 33
passed; the unchanged historical `config/includes.chroot/usr/bin/add-calamares-desktop-icon`
failed `sh -n` at line 43 (its preceding `for` line uses `: do` rather than
`; do`). It is retained and reported, not silently repaired or claimed passing.
The eight v3 runtime overlay files passed their applicable shell checks.

## Licenses and remaining source-closure limits

Original project notices and `BRANDING-RIGHTS.md` are retained. The recipe's
original build-script declaration says GPLv3; its original short declaration is
preserved, and the complete GPLv3 text is supplied alongside it. Native upstream
copyrights/licenses are inside each source archive; full GPLv2 and GPLv3 texts
are also provided. `installer-v3/LICENSE-NOTICE.md` distinguishes upstream notices
from historical MI-only files that have no individual license header. This export
does not invent missing licensing declarations or relicense inherited code.

This package closes the **readable-source availability and audited export** for
the historical tracked recipe and all changes in the three named udebs. It is
**not a complete verified corresponding-source mirror for the entire ISO**:

1. The other native package source archives and their exact signed source-index
   mappings have not been collected/verified here. The 1,774-entry status-derived
   reference map is a starting inventory, not that verification.
2. The v3 image assembly reused an earlier filesystem and predecessor ISO; those
   binaries and the full sequence of preceding reconstruction workspace inputs
   are not in this source archive. Original historical scripts are retained,
   with generic workspace configuration, but depend on absent earlier trees,
   metadata and fixture inputs. No standalone/byte-identical ISO rebuild is claimed.
3. Historical MI-only installer helpers lack individual license headers; the
   upstream GPL notices and project build-script declaration are preserved, but
   an explicit authoritative license scope for those standalone additions remains
   to be recorded rather than invented by this export.
4. Exact vendor ONLYOFFICE source correspondence, other vendor/firmware source
   availability, and whole-image source/licensing closure remain unverified.

These are concrete scope limits, not an assertion that the rest of the ISO has
been audited or that source availability makes installation safe.
