# Architecture and evidence boundaries

MI Linux 2027.1 Alpha 1 Desktop and Server share a Debian 13 Stable (Trixie) amd64 base. Desktop adds GNOME; Server uses a text login. See the [2027.1 source overview](../next/README.md).

## Historical Founder Preview — Debian Testing (Forky)

Founder Preview is an amd64 live-build project with GNOME desktop defaults
and separately packaged project applications. This map describes source structure,
not verified contents of every historical image.

```text
auto/ + config/ + local packages -> candidate ISO -> image acceptance -> publication
src/ + packages/ -> project .deb -> signed suite -> disposable client test -> rollout
source-snapshots/ -> historical exported evidence (not current build inputs)
```

| Area | Responsibility |
|---|---|
| `auto/`, `config/` | live-build setup, package lists, includes and hooks |
| `packages/` | Debian packaging, defaults, identity, policy and assets |
| `src/mi-linux-welcome/` | Welcome and optional-app discovery source |
| `src/mi-linux-update-manager/` | User-facing update flow |
| `src/mi-desktop-settings/` | Initial settings app; GNOME Settings remains a fallback |
| `src/mi-desktop-policy/` | Experimental **proposal-only** model; not installed/integrated as a daemon |
| `apt-repo/`, `scripts/` | Repository and release helper inputs |
| `tests/` | Source, policy and package integration regression checks |
| `website/` | Static publication content, separate from image payload |

System defaults and locks constrain which desktop controls can be changed.
An app must respect effective backend writability, not assume every visible
control is actionable. [MI Settings](MI-SETTINGS.md) describes supported operations.
Wallpaper synchronization is retired in newer defaults source; it must not be
reintroduced as an undocumented side effect. See [retirement](WALLPAPER-SYNC-RETIREMENT.md).

Current recipe, package binary, served APT repository, historical ISO and installed
machine are distinct states. Inspect the exact target for each claim. In particular,
source/history alone does not establish the exact image payload. The
[December 11 image audit](IMAGE-AUDIT-2026-12-11.md) confirms both a boot-menu
Debian-based graphical installer with three MI-modified components and a separate
Calamares desktop path. Calamares is present but unverified. A [physical reference installation](BARE-METAL-VALIDATION.md) is observed working; its exact installer path is not established.
See [Building](BUILDING.md), [Testing](TESTING.md), and
[historical source coverage](CORRESPONDING-SOURCE-2026-11-05-v3.md).
