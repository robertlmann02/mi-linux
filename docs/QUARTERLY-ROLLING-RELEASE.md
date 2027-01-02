# Founder Preview curated quarterly update policy

This Forky policy does not apply to 2027.1 Desktop or Server. See [updates](UPDATES.md) for the Trixie editions.

This is the intended cadence and source-tool model, not a report of successful
scheduled delivery. Accepted releases still require testing and approval.

## Channels and dates

`forky-founder` is intended to select a Debian Testing/Forky baseline roughly six
months before a quarterly target; `forky-tester` uses the quarter's newer target
for testing. Quarter target months are January, April, July and October. A date
computed by a helper is not evidence a package set was published.

For example, a January 1, 2027 planning target pairs an approximately July 1,
2026 Founder input with a January 1, 2027 Tester input. This is an illustration,
not an announcement of a future release or guaranteed archive availability.

## Feature delay is not a security delay policy

Known vulnerabilities need expedited security review separately from routine
feature selection. Determine affected versions, a compatible fix, signed
publication and successful client delivery. Do not promise this machinery already
exists end-to-end. [Updates](UPDATES.md) and [Security](../SECURITY.md) explain
Debian Testing's limits; snapshot signatures do not establish freshness.

## Snapshot and trust constraints

Review effective bootstrap, chroot, binary and installed-system sources, not just
a date in a plan. Historical snapshot metadata may need explicit expiry handling;
that is not permission to disable signatures or add live mirrors. A named
`forky-security` snapshot source alone does not prove populated/current security coverage.

The intended kernel must pass the exact advertised boot-chain, hardware and
Waydroid requirements. Do not equate `linux-image-amd64`, boot files, binder
configuration or the phrase “latest stable” with tested Secure Boot/runtime support.

Automation should retain computed inputs, signed index identities, selected
versions, candidate transactions, hashes and blockers. Stop rather than silently
change the baseline or erase existing public artifacts. See [candidate automation](QUARTERLY-ISO-REBUILD.md)
and [release gates](RELEASE-CHECKLIST.md).
