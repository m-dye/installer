# installer

Scripts for setting up a fresh Linux install.

| Script | For |
|---|---|
| `setup-cachyos.fish` | CachyOS installed **without a desktop**, then GNOME, COSMIC or KDE Plasma on top |
| `recolor-morewaita.sh` | GNOME on any distro with MoreWaita (CachyOS, Fedora…): accent-coloured folder icons for the Accent Icons extension |

## setup-cachyos.fish

Run it once after a desktop-less CachyOS install, from a text console, as your normal user (not root). It asks which desktop you want, then goes through each step with a `[Y/n/q]` prompt — Enter runs the step, `n` skips it, `q` quits.

```fish
git clone https://github.com/m-dye/installer
cd installer
fish setup-cachyos.fish
```

The repo is private, so `git clone` will ask you to sign in to GitHub (use a personal access token as the password).

### What it does

1. **Snapshot** — a read-only Btrfs snapshot called *blank cachyos*, taken once and never cleaned up automatically (Snapper, or plain Btrfs if Snapper isn't set up).
2. **Clear old configs** — lists what's in `~/.config`, `~/.local/share`, `~/.local/state` and `~/.cache`, then deletes it only if you say yes (defaults to No). Always kept: fish, 1Password, Firefox (`~/.config/mozilla`), Steam, `~/.local/share/icons`, and anything named *claude*. Nothing outside those four folders is touched.
3. **Remove unneeded packages** — CachyOS extras, plus the apps of the two desktops you didn't pick. A few optional ones are asked about one at a time.
4. **Install packages** — shared ones (codecs, fonts, LibreOffice, Inkscape, Firefox, Steam, Proton-CachyOS…) plus the chosen desktop's own apps, each sticking to its own toolkit. Names missing from the repos are skipped and listed instead of stopping the install.
5. **AUR packages** — 1Password, YouTube Music, Claude, Garamontio, Google Sans Flex, Geist (sans, mono, serif and Geist Mono Nerd Font), and per-desktop extras. On GNOME, also Hylki (Flatpak, system-wide).
6. **Login screen** — GDM, cosmic-greeter or Plasma Login Manager; the others are disabled. On COSMIC it also creates the greeter's missing PAM file.
7. **Password, then fingerprint** — password at login (unlocks the keyring / KWallet); fingerprint for the lock screen, `sudo` and polkit.
8. **Desktop extras**
   - GNOME: MoreWaita (Papirus optional), GNOME settings and shortcuts (fonts: Google Sans Flex 11 for interface and documents, GoogleSansCode Nerd Font 11 for monospace), extensions from extensions.gnome.org (see below), MoreWaita folder icons recoloured for Accent Icons (via `recolor-morewaita.sh`), custom launchers and icons from `gnome/applications` and `gnome/icons` (Ptyxis shown as "Terminal" with Fedora's launcher and icons, plus symbolic icons for 1Password, Firefox, Steam, YouTube Music, Pinta, Shelly and cachy-update, with aliases for the other names those apps ask for), Arch Update's launcher with the CachyOS icon, MoreWaita's YouTube Music icon under the name the desktop app asks for (`youtube-music-desktop-app`, a link to MoreWaita's own, or `gnome/fallback-icons/youtube-music.svg` if that's missing), Nautilus "Open in Terminal" via nautilus-open-any-terminal, hidden utility launchers.
   - Plasma: KWrite *or* Kate, centred KRunner, natural scrolling, Meta+C to centre windows, right Alt as Compose, PagerDots applet, hidden utility launchers.
9. **Fastfetch** — writes `~/.config/fastfetch/config.jsonc`.

### GNOME extensions

Installed from extensions.gnome.org, each in the release made for the installed GNOME version: Better Tray Icons, Accent Icons, Alphabetical App Grid, Blur my Shell, DashCraft, Rounded Window Corners Native, Edit Desktop Files, Copyous, Static Workspace Background and Gravatar. An entry can be pinned as `"Name:ID"` (the number in its extensions.gnome.org address) when more than one extension shares a name, as Gravatar does.

Two tweaks, listed at the top of `install_gnome_extensions`:

- **DashCraft** gets `"session-modes": ["user", "unlock-dialog"]` in its `metadata.json` (unless the developer declares session-modes), so it keeps running through the lock screen and the panel doesn't flicker on unlock.
- **Gravatar** works on GNOME 51 but isn't marked for it, so its newest release is installed and the running GNOME version is added to its `shell-version` list.

Updates from Extension Manager replace `metadata.json`, so the setup also installs `gnome/patch-gnome-extensions.fish` as `~/.local/bin/patch-gnome-extensions`, with its list of extensions in `~/.config/patch-gnome-extensions.conf`. A user service (`patch-gnome-extensions.path`) runs it whenever anything in `~/.local/share/gnome-shell/extensions` or `extension-updates` changes, so the tweaks reapply on their own; changes take effect at the next login. Run `patch-gnome-extensions` by hand any time.

Reboot at the end.

### Before running: untick in the CachyOS installer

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

### Rolling back

The *blank cachyos* snapshot is the fresh install before the script changed anything. Restore it from Btrfs Assistant, or list snapshots with `sudo snapper -c root list`.

## recolor-morewaita.sh

The Accent Icons GNOME extension colours folder icons to match the system accent colour, but its icon set lags behind MoreWaita (no `~/Projects` folder, for example). This script takes MoreWaita's folder icons, swaps their blues for each accent colour's palette, and writes them out in the folder layout the extension uses.

```bash
./recolor-morewaita.sh --install                  # generate and install in one go
./recolor-morewaita.sh [SOURCE_DIR] [OUTPUT_DIR]  # just generate, to look at or copy by hand
```

- `SOURCE_DIR` defaults to `/usr/share/icons/MoreWaita/scalable/places` (falling back to the current folder if MoreWaita isn't installed).
- `OUTPUT_DIR` defaults to `./recolored_folders` (with `--install` and no `OUTPUT_DIR`, a temporary folder that's removed afterwards).
- Output: one folder per accent colour (`Adwaita-Blue-Default`, `Adwaita-Green`, … `Adwaita-Yellow`), each with `scalable/places/*.svg`. Icons with *legacy* in their name are skipped.

`--install` copies the icons into the extension's own folder (`~/.local/share/gnome-shell/extensions/accent-directories@taiwbi.com/icons`), which it copies into `~/.local/share/icons` every time it's switched on, so that's the copy that has to be right. It also updates any of those themes already in `~/.local/share/icons`, so the change shows without switching the extension off and on.

An update to the extension replaces its folder, so run `./recolor-morewaita.sh --install` again after updating it. `setup-cachyos.fish` runs it automatically on GNOME installs.
