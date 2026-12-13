# Troubleshooting the experimental preview

Do not use a production disk for diagnosis. Read [current release status](KNOWN-ISSUES.md) before retrying. The maintainer reports earlier system/desktop issues resolved; no confirmed latest-image system/desktop defect is established by the reviewed evidence. The historical November VM desktop transition has not been retested on December 12 and remains Pending validation, not a current failure label.

| Symptom | Safe next action |
|---|---|
| Checksum differs | Stop; follow [verification](VERIFY-DOWNLOAD.md). |
| USB is not listed | Confirm writer completion and correct boot-menu selection; try another port. Record firmware mode. |
| Firmware rejects boot | Record Secure Boot state and exact message. Support is unverified; do not blindly weaken firmware settings. |
| Installed login freezes | Authentication may have succeeded; a frozen picture does not prove a wrong password. Record the exact image hash, environment, last responsive step and fresh logs. A new observation must be assessed independently of historical VM results. |
| A settings control is disabled | Check [MI Settings](MI-SETTINGS.md); it may be locked, unavailable or not implemented. |
| Wallpaper no longer mirrors to login/lock | Newer source retires automatic sync; ordinary desktop wallpaper selection is separate. |
| Update held back | Preserve the transaction output; do not force removals or switch to an unreviewed Debian Testing source. See [updates](UPDATES.md). |
| Hardware or game fails | Report the exact device/game, versions, image hash and test mode; do not claim universal support/failure. |

For a report, write down the last visible step and whether the mouse/keyboard
still responded. If the machine is unresponsive, protect other attached storage;
a forced power-off can lose unsaved data. Do not present a reboot as a fix.
Redact identifying information before attaching logs. [Community reporting](COMMUNITY.md)
explains what maintainers need. No one-command repair is established for a newly observed desktop transition problem; do not weaken authentication or package trust speculatively.
