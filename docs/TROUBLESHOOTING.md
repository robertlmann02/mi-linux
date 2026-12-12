# Troubleshooting the experimental preview

Do not use a production disk for diagnosis. Read [known issues](KNOWN-ISSUES.md)
before retrying; a desktop freeze is known in the tested VM configuration, while a physical reference installation is observed working.

| Symptom | Safe next action |
|---|---|
| Checksum differs | Stop; follow [verification](VERIFY-DOWNLOAD.md). |
| USB is not listed | Confirm writer completion and correct boot-menu selection; try another port. Record firmware mode. |
| Firmware rejects boot | Record Secure Boot state and exact message. Support is unverified; do not blindly weaken firmware settings. |
| Installed login freezes | Authentication may have succeeded. Do not diagnose a wrong password from a frozen picture. The tested VM configuration failed desktop acceptance; report your environment rather than assuming all physical installations fail. |
| A settings control is disabled | Check [MI Settings](MI-SETTINGS.md); it may be locked, unavailable or not implemented. |
| Wallpaper no longer mirrors to login/lock | Newer source retires automatic sync; ordinary desktop wallpaper selection is separate. |
| Update held back | Preserve the transaction output; do not force removals or switch to an unreviewed Debian Testing source. See [updates](UPDATES.md). |
| Hardware or game fails | Report the exact device/game, versions, image hash and test mode; do not claim universal support/failure. |

For a report, write down the last visible step and whether the mouse/keyboard
still responded. If the machine is unresponsive, protect other attached storage;
a forced power-off can lose unsaved data. Do not present a reboot as a fix.
Redact identifying information before attaching logs. [Community reporting](COMMUNITY.md)
explains what maintainers need. There is no verified one-command repair for the VM-specific desktop blocker.
