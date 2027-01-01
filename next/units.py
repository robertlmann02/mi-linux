"""Render and verify user units without installing them."""

import argparse
import re
from pathlib import Path
from subprocess import run


TIMES = {
    "advisory": "*-*-* 05,11,17,23:00:00 UTC",
    "daily": "*-*-* 01:15:00 America/New_York",
    "weekly": "Sun *-*-* 03:00:00 America/New_York",
    "monthly": "*-*-01 04:00:00 America/New_York",
    "quarterly": "*-01,04,07,10-01 05:00:00 America/New_York",
}


def unit_path(value):
    """Accept single systemd arguments, allowing only the home specifier."""
    if not re.fullmatch(r"(?:%h)?(?:/[a-zA-Z0-9._+-]+)+", value) or any(
        part in (".", "..") for part in value.split("/")
    ):
        raise argparse.ArgumentTypeError("expected a simple absolute or %h/ path")
    return value


def render(workdir, alert_script=None):
    workdir = unit_path(workdir)
    hook = ""
    if alert_script is not None:
        hook = f"ExecStopPost=/usr/bin/python3 -I {unit_path(alert_script)} %i\n"
    units = {
        "mi-next@.service": f"""[Unit]
Description=MI Linux distribution review %i (no deployment)
[Service]
Type=oneshot
WorkingDirectory={workdir}
ExecStart=/usr/bin/python3 -I {workdir}/ops.py %i
{hook}UMask=0077
NoNewPrivileges=yes
TimeoutStartSec=25min
Nice=15
MemoryMax=1800M
Environment=LANG=C PATH=/usr/bin:/bin
StandardOutput=null
StandardError=journal
"""
    }
    for name, calendar in TIMES.items():
        units[f"mi-next-{name}.timer"] = f"""[Unit]
Description=MI Linux {name} review
[Timer]
OnCalendar={calendar}
Unit=mi-next@{name}.service
Persistent=true
AccuracySec=1s
[Install]
WantedBy=timers.target
"""
    return units


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("generated-units"))
    parser.add_argument(
        "--workdir", default="%h/mi-linux/next", help="directory containing ops.py"
    )
    parser.add_argument(
        "--alert-script",
        help="optional Python post-stop hook; receives mode and must inspect SERVICE_RESULT",
    )
    args = parser.parse_args()
    try:
        units = render(args.workdir, args.alert_script)
    except argparse.ArgumentTypeError as error:
        parser.error(str(error))
    root = args.output
    root.mkdir(exist_ok=True)
    missing = []
    for name, text in units.items():
        path = root / name
        if path.is_symlink() or (
            path.exists() and (not path.is_file() or path.read_bytes() != text.encode())
        ):
            parser.error(f"refusing conflicting unit: {path}")
        if not path.exists():
            missing.append(path)
    for path in missing:
        with path.open("x", encoding="utf-8") as stream:
            stream.write(units[path.name])
    paths = [str(root.absolute() / name) for name in units]
    run(["systemd-analyze", "--user", "verify", *paths], check=True)


if __name__ == "__main__":
    main()
