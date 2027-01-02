# Papirus: Breeze-shaped arrows

Papirus draws its navigation arrows as shafted arrows (and go-first/last/top/bottom with a
dot or shaft), which look out of place in KDE. This replaces them with Breeze's shapes
(plain chevrons; a bar plus two chevrons for first/last/top/bottom) at Papirus's 2 px weight.

- `make_chevrons.py OUT COLOR` — generates the arrows. 16 px is drawn for 16, 22 px is drawn
  for 22 (Papirus just centers its 16 px drawing there), 24 px is the 22 drawing padded by 1,
  as Breeze does. `Papirus/` uses `#444444`, `Papirus-Dark/` `#dfdfdf`; both follow the
  color scheme through `ColorScheme-Text`.
- `papirus-chevrons.fish` — copies them into `~/.local/share/icons/<theme>/<size>/actions`
  for Papirus, Papirus-Dark and Papirus-Light, adds local copies of Papirus's alias links
  (go-right, go-next-view, draw-arrow-forward, ...) and the `@2x`/`@3x` folder links.
  `--remove` takes out only what it added. Nothing under `/usr` changes.

Covered names: go-next/previous/up/down, go-first/last/top/bottom, arrow-left/right/up/down
and arrow-*-double. Left alone: `pan-*` (the small expander triangles) and `media-seek-*`.

# Papirus: monochrome 22 px folders and devices

Papirus's 16 px places and devices are flat text-colored glyphs, but its 22 px ones are the
full-color folders and drives, so KDE's 22 px sidebars (Dolphin's Places, KMail's folder tree)
come out colorful next to 16 px-style toolbars. Papirus's own 22 px actions are its 16 px
drawings centered on a 22 px canvas; `papirus-22.py` does the same for places and devices.

- `python3 papirus-22.py` reads the installed 16 px icons in `/usr/share/icons/<theme>` and
  writes centered 22 px copies to `~/.local/share/icons/<theme>/22x22/{places,devices}` for
  Papirus, Papirus-Dark and Papirus-Light, with their alias links, links for 22 px names that
  Papirus points at them, and `22x22@2x`/`@3x` links. Rerun after a Papirus update.
  `--remove` deletes only what it made (each file has a marker comment).
- Colored 16 px folders (folder-red and so on, used by Dolphin's folder-color menu) stay
  colored. Names Papirus has only at 22 px (folder-adwaita-* and the like) keep the
  full-color icon. Papirus's 16 px drive-removable-media is a link to drive-harddisk.
- The GNOME annex links `22x22/places` back to the installed folder; this replaces that link
  with a real folder, which makes a later `cp -a` of the annex fail on that folder. Run
  `--remove` first if you reinstall the annex.
