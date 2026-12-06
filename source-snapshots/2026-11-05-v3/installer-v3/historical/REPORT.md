# Private v3 — narrow installer-RAM source-bundle lifetime repair

**BUILT AND STATIC/FIXTURE VERIFIED. REAL INSTALLATION ACCEPTANCE PENDING. NOT PUBLISHED.**

## Artifact

Builder: generic build host.

`/build/mi-linux/approved-di-rebuild-20261105/media-bundle-cache-repair-20261105/mi-linux-founder-graphical-private-v3-20261105.iso`

- Bytes: **3011379200**.
- SHA256: **1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b**.
- Exact reused filesystem: **2345213952** bytes, SHA256 **665d3a34fd6a496554ba230a239d814f39b6d7f77a42613b3304b08ef0bec5f4**. No rebuilding/recompression/native package changes.
- Fresh independent full-file hashes verify original d960 ISO, v1 ISO, predecessor v2b ISO, original filesystem and actual-v3-extracted filesystem unchanged. Source recipe tracked HEAD remains `bd188be0fbf11b58d822dfebf20fe5743bacfbf6`; original clean recipe remains unchanged.

## Narrow implementation

The normal marked live-installer copied-provider function now calls a new root-owned0755 `/usr/lib/mi-founder-source-cache` initializer **before** its real copied-phase source verification. It authenticates the unchanged pinned SHA256SUMS (`f69399c455b729dc29369ea70a0d22a261909206f9ae20da22729b8969e09e27`) and all45 public source/policy/keyring files on media, then copies only those45 plus the manifest into private atomic staging under installer `/run`. It materializes content without preserving media metadata, verifies content again before promotion, and promotes to `/run/mi-founder-sources`.

Cache directories are physical root:root0700, files root:root0644/single-link/regular; symlinks, hardlinks, unowned/malformed/existing caches and additional cache inputs fail closed. The public bundle contains no credentials/auth.conf/private keys. The parent `/run` is a physical root:root0755 directory in the authentic installer initrd. Every subsequent helper invocation reauthenticates the manifest, all45 contents and cache ownership/type/inventory; the pin, not a writable cache/stamp, remains the trust anchor.

Live-provider, apt-setup and both finish guards use the RAM cache. Only the first initializer reads `/cdrom`; no fallback/remount/eject delay or phase-stamp shortcut exists. Actual provider order remains copied → base-apt → apt-setup → two final verifiers. The strict BusyBox-compatible empty top-source sentinel lifecycle is unchanged:05 leaves it;94zz verifies, removes only the owned0644/root:root/single-link/zero-byte regular sentinel, then verifies canonical absence before95umount.

Whole effective finish-hook inventory includes both embedded initrd hooks and all260 indexed archives.15cdrom-detect affects `/cdrom`;60cleanup affects target APT caches;95umount clears `/target/run`, not installer `/run`.94zz remains directly before95. All stock eject/account/APT/package behavior and hook bodies remain unchanged.

## Executed checks

All use the exact authenticated installer BusyBox SHA256 `c6ba3ec53d605b831068d4ec71954974bbb9da18f78b59e244a772bf3273dc90`, not an assumed GNU stat-capable environment.

- **58/58 original regressions**, with explicit fixture path mapping for the RAM cache.
- **8/8 transient-sentinel checks**, **5/5 early/late guard cases**, **4/4 construction checker cases**, **7/7 runtime shell syntax checks** (new initializer adds one).
- **17/17 cache checks plus5/5 supplemental checks**: valid initialization; media/manifest/content tamper; source/cache symlinks and hardlinks; existing valid/tampered/unowned caches; unowned/symlink parent; cache owner/mode/extra entry; missing cache; and injected post-copy corruption. Post-copy corruption returns80, removes owned staging and never promotes a cache.
- **2/2 actual stock finish-dispatcher sequences**, using authentic05/06user-setup/14remove-live-packages/15cdrom-detect/20final-message/60cleanup/94zz/95umount bodies. Device eject/unmount, interactive Continue, accounts and in-target/chroot calls are explicitly marked **UNIT boundaries**: no physical host media, account change or actual APT transaction. The15 boundary genuinely renames the complete fixture media tree away. Normal case passes Continue and late verification/removal, proves top absent and reaches the95 unmount sentinel. Intervening cache tamper returns10, leaves the sentinel, and prevents95. Target-policy hashes before/after show no unexpected writes beyond the already-approved empty-sentinel lifecycle.
- **7/7 exact-absolute-path chroot checks** execute the shipped initializer/helper/provider functions/apt-setup/guards unmodified, under authentic initrd runtime libraries and BusyBox, with `/run`, `/target` and `/cdrom` exactly as shipped. Missing cache fails without creating phase state; real copied function initializes/authenticates; repeated initialization refuses; real base provider creates sentinel; apt-setup advances normally; after genuinely renaming `/cdrom` away,05 and94zz pass and target before/after hashes are identical. Debconf is an explicit unit boundary. No real APT or installation is claimed.

## Packaging and ISO verification

- Distinct unsigned private derivatives: base-installer `1.226+mi20261105.4`, live-installer `58+mi20261105.4`, apt-setup-udeb `1:0.198+mi20261105.4`. Three packages require new identities because apt-setup's runtime bundle path also changes. Changed archives are not represented as original signed Debian bytes.
- Whole archive payload/control, ownership, mode and symlink comparison against v2b restricts changes to the source cache/helper/path updates and new versions. Library/marker and unrelated payloads remain identical.
- Exactly260 unique indexed udebs; all260 extracted together **again from the actual authored ISO**. Eight protected runtime paths have unique expected writers, pinned hashes and modes. The embedded initrd contains none of those protected paths, so cannot supply hidden stale variants.
- Explicit xorriso boot replay deletes all three superseded archives before mapping. Actual ISO namespace, full payload checksums, index identities/hashes, BIOS+UEFI El Torito structure and filesystem hash pass. Whole binary-tree delta is restricted to three source-provider derivatives, index/Release and checksums. Kernel/initrd/default menus/MI assets are unchanged.
- Source1774 package map/canonical45/amd64+i386 unchanged. Existing59-policy/desktop-lock acceptance is inherited through identical filesystem bytes, not presented as a new installed-target result.
- Source archive, runtime patch, derivatives, construction manifests, detailed executable fixture evidence and independent verification are retained here and in the cross-host essential-evidence mirror. `source-archive.json` pins the source archive.

## Explicit remaining gates and exclusions

**No VM, fresh case, installation retry, installed-disk boot, native package download/install, target source/trust/architecture/account repair, stock ejection change, broad APT wrapper, signing or publication occurred.** The previous failed case disk/VARS and credentials were neither read nor repaired/copied. No job remains active.

Real end-to-end installer completion (including final guard and95umount), installed boot/login/GNOME/apps and synchronous policy checks immediately before every target APT invocation remain **PENDING/UNVERIFIED**. The earlier five failed optional native requests remain unapproved and unapplied. GTK header, ACL, BIOS installation, hardware and Secure Boot gates remain separate and unverified. This ISO is a private repair candidate, not release/installation acceptance.

Two fixture setup issues were corrected before passing evidence: initial non-root SCP into the owned work directory was refused; the first exact-path chroot lacked merged-/usr loader aliases and failed to launch its shell. Authentic initrd `lib`/`lib64` aliases and loader bytes were then included; no product workaround or extra dependency was introduced.
