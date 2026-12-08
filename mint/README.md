# Linux Mint

Kept for reference; last used on Mint with Cinnamon.

Mint-Y's Papirus-inspired folder icons, with Papirus for everything else instead of Mint-Y's older app icons.

```bash
git clone https://github.com/m-dye/installer
bash installer/mint/setup-mint.sh
```

## setup-mint.sh

1. **Papirus** — adds `ppa:papirus/papirus-dev` and installs `papirus-icon-theme` and `papirus-folders`.
2. **Custom icons** — copies `resources/icons` into `~/.local/share/icons` (links kept as links).

Then choose a Mint-Y colour in System Settings → Themes → Icons.

## resources/icons

- **`Mint-Y` and its colour variants** (Aqua, Blue, Cyan, Grey, Navy, Orange, Pink, Purple, Red, Sand, Teal, Yaru): each variant's folder icons, plus links that point app and folder names (`gtk-directory`, `library-music`, `org.xfce.filemanager`…) at them. `Mint-Y/index.theme` changes Mint-Y to inherit `Papirus,Adwaita,gnome,hicolor`, so any icon Mint-Y doesn't have comes from Papirus; the colour variants inherit Mint-Y and pick that up. The variants share `Mint-Y/places/symbolic`, so the folders must be installed side by side.
- **`Papirus`**: 1,328 `xsi-*` links, the icon names Mint's XApps ask for, each pointing at Papirus's ordinary icon in `/usr/share/icons/Papirus`. They only work once Papirus is installed. `Papirus/index.theme` is a copy of Papirus's own.

`Mint-Y/places/xx` isn't listed in `Mint-Y/index.theme`, so it isn't used; it's kept as it was.
