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
