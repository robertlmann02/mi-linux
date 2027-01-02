# Updates and security maintenance

## MI Linux 2027.1 Alpha 1 — Desktop and Server

Both editions use Debian 13 Stable (Trixie). On physical computers and VMs, install offline and restart without the ISO. Keep incoming connections blocked while you follow the [manual update guide](https://mi-linux.mannindustries.org/updates.html) on an isolated network with outbound access. Review changes, apply updates and restart before exposing services. **The Server ISO needs kernel and `sudo` security updates.**

Keep the package sources supplied with your edition. Do not mix Trixie and Forky or switch suites to migrate from Founder Preview. A direct upgrade has not been verified.

## Founder Preview (historical) — Debian Testing (Forky)

### Distinguish feature cadence from security work

Founder is intended to select a curated Debian Testing/Forky baseline roughly
six months behind routine feature inputs. Tester is an opt-in development channel;
quarterly candidate preparation is not a promise of quarterly accepted releases.

**Security vulnerabilities require expedited review outside the feature delay.**
Maintainers must assess affected versions, upstream patches, dependency/desktop
impact, signed publication and client installation. A planned exception is not
proof that backports or a separate emergency update channel exist.

Debian's [security FAQ](https://www.debian.org/security/faq#testing) explains
Testing's security limitations relative to Stable. Historical snapshots can lack
current fixes. A configured `forky-security` snapshot URL does not prove a useful
populated security archive or continuous coverage. Check actual signed metadata
and package versions. Do not use this preview for sensitive production work.

### What the source does not prove

The repository contains an Update Manager and unattended-upgrade configuration.
Configuration, signed server metadata, package presence and an installed client
upgrade are separate gates. No end-to-end automatic security delivery is claimed
here. The November 5 ISO did not become a fresh security build when published on
December 5; the December 12 offline refresh also retains that historical base. Its desktop corrections do not establish security remediation or signed update delivery. An ISO replacement, package publication and a source merge are separate events.

### Existing Founder test installations

Back up personal files independently before changes. Review the selected suite,
trusted key, package transaction and holds. Do not paste arbitrary source lists,
force dpkg dependencies, use unrestricted full-upgrade, or switch to an unreviewed Debian Testing source
as a workaround for a desktop problem. See [Founder status](KNOWN-ISSUES.md#founder) rather than treating historical observations as new failures.

The newer Update Manager source uses `--with-new-pkgs --no-remove upgrade` for
user-requested updates. An older running manager can require a first pass to
update itself, closing/reopening it, then another pass for new dependencies.
This is a transition design, not proof the signed public suite contains every
required package. See [MI Settings migration](MI-SETTINGS.md),
[mail-default migration](MAIL-DEFAULT-MIGRATION.md), and
[wallpaper retirement](WALLPAPER-SYNC-RETIREMENT.md).

### For Founder maintainers

Review [update server](UPDATE-SERVER.md), [quarterly policy](QUARTERLY-ROLLING-RELEASE.md)
and [release gates](RELEASE-CHECKLIST.md). Retain exact signed indexes, hashes,
versions, candidate transactions and real disposable-client results. Never
weaken signature verification or silently add current mirrors to recover missing
snapshot packages. Publish blocked security coverage plainly under [Security](../SECURITY.md).
