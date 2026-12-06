# Mann Industries Linux (MI Linux)

<p align="center">
  <img src=".github/assets/mannindustries-logo.png" alt="MI Linux logo" width="420">
</p>

Mann Industries Linux, short name **MI Linux**, is a Debian Testing/Forky-based desktop operating system project from Mann Industries. The first public release is **MI Linux Forky Founder — Founder Preview**.

MI Linux is being created for people who want a polished, beginner-friendly Linux desktop without giving up modern hardware support, gaming-ready performance, privacy, or control over system updates. It is not just a theme pack. The goal is a real installable operating system with a live ISO, validated graphical installer, MI Linux update path, documentation, checksums, signatures, and a public build recipe.

> Website status: the MI Linux website is live at `https://mannindustries.org/mi-linux/`. A direct subdomain is also available at `https://mi-linux.mannindustries.org/`. The site is published with downloads, checksums, install guidance, known issues, and source links.


## Current public preview

**Founder Preview 2026-11-05 v3 — EXPERIMENTAL LIVE-USB preview**. Built **November 5, 2026**; released **December 5, 2026**.

> **Experimental live USB evaluation only. Not production-ready or installation-ready. The maintainer reports a successful physical live-USB boot; installation was NOT tested by the maintainer. VM installed-system login/desktop handoff freezes despite successful PAM authentication.**

Exact size: **3,011,379,200 bytes**. SHA256: `1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b`. This is a historical frozen baseline, not a fresh security update or APT rollout.

Read the [release notes](docs/RELEASE-NOTES-2026-11-05-v3.md), [known issues](docs/KNOWN-ISSUES.md) and [live USB guide](docs/INSTALL.md) before downloading. Passed installed UEFI boot and account audits are separate from failed installed-desktop acceptance. Secure Boot and MI Settings/Evolution GUI acceptance remain unverified. Old tour screenshots are not captures of this build.

**Source availability:** The public repository contains project source, but is not yet the complete corresponding source for this exact ISO. The build recipe revision is bd188be0fbf11b58d822dfebf20fe5743bacfbf6, which is not present in public main. Frozen source-policy/live-build adapters, account/schema guards, installer integration and v3 installer-source-cache derivatives are not fully published. Do not treat a checkout of main or a GitHub source archive as a reproducible recipe for this ISO. A reviewed corresponding-source export remains outstanding; private build logs and workspaces are not published.

## Who is this for?

MI Linux is for new and everyday Linux users who want a desktop that feels familiar immediately, but is still built on a real Debian base. It is meant for people moving from Windows or macOS, gamers who need good hardware and graphics support, and users who want a clean desktop that does not require online accounts, telemetry, or confusing app-store decisions before they can start working.

It is also for users who like Debian but want a more complete desktop experience from the first boot: GNOME already shaped into a practical taskbar/menu layout, common apps selected, firmware included, updates managed clearly, and rollback/security tools visible without making the system feel heavy or corporate.

## Why this OS was created

MI Linux was created because many Linux choices force users to pick between extremes:

- very stable but older packages;
- very current but too risky for normal users;
- polished desktops that hide too much control;
- powerful systems that expect new users to know too much up front;
- app ecosystems that push users toward unwanted defaults.

MI Linux is designed to sit in the middle: more current than Debian Stable, calmer than raw Debian Testing, polished enough for beginners, and transparent enough for advanced users. The Founder Preview is the first step toward a Mann Industries desktop OS that can be downloaded, verified, booted, installed, updated, and improved in the open.

## Design goals (not acceptance claims for this preview)

- **Curated Debian Testing/Forky base:** MI Linux tracks Debian Testing/Forky through a controlled, roughly 6-month delayed update model instead of sending normal users directly into raw Testing updates.
- **MI Linux update channel:** systems use MI Linux apt suites such as `forky-founder` and `forky-tester`, with a dedicated archive signing key and a custom Update Manager planned around the delayed-update policy.
- **Polished GNOME desktop:** GNOME is configured around a familiar bottom taskbar, MI Linux menu identity, AppIndicator support, Blur my Shell, User Themes, ArcMenu, and Dash to Panel.
- **Beginner-friendly installer goal:** this preview has a stock Debian-branded graphical installer; installation readiness is not established.
- **Gaming ready:** i386 multiarch, Vulkan support, GameMode, MangoHud, controller support, and Proton-management support are part of the plan while Steam stays optional.
- **Waydroid-ready direction:** MI Linux targets a latest stable Secure Boot-supported kernel with Waydroid, Android binder IPC, and binderfs support.
- **Secure Boot goal:** support on compatible UEFI systems remains unverified for this image.
- **Debian packages plus Flatpak:** app discovery uses Debian packages, Flatpak/Flathub, and GNOME Software by default.
- **Privacy-first defaults:** no telemetry, no analytics, no automatic usage reporting, no required online account, and user-initiated bug reporting.
- **Mann Industries security baseline:** UFW firewall defaults, unattended security updates, Timeshift, ClamAV, rkhunter, chkrootkit, and low-impact scheduled background scans are included in the design.
- **Real release artifacts:** ISO downloads will include SHA256, SHA512, and GPG signature verification.

## Longer-term release goals (not verified features of this image)

- Debian live-build based ISO
- Live desktop with a validated graphical installer
- Debian Testing/Forky base with a curated 6-month delayed update model
- Live MI Linux apt repository at `https://apt.mannindustries.org`
- Release-specific apt suites: `forky-founder` and `forky-tester`
- Dedicated archive signing key/keyring package
- Custom MI Linux Update Manager
- MI Linux Welcome app
- Flatpak/Flathub enabled
- GNOME Software included for apps
- Firefox default browser
- ONLYOFFICE default office suite
- Evolution mail, Rhythmbox music, VLC media playback
- Timeshift/System Restore support
- UFW, ClamAV, rkhunter, chkrootkit, and unattended security updates
- Secure Boot, UEFI, and Legacy BIOS support
- Checksums and GPG signatures for ISO releases

## Recent fixes and why they matter

### Evolution mail default

The current recipe and `mi-linux-default-settings` 0.1.0-18 use Evolution for
mail and EML files, replacing Geary's dependency and pinned launcher. This recipe choice does not prove GUI acceptance in the experimental preview; see
[mail-default migration](docs/MAIL-DEFAULT-MIGRATION.md).

### Initial MI Settings integration

The next source build and package update include **MI Settings 0.1.0-1**, an
initial GTK4 settings app, not a complete GNOME Settings replacement. Allowed
appearance, background, taskbar and output-volume controls are joined by read-only
system status. Existing desktop policy locks are preserved. Network editing,
Bluetooth pairing, display changes, account administration, update/driver installs,
recovery and restart scheduling are **not implemented** in this app.

`mi-linux-default-settings` 0.1.0-17 depends on MI Settings so existing systems can
receive it when that upgrade and its dependency are published together. Both MI
Settings and GNOME Settings remain pinned. This source change is not evidence that
the public apt repository or downloadable ISO has already been updated. See
`docs/MI-SETTINGS.md` for scope, build instructions and release checks.

The current source includes fixes from installed-system testing that are intended for future builds and package updates:

- **Lock screen follows the desktop wallpaper:** MI Linux now installs a wallpaper sync helper and user service. When a user changes the desktop wallpaper, the lock screen is updated to match instead of staying on an older image.
- **Login screen follows the same wallpaper:** GDM receives matching dconf defaults, a readable synced wallpaper copy, and a GNOME Shell theme override. This prevents the login screen from falling back to a plain grey background on GNOME Shell 50.
- **Update Manager uses plain language:** the GTK Update Manager now reports results such as “Updates were installed successfully” or “Your system is up to date” instead of showing technical exit codes.
- **Update Manager handles common apt conflicts:** update installation now stops the background PackageKit updater when needed, waits for apt locks, uses noninteractive config handling, and keeps existing config choices unless the package can safely use its default.
- **Package metadata was tightened:** the affected MI Linux packages now declare the runtime tools they actually use, so fresh installs and package updates have the required components available.
- **Boot and shutdown image fills the screen:** the Plymouth boot/shutdown theme now scales the MI Linux splash art to the active display size instead of centering it at its original pixel dimensions. This keeps the startup and shutdown screens from looking like a small image on high-resolution displays.
- **Stable GNOME desktop policy:** MI Linux now documents the Zorin-style approach for keeping the familiar bottom-taskbar desktop stable: package the GNOME Shell extensions, ship system dconf defaults, lock critical taskbar/menu keys, and verify GNOME Shell extension compatibility before promoting desktop updates. See `docs/STABLE-GNOME-DESKTOP.md`.

These changes were added because a beginner-friendly desktop should make update, wallpaper, and taskbar/menu behavior predictable without requiring users to understand Linux service names, apt locks, dconf databases, or GNOME Shell extension internals.

## Website and downloads

The primary download is served by the MI Linux website. Verification details and limitations are in the [release notes](https://mi-linux.mannindustries.org/release-notes.html).

- GitHub prerelease: `https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105`
- Website: `https://mi-linux.mannindustries.org/`
- ISO: `https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso`
- SHA256: `https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sha256`
- SHA512: `https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sha512`
- ISO signature (when published): `https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sig`
- Signed SHA256 (when published): `https://mi-linux.mannindustries.org/downloads/founder-preview/mi-linux-forky-founder-amd64.iso.sha256.asc`
- October 4 historical ISO: `https://mi-linux.mannindustries.org/downloads/archive/2026-10-04/mi-linux-forky-founder-amd64.iso`

## Support MI Linux

If MI Linux helped you, you can support development, hosting, download bandwidth, test hardware, and future builds here:

```text
https://buymeacoffee.com/robertlmann02
```

MI Linux may add tasteful sponsor placements later, but the download path should stay clean and trustworthy. Good fits are Linux hardware, open-source tooling, privacy, developer, hosting, and gaming-related sponsors. Avoid popups, autoplay/video ads, deceptive buttons, or generic ads beside ISO downloads.

## Search indexing

Site-side search indexing files are published at:

```text
https://mi-linux.mannindustries.org/robots.txt
https://mi-linux.mannindustries.org/sitemap.xml
```

Google Search Console still requires manual account verification. The checklist is in `docs/GOOGLE-SEARCH-CONSOLE.md`.

## Create a bootable USB from GitHub

Users can create a bootable USB from the GitHub release page:

1. Open the Founder Preview release: `https://github.com/robertlmann02/mi-linux/releases/tag/v0.1.0-founder-preview-20261105`.
2. Download the MI Linux ISO using the primary website ISO link in the release notes.
3. Download the matching `.sha256` and `.sha512` files from the release assets or public download links.
4. Download the GPG signature when it is provided.
5. Verify the ISO checksums/signature.
6. Write the ISO to a USB drive:
   - PC/Windows users: use Rufus or balenaEtcher.
   - Mac users: use balenaEtcher, or the macOS Terminal `diskutil`/`dd` method in the full guide.
   - Linux users: use GNOME Disks, Ventoy, or the included `scripts/write-usb.sh` helper.
7. Boot the computer from the USB and choose the **live session only**. Do not install this experimental preview on a working system.

Full step-by-step instructions for PC, Mac, and Linux users are in:

```text
docs/CREATE-BOOTABLE-USB.md
```

Linux users can also clone this repository and use the included checked writer:

```bash
git clone https://github.com/robertlmann02/mi-linux.git
cd mi-linux
lsblk -o NAME,PATH,SIZE,MODEL,VENDOR,TRAN,RM,RO,TYPE,MOUNTPOINTS,FSTYPE,LABEL
OVERWRITE=YES sudo -E ./scripts/write-usb.sh /path/to/mi-linux-forky-founder-amd64.iso /dev/sdX
```

Use the whole USB disk, such as `/dev/sdb`, not a partition such as `/dev/sdb1`. The helper refuses non-removable targets and verifies that the USB matches the ISO after writing.

## Plans going forward

The roadmap for MI Linux includes:

1. **Founder Preview ISO testing** — boot the live ISO, verify the desktop, test installation, confirm update behavior, and document known issues.
2. **Public website launch** — live at `https://mannindustries.org/mi-linux/` with install guidance, release links, checksums, known issues, and source links.
3. **MI Linux apt repository** — live at `https://apt.mannindustries.org` with signed `forky-founder` and `forky-tester` suites.
4. **Custom Update Manager** — ship a GTK/GNOME MI Linux Update Manager that shows channel status, applies the 6-month delay policy, handles non-security update prompts, and recommends Timeshift snapshots before larger updates.
5. **Welcome app and Recommended Apps** — provide a clear first-run experience with optional browsers, gaming apps, Windows-app tools, creative tools, developer tools, NVIDIA driver setup, and Waydroid choices.
6. **Secure Boot and Waydroid validation** — verify the selected kernel, Secure Boot path, binder/binderfs support, and Waydroid install experience on real hardware.
7. **Quarterly releases** — publish updated ISOs quarterly after testing and documenting changes.
8. **Community feedback** — use GitHub Issues for first-release bug reports and improve hardware notes after real users report results.

## Repository layout

- `auto/` — live-build helper scripts
- `config/` — live-build configuration, package lists, hooks, includes
- `packages/` — MI Linux `.deb` package source skeletons
- `src/mi-linux-update-manager/` — GTK/GNOME Update Manager
- `src/mi-linux-welcome/` — GTK/GNOME Welcome app
- `src/mi-desktop-settings/` — initial MI Settings app, respecting existing policy
- `src/mi-desktop-policy/` — proposal-only policy model; not installed or integrated
- `apt-repo/` — apt repository policy and publishing notes
- `docs/` — user and release documentation
- `docs/CREATE-BOOTABLE-USB.md` — GitHub download and bootable USB instructions
- `docs/STABLE-GNOME-DESKTOP.md` — stable GNOME taskbar/menu policy and verification checklist
- `docs/UPDATE-SERVER.md` — MI Linux apt repository/update server instructions
- `website/` — static website content for `mannindustries.org/mi-linux`

## Licensing

- Build scripts: GPLv3
- Documentation: CC BY-SA 4.0
- MI Linux/Mann Industries names, logos, wallpapers, boot art, and visual branding: All Rights Reserved / Mann Industries-owned
- Unofficial remixes are allowed only if MI Linux/Mann Industries branding is removed and the remix is not presented as an official MI Linux build.
