# Troubleshooting MI Linux

Do not use a production disk for diagnosis. Check the edition, build and [known issues](KNOWN-ISSUES.md) before retrying.

**2027.1 Alpha 1 Desktop and Server (Debian 13 Stable, Trixie)** support compatible physical computers and VMs with 64-bit Intel or AMD processors and UEFI. Check the [installation guide](https://mi-linux.mannindustries.org/install.html). If Server shows no graphical login, use the documented serial console at 115200 baud. A text login is expected and an SSH server is not installed by default. Keep services isolated until [manual updates](UPDATES.md) and a restart are complete.

**Historical Founder Preview (Debian Testing, Forky):** use the [Founder installation guide](INSTALL.md#founder). The maintainer reports earlier system/desktop issues resolved; no confirmed December 12 system/desktop defect was established by the reviewed evidence. The November VM desktop transition has not been retested on the December 12 image and remains [pending validation](KNOWN-ISSUES.md#founder), not an Alpha 1 failure.

| Symptom | Safe next action |
|---|---|
| Signature or checksum fails | Stop; follow verification for [Alpha 1](https://mi-linux.mannindustries.org/download.html#alpha-verify) or [Founder Preview](VERIFY-DOWNLOAD.md#founder). |
| USB is not listed | Confirm writer completion and correct boot-menu selection; try another port. Record firmware mode. |
| Firmware rejects boot | Record Secure Boot state and exact message. Support is unverified; do not blindly weaken firmware settings. |
| Installed login freezes | Authentication may have succeeded; a frozen picture does not prove a wrong password. Record the exact image hash, environment, last responsive step and fresh logs. A new observation must be assessed independently of historical VM results. |
| Founder: a settings control is disabled | Check [MI Settings](MI-SETTINGS.md); it may be locked, unavailable or not implemented. |
| Founder: wallpaper no longer mirrors to login/lock | The December 12 refresh retired automatic sync; ordinary desktop wallpaper selection is separate. |
| Update held back | Preserve the transaction output; do not force removals or switch to an unreviewed Debian Testing source. See [updates](UPDATES.md). |
| Hardware or game fails | Report the exact device/game, versions, image hash and test mode; do not claim universal support/failure. |

For a report, write down the last visible step and whether the mouse/keyboard
still responded. If the machine is unresponsive, protect other attached storage;
a forced power-off can lose unsaved data. Do not present a reboot as a fix.
Redact identifying information before attaching logs. [Community reporting](COMMUNITY.md)
explains what maintainers need. No one-command repair is established for a newly observed desktop transition problem; do not weaken authentication or package trust speculatively.
