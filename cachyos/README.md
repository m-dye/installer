# CachyOS: setup-cachyos.fish

Run it once after a desktop-less CachyOS install, from a text console, as your normal user (not root). It asks which desktop you want (and, for KDE Plasma, whether you want Kontact or Merkuro for mail, calendar and contacts), then goes through each step with a `[Y/n/q]` prompt — Enter runs the step, `n` skips it, `q` quits.

```fish
git clone https://github.com/m-dye/installer
fish installer/cachyos/setup-cachyos.fish
```

The repo is private, so `git clone` will ask you to sign in to GitHub (use a personal access token as the password).

## What it does

1. **Snapshot** — a read-only Btrfs snapshot called *blank cachyos*, taken once and never cleaned up automatically (Snapper, or plain Btrfs if Snapper isn't set up).
2. **Clear old configs** — lists what's in `~/.config`, `~/.local/share`, `~/.local/state` and `~/.cache`, then deletes it only if you say yes (defaults to No). Always kept: fish, 1Password, Firefox (`~/.config/mozilla`), Steam, `~/.local/share/icons`, and anything named *claude*. Nothing outside those four folders is touched.
3. **Remove unneeded packages** — CachyOS extras (including `cachyos-kde-settings` and COSMIC's first-run wizard, `cosmic-initial-setup`), plus the apps of the two desktops you didn't pick. On Plasma, also whichever PIM suite you didn't pick (Kontact with KMail, KOrganizer and KAddressBook, or Merkuro). `kdepim-addons` stays either way: besides Kontact's plugins, it shows your calendar events in the panel clock's calendar. A few optional ones are asked about one at a time.
4. **Install packages** — shared ones (codecs, fonts, LibreOffice, Inkscape, Firefox, Steam, Proton-CachyOS…) plus the chosen desktop's own apps, each sticking to its own toolkit. Names missing from the repos are skipped and listed instead of stopping the install.
5. **AUR packages** — 1Password, YouTube Music, Claude, Garamontio, Google Sans Flex, Geist (sans, mono, serif and Geist Mono Nerd Font), and per-desktop extras (on Plasma, including the Colloid icon theme and cursors, each falling back to its `-git` package). On GNOME, also system-wide Flatpaks: Sticky Notes and GTasks from Flathub, and Hylki from its developer's repo.
6. **Login screen** — GDM, cosmic-greeter or Plasma Login Manager; the others are disabled. On COSMIC it also creates the greeter's missing PAM file.
7. **Password, then fingerprint** — password at login (unlocks the keyring / KWallet); fingerprint for the lock screen, `sudo` and polkit.
8. **Desktop extras**
   - All desktops: `QT_NO_SYNTHESIZED_BOLD=1` in `/etc/environment.d/qt-fonts.conf` (system-wide, so the login screen gets it too), because Qt fakes extra bold on top of variable fonts' real bold (it judges their weight from the Regular default), which smears bold text in Qt apps
   - GNOME and Plasma: Arch Update's launcher with the CachyOS icon (a copy in `~/.local/share/applications`; skipped on COSMIC, which lists such copies alongside the originals instead of replacing them)
   - GNOME: MoreWaita (Papirus optional, with the Papirus annex from `shared/install-papirus-annex.sh`), GNOME settings and shortcuts (fonts: Google Sans Flex 11 for interface and documents, GoogleSansCode Nerd Font 11 for monospace), extensions from extensions.gnome.org (see below), MoreWaita folder icons recolored for Accent Icons (via `shared/recolor-morewaita.sh`), custom launchers and icons from `shared/gnome/applications` and `shared/gnome/icons` (Ptyxis shown as "Terminal" with Fedora's launcher and icons, plus symbolic icons for 1Password, Firefox, Steam, YouTube Music, Pinta, Shelly and cachy-update, with aliases for the other names those apps ask for), MoreWaita's YouTube Music icon under the name the desktop app asks for (`youtube-music-desktop-app`, a link to MoreWaita's own, or `shared/gnome/fallback-icons/youtube-music.svg` if that's missing), Nautilus "Open in Terminal" via nautilus-open-any-terminal, addresses in Calendar and Contacts opening in Google Maps in the browser (via `shared/maps-to-google.sh`), hidden utility launchers.
   - Plasma: custom Breeze icons from `resources/icons` (see below), local Colloid fixes from `shared/plasma/colloid` (see the main README), the less opaque Breeze and true-black Breeze Dark Plasma styles, plus Breeze Curved (a variant with rounder corners), from `shared/plasma`, Klassy window decorations with the Breeze II preset (`shared/plasma/klassy/`), Better Blur DX switched on in place of Plasma's own Blur, with tuned glass settings (light blur, a little refraction) and its blur cache refreshed every 8 ms to keep up with 120 Hz (`BlurCacheRateLimit=8`; the 33 ms default since version 2.6.0 makes things moving behind blurred panels jerky), Ctrl+Shift+Space for 1Password Quick Access (1Password's own offer to add it doesn't work on KDE), task switchers set up (Aqua Medium Icons, a macOS-style KWin window switcher, as both the Main and Alternative layout; Main shows the current virtual desktop and Alternative all desktops, both without "Show selected window"; Alt+Tab, Alt+Shift+Tab, Alt+` and Alt+~ for Main only, and the same with Meta for Alternative; from [adhec/aquamediumicons](https://github.com/adhec/aquamediumicons); its `code/` folder is renamed to `contents/` and the package folder to `AquaMediumIcons`, its Id in `metadata.json`, so KDE can install it), Wallpaper Sync built from source ([luisbocanegra/plasma-wallpaper-sync](https://github.com/luisbocanegra/plasma-wallpaper-sync); it puts the desktop wallpaper on every monitor, the lock screen and the Plasma Login Manager screen, which only shows Plasma's own Image and Slideshow wallpaper types; add the widget to the desktop once), Fade for opening and closing windows and Magic Lamp for minimizing, an empty session at login (nothing reopened from last time), small icon spacing in icons-only task managers (closer-to-square task tiles), the notification countdown bar switched off, KWrite *or* Kate, centered KRunner, natural scrolling, Meta+C to center windows, right Alt as Compose, PagerDots applet, hidden utility launchers.
9. **Fastfetch** — writes `~/.config/fastfetch/config.jsonc`.

## GNOME extensions

Installed from extensions.gnome.org, each in the release made for the installed GNOME version: Better Tray Icons, Accent Icons, Alphabetical App Grid, Blur my Shell, DashCraft, Rounded Window Corners Native, Edit Desktop Files, Copyous, Just Perfection, Static Workspace Background and Gravatar. An entry can be pinned as `"Name:ID"` (the number in its extensions.gnome.org address) when more than one extension shares a name, as Gravatar does.

Two tweaks, listed at the top of `install_gnome_extensions`:

- **DashCraft** gets `"session-modes": ["user", "unlock-dialog"]` in its `metadata.json` (unless the developer declares session-modes), so it keeps running through the lock screen and the panel doesn't flicker on unlock.
- **Gravatar** works on GNOME 51 but isn't marked for it, so its newest release is installed and the running GNOME version is added to its `shell-version` list.

Updates from Extension Manager replace `metadata.json`, so the setup also installs `shared/gnome/patch-gnome-extensions.fish` as `~/.local/bin/patch-gnome-extensions`, with its list of extensions in `~/.config/patch-gnome-extensions.conf`. A user service (`patch-gnome-extensions.path`) runs it whenever anything in `~/.local/share/gnome-shell/extensions` or `extension-updates` changes, so the tweaks reapply on their own; changes take effect at the next login. Run `patch-gnome-extensions` by hand any time.

Reboot at the end.

## Before running: untick in the CachyOS installer

The script removes these anyway if they're there, but unticking them saves time.

- **CachyOS Packages:** cachyos-hello, cachyos-micro-settings, cachyos-wallpapers
- **Shell configuration:** cachyos-zsh-config
- **Network:** dnsmasq, ethtool, modemmanager, networkmanager-openvpn, usb_modeswitch, xl2tpd
- **Firewall:** the whole group
- **Bluetooth:** bluez-hid2hci
- **Packages management:** reflector
- **Desktop integration:** libdvdcss, libgsf
- **Filesystem:** efitools, nfs-utils, nilfs-utils
- **Audio:** pavucontrol
- **Hardware:** dmraid, hdparm, lsscsi, sg3_utils
- **Applications:** alacritty, btop, duf, fsarchiver, glances, meld, micro, vim
- **Firefox:** firefox-i18n
- **Desktops:** leave all unticked

Leave the fonts, codecs (including `vlc-plugins-all`) and Plymouth themes as they are.

## Rolling back

The *blank cachyos* snapshot is the fresh install before the script changed anything. Restore it from Btrfs Assistant, or list snapshots with `sudo snapper -c root list`.

## resources/icons (Plasma)

Copied into `~/.local/share/icons` on Plasma, where it takes priority over the installed Breeze.

- **`breeze/`**: overrides for Breeze. Almost all are links to icons in `/usr/share/icons/breeze-plus` (whole `mimetypes`, `preferences` and `status` folders, plus individual app and folder icons), so they only work once `breeze-plus` is installed. A few are real files: `start-here-kde` (the CachyOS logo, all sizes), the blue cachy-update icons and `firefox-symbolic`. `emblems/` has Breeze's `emblem-added` and `emblem-remove` (Dolphin's select button on items) with 3.5 px corners instead of 2, so they sit concentric with Dolphin's rounded selection highlight; its `@2x` and `@3x` folders are links, because at those scales KDE looks there first and the installed Breeze's own would win.
- **Loose files**: `Black.svg` and `frame.work.svg` at the top, `tray*.png` and `youtube*.svg` in `breeze/` and `breeze-dark/`. These are works in progress that get used later, so they're installed with the rest, where they are.

## pim-swap.fish

Switches an installed system between KDE's two PIM suites after setup: Kontact (KMail, KOrganizer, KAddressBook) and Merkuro (Mail, Calendar, Contacts).

```fish
fish cachyos/pim-swap.fish kontact    # or merkuro; with no argument it switches to whichever isn't installed
```

It installs the new suite first (with a full `pacman -Syu`), then removes the old one with its unneeded dependencies, and makes the new apps the defaults for mail links, calendar files and contact cards. Both suites keep their data in Akonadi, which stays, so accounts, mail, calendars and contacts carry over. Its package lists match `pim_kontact` and `pim_merkuro` in the setup script.
