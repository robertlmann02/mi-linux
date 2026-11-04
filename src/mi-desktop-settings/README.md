# MI Settings — initial vertical slice

Run `./src/mi-desktop-settings/mi-desktop-settings` from the repository root.
`--diagnose` emits real local JSON without importing GI or requiring a display.
Review diagnostics before sharing: they include local account and device data.
`--smoke-test` constructs every category, collects local read-only observations,
prints a JSON result and exits. All mutation gates reject smoke mode. Use an
external timeout as well, e.g. `timeout 50s ... --smoke-test`.

Native controls: color scheme and installed GTK theme, separate light/dark
background images and fit, Dash to Panel size/position (supported scalar schema
versions), default output volume via wpctl or pactl. Each Gio.Settings write
rechecks is_writable and schema range; locked controls remain disabled and
explain MI policy. No locks are modified and no sudo/pkexec is used. External
setting changes refresh the current-value label, not a user's unsubmitted input.
Press Apply explicitly to submit. GTK4/libadwaita may ignore the legacy GTK theme.

Network, Bluetooth, Mutter displays, current account, cached apt upgrades,
PCI drivers, recovery tools/filesystems and OS information stay inside this app.
Unavailable commands/services report errors rather than inventing observations.
Status runs in a worker thread. Refresh does not refresh apt indexes or contact
repositories. Bluetooth currently reports rfkill state, not paired devices.
Updates, drivers, accounts, display-mode changes and recovery/reset actions are
explicitly disabled pending real integrated implementations and safety design.
No alternate settings applications or privileged package managers are launched.
Tool availability is NOT evidence of valid recovery points. Automatic-security
config/service observations do not prove successful security update delivery.

## Tests and package

`python3 -m unittest discover -s tests -p 'test_mi_settings*.py' -v`
`python3 -m compileall -q src/mi-desktop-settings tests`
`cd packages/mi-desktop-settings && dpkg-buildpackage -us -uc -b`

The package follows this repository's sibling-source convention: build from the
complete checkout, not an isolated Debian source tarball. The package itself does
not install a dconf override or change existing policy. Repository integration adds
it to the ISO and makes default-settings 0.1.0-17 depend on it, with an additional
pinned launcher. GNOME Settings remains available as the full-service fallback.
See `docs/MI-SETTINGS.md` for supported features and release verification limits.
GUI execution requires GTK4 introspection; a host without it can still run all
core tests/diagnostics. A successful CLI test is not a successful GTK smoke test.
