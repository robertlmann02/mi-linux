# Security policy

## MI Linux 2027.1 Alpha 1

Desktop and Server support [installation](https://mi-linux.mannindustries.org/install.html) on compatible physical computers and in virtual machines. Testing continues. Before moving a live workload, test applications, security updates and recovery on a separate system. Verify your backup and plan how to restore the previous setup.

Alpha 1 uses [manual updates](https://mi-linux.mannindustries.org/updates.html). Install offline, then allow outbound updates on an isolated network. Keep incoming connections blocked until you’ve updated and restarted. **The Server ISO needs kernel and `sudo` security updates.** Check regularly afterward. MI Linux checks repository signatures and package checksums. Stop and investigate any signature error.

We review Debian advisories against each edition’s packages and assess Mann Industries software separately. See the [release notes](https://mi-linux.mannindustries.org/release-notes.html) and [maintenance schedule](https://mi-linux.mannindustries.org/roadmap.html). Automatic updates and application protection are still in development.

## Founder Preview scope

The downloadable Founder Preview 2026-12-12 is experimental evaluation media,
not a production-supported system. Built and published December 12, 2026, it is
an offline refresh of the historical November 5 package baseline, not a fresh
security rebuild. The earlier November 5 image was published December 5, 2026;
its historical record is preserved. Publication and desktop corrections do not
make the retained baseline current. See the [Founder release record](docs/RELEASE-NOTES-2026-12-12.md).
No security support lifetime or response-time SLA is promised.

## Reporting a vulnerability

Use the repository's [private vulnerability reporting form](https://github.com/robertlmann02/mi-linux/security/advisories/new) for sensitive
reports. Private vulnerability reporting is enabled for this repository. If the
option is unavailable to you, open a minimal
[issue](https://github.com/robertlmann02/mi-linux/issues) asking for a private
contact route, without disclosing exploit details, secrets, or affected personal data.
Do not send passwords or private keys. A package metadata email address is not
proof of a monitored security inbox.

Include the edition, build, affected image SHA256 or source revision, component/version, impact,
reproduction steps safe for a disposable environment, and whether disclosure is
already public. Report upstream vulnerabilities to the upstream project through
its own security process as appropriate. Coordinate publication with maintainers;
no bounty or fixed acknowledgement/fix deadline is offered here.

## Founder Preview security updates versus feature updates

Routine feature selection is intended to use a curated, roughly six-month-delayed
Debian Testing/Forky baseline. **Known security problems need expedited review,
not a mandatory six-month wait.** Review should establish affected versions,
upstream fixes, compatibility, a signed candidate, and a tested client upgrade;
then publish the actual coverage or explain why remediation is blocked.
This is a maintenance policy and release requirement, not evidence that automated
backports, emergency channels, or complete vulnerability coverage already exist.

Debian's [security FAQ](https://www.debian.org/security/faq#testing) explains that
Testing does not receive the same timely security support as Stable. Historical
snapshots do not become secure because signatures verify. Non-free/vendor
components can have different coverage. Use a supported distribution for sensitive work.

## Founder Preview protection limits

The source selects firewall, unattended-upgrade, scanning and recovery components.
Their presence does not prove configured protection or successful updates. A
firewall is not a security audit; malware scanners are not safety guarantees;
Timeshift is not a substitute for independent backups. Secure Boot for the public
preview is unverified. See [known issues](docs/KNOWN-ISSUES.md),
[update limitations](docs/UPDATES.md), and the [release checklist](docs/RELEASE-CHECKLIST.md).
