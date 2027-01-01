from pathlib import Path
from subprocess import run

root = Path("generated-units")
root.mkdir(exist_ok=True)
times = {
    "advisory": "*-*-* 05,11,17,23:00:00 UTC",
    "daily": "*-*-* 01:15:00 America/New_York",
    "weekly": "Sun *-*-* 03:00:00 America/New_York",
    "monthly": "*-*-01 04:00:00 America/New_York",
    "quarterly": "*-01,04,07,10-01 05:00:00 America/New_York",
}
units = {
    "mi-next@.service": """[Unit]
Description=MI Linux distribution review %i (no deployment)
[Service]
Type=oneshot
WorkingDirectory=%h/mi-linux/next
ExecStart=/usr/bin/python3 -I %h/mi-linux/next/ops.py %i
UMask=0077
NoNewPrivileges=yes
TimeoutStartSec=25min
Nice=15
MemoryMax=1800M
Environment=LANG=C PATH=/usr/bin:/bin
StandardOutput=null
StandardError=journal
"""
}
for name, t in times.items():
    units["mi-next-" + name + ".timer"] = f"""[Unit]
Description=MI Linux {name} review
[Timer]
OnCalendar={t}
Unit=mi-next@{name}.service
Persistent=true
AccuracySec=1s
[Install]
WantedBy=timers.target
"""
for k, v in units.items():
    path = root / k
    if path.exists():
        assert path.read_text() == v
    else:
        path.open("x").write(v)
run(
    ["systemd-analyze", "--user", "verify", *[str(root / k) for k in units]], check=True
)
