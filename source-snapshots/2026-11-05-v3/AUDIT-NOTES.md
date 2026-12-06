# Source-export audit scope

The original recipe was read directly from its Git commit, not from an untracked
or generated build tree. Every original blob/symlink was checked by recomputing
its Git object ID. Each export manifest identifies retained/omitted entries and
original/export hashes; only documented generic build-path/fixture-user changes
were made to executable historical source.

The release source archive was recursively inspected in memory, including every
member of the three nested native source tarballs. Checks cover member path
traversal, duplicates, special files, links, unexpected ELF/PE executables,
private workspace/builder identifiers and addresses, common credential/token/
private-key/password-hash formats, image EXIF/XMP GPS fields, and every public
key file's OpenPGP packets. Public keys parse without secret-key packets. Image
metadata includes artwork tool/timestamp identifiers but no GPS/location tags or
personal-user fields. Two absolute recipe links are intentional host live-build
tool references; all remaining links are relative source/package links.

A separate broad textual label review found only: an existing secret-detection
regex, a literal documented `scoped-cloudflare-api-token` placeholder and environment
variable tests, Calamares's `setRootPassword: false`, and an existing scoped
wallpaper-helper NOPASSWD policy. None is an account password or API credential.
The literal placeholder and functional configuration are retained, not erased.
Generic live user `milinux`, fixture `/home/user`, functional historical policy
filenames, upstream developer copyright identities and public project repository
URLs are legitimate source inputs, not exported private user data.

The 45 runtime bundle entries and original pinned manifest were rehashed and
inventory-compared with no extra/missing files. Original stock and derivative
udebs were compared across complete payload/control tar inventories, including
ownership, permissions and link targets, proving every modified runtime byte is
covered by the unchanged readable source. The three native source descriptors
were verified with the Debian developer keyring, and their signed tarball sizes/
SHA256 values were checked. The portable reconstruction helper was exercised only
in its read-only check mode; no package or image build was run.

Python and shell syntax checks, including the one unmodified historical recipe
shell failure, are reported in the top-level README. No new VM tests, image
modifications, QA-data export, live website/APT changes or release uploads were
part of this audit. Scope gaps in the top-level README remain explicit; the audit
is not a claim of complete whole-ISO source closure or installation safety.
