# installer

Setup scripts and resources for fresh Linux installs, one folder per distro. Some are in
active use, some are kept for reference.

| Folder | What's there |
|---|---|
| [`cachyos/`](cachyos/) | `setup-cachyos.fish`: CachyOS installed **without a desktop**, then GNOME, COSMIC or KDE Plasma on top. In active use. |
| [`mint/`](mint/) | `setup-mint.sh`: Papirus from its PPA, plus the customised Mint-Y folder icons and `xsi-*` links over Papirus. Kept for reference. |
| [`ubuntu/`](ubuntu/) | Launchers and Yaru icon additions from `~/.local/share`. No script yet. Kept for reference. |
| [`shared/`](shared/) | Files several setups reuse: `gnome/` (launchers, icons, extension patcher) and `recolor-morewaita.sh`. |

Planned: `fedora-gnome/`, `fedora-kde/`.

Each distro folder holds its scripts, a `resources/` folder for config files, icons and the
like, and a README saying what's there and whether it's still current.

```fish
git clone https://github.com/m-dye/installer
```

The repo is private, so `git clone` will ask you to sign in to GitHub (use a personal access
token as the password). Never commit passwords, keys, tokens, VPN or Wi-Fi configs.

## shared/recolor-morewaita.sh

The Accent Icons GNOME extension colours folder icons to match the system accent colour, but its icon set lags behind MoreWaita (no `~/Projects` folder, for example). This script takes MoreWaita's folder icons, swaps their blues for each accent colour's palette, and writes them out in the folder layout the extension uses.

```bash
shared/recolor-morewaita.sh --install                  # generate and install in one go
shared/recolor-morewaita.sh [SOURCE_DIR] [OUTPUT_DIR]  # just generate, to look at or copy by hand
```

- `SOURCE_DIR` defaults to `/usr/share/icons/MoreWaita/scalable/places` (falling back to the current folder if MoreWaita isn't installed).
- `OUTPUT_DIR` defaults to `./recolored_folders` (with `--install` and no `OUTPUT_DIR`, a temporary folder that's removed afterwards).
- Output: one folder per accent colour (`Adwaita-Blue-Default`, `Adwaita-Green`, … `Adwaita-Yellow`), each with `scalable/places/*.svg`. Icons with *legacy* in their name are skipped.

`--install` copies the icons into the extension's own folder (`~/.local/share/gnome-shell/extensions/accent-directories@taiwbi.com/icons`), which it copies into `~/.local/share/icons` every time it's switched on, so that's the copy that has to be right. It also updates any of those themes already in `~/.local/share/icons`, so the change shows without switching the extension off and on.

An update to the extension replaces its folder, so run `shared/recolor-morewaita.sh --install` again after updating it. `cachyos/setup-cachyos.fish` runs it automatically on GNOME installs.
