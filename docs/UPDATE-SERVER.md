# Founder Preview update-server reference

Do not add Founder or Tester sources to 2027.1 Desktop or Server. Follow the [manual update guidance](UPDATES.md) for those editions.

The project repository endpoint is `https://apt.mannindustries.org`.
A reachable server is not proof of a successful authenticated client update,
complete package coverage or security delivery. Treat this as a maintainer
reference, not instructions to convert an arbitrary Debian machine into MI Linux.

## Suite and trust model

- `forky-founder`: intended default curated user channel.
- `forky-tester`: opt-in development/testing channel, not a stability promise.
- Installed project source definitions use a dedicated archive keyring and an
  explicit `Signed-By` reference. Preserve the established verified key identity.

A project source stanza has this shape (reference only):

```text
Types: deb
URIs: https://apt.mannindustries.org
Suites: forky-founder
Components: main
Signed-By: /usr/share/keyrings/mi-linux-archive-keyring.gpg
```

Do not import a newly downloaded key blindly or copy a source stanza into a
working system to repair this preview. Verify the full fingerprint through a
trusted independent project source. No fingerprint is invented here.

## Publication and client verification

Review `scripts/publish-apt-repo.sh` before use, including its existing-key fingerprint preflight. The current source fails
closed if the established signing key is missing and does not generate new trust. Preserve existing suite contents and never replace a published filename
with different bytes. Build locally, inspect binary metadata/payload, then publish
only reviewed compatible inputs using the existing signing key.

Verify signed Release/InRelease metadata, architecture/suite indexes, package
hashes and downloads independently. On a disposable client verify actual package
selection, holds, no unintended core removals, successful installation and GUI
behavior. A metadata HTTP 200, package source change or mocked test is not that
end-to-end result. Do not enumerate “currently published versions” from source.

Debian base snapshots and the MI-only repository serve different roles. Neither
implies whole-Debian mirroring or automatic coverage of every vulnerability.
See [Updates](UPDATES.md), [Security](../SECURITY.md), [MI Settings transition](MI-SETTINGS.md)
and [release gates](RELEASE-CHECKLIST.md).