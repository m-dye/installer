# Fluent icon fixes (not installed)

vinceliuice's Fluent icon theme keeps its icons in a hidden shared base, `/usr/share/icons/.Fluent-base`; the visible themes (`Fluent`, `Fluent-light`, `Fluent-dark`, and the colors) link their folders into it. Local fixes mirror that: they live in `~/.local/share/icons/.Fluent-base/` (here in `.Fluent-base/`), laid out like the installed base, with copies of every link that leads to a fixed file (a link in the installed base still resolves to the installed, unfixed file). `fluent-link.fish` then links each fixed folder into every installed Fluent theme whose own copy of that folder is the shared base's, e.g. `~/.local/share/icons/Fluent/scalable/apps -> ~/.local/share/icons/.Fluent-base/scalable/apps`. Colored themes keep some folders as recolored copies; it skips and lists those, since a blue fix would replace their color. It links the matching `@2x` and `@3x` folders too (e.g. `16@2x/places`), because at 2x and 3x scaling KDE looks there first and the installed theme has them. Rerun it after adding fixes or installing another variant. Nothing under `/usr` changes.

## Blurry and broken icons: clips and masks in Qt

Qt's SVG renderer (Qt 6, which KDE uses for icons) differs from Inkscape and rsvg in three ways that spoil some of Fluent's icons:

- **No clip-path.** It draws clipped shapes whole. Icons that blur a shape and clip it to make a soft inner glow spill the blur past their edges and look out of focus (Firefox, Loupe, Celluloid, the network icons, the trash cans...).
- **Definitions outside `<defs>` get drawn.** A `<mask>` or `<clipPath>` at the top level (common in Cairo-exported files) shows up as a black rectangle (Bottles Devel, `top_bar-symbolic`).
- **No filters inside masks.** Cairo's alpha masks paint their content white through a color-matrix filter; in Qt the content stays dark and the mask hides what it should show.

`unclip.py IN OUT` fixes all three: each clipPath becomes an equivalent mask (its shapes in white, with `clip-rule` as the fill rule; an element that already has a mask gets the clip's mask on a wrapping group), alpha masks are painted white directly, and stray definitions are wrapped in `<defs>`. The result looks the same in every renderer.

`check-qt.py` runs it over every icon that uses clip-path in `/tmp/fl/in` (the installed base, copied) and compares each one with Qt before and after against rsvg's rendering. Of 65, 36 came out clearly better and are in `.Fluent-base` (with 175 links to them); 28 were already fine in Qt and are left alone; `nvidia.svg` got slightly worse (its clip only rounded the corners a hair) and is left as it was. The colored Fluent variants keep their own `scalable/places`, so their trash cans aren't covered.

`qtrender.py FILE,SIZE,OUT.png ...` renders single icons with Qt (needs `pip install PySide6-Essentials`), to see them as KDE does.

## Projects place icon

Fluent has a colored `folder-projects` in `scalable/places` but no small or symbolic one, so the sidebar showed the colored folder among the line icons. `16/`, `22/` and `24/places/folder-projects.svg` and `symbolic/places/folder-projects-symbolic.svg` redraw its glyph in Fluent's sidebar style: 1 px lines in the text color within the 12 px glyph area, a protractor (outer and inner arc, baseline) with the wrench lying across it, tilted so it no longer reads as a lid's handle. 22 and 24 px are the 16 px drawing centered, as Fluent does.

## Folder colors

Dolphin's folder color menu asks for `folder-red`, `-yellow`, `-orange`, `-green`, `-cyan`, `-blue`, `-violet`, `-brown` and `-grey`.

- **Small (16, 22, 24 px):** Fluent has them all, but drawn with `ColorScheme-Text` and a color that KDE replaces with the text color, so every swatch in the menu was the same grey outline. These use a plain fill in Fluent's own variant colors (red `#ff6666`, yellow `#ffcb52`, orange `#ff9c33`, green `#67cb6b`, cyan/teal `#32c8ba`, blue `#198ee6`, violet `#dc63ee`, magenta/pink `#ff5c93`, grey `#808080`; brown `#b87d4b`, which Fluent lacks), with the folder's body lightly tinted so the color reads at 16 px. The default `folder` (which `inode-directory`, `stock_folder` and the GNOME names link to) is redrawn in the same shape, divider and tinted body, in the text color so it still follows the color scheme; black is the same in a fixed dark grey, so it differs from Default in dark schemes.
- **Large (`scalable/places`):** Fluent had no cyan, blue or brown. `teal-folder.svg` and `brown-folder.svg` are its red folder in those colors; `folder-cyan` and `folder-brown` link to them, and `folder-blue` to `default-folder.svg` (Fluent's default is its blue). The colored Fluent variants keep their own `scalable/places`, so `fluent-link.fish` skips them; they'd need copies in their own color.

## Breeze arrows

`fluent-breeze-arrows.fish` swaps Fluent's arrows for Breeze's own, so the arrows some widgets hard-code from Breeze match exactly, and keeps everything else Fluent (refresh, home...). For each arrow icon in the installed base (`arrow-*`, `go-up/down/next/previous/first/last/top/bottom` and variants, `pan-*`, `draw-arrow*`) at 16, 22, 24 and 32 px and in `symbolic/actions`, it links the same name in `/usr/share/icons/breeze/actions/<size>` (Breeze keeps its `-symbolic` icons in `actions/16`) into the local `.Fluent-base`, if Breeze has it there, plus Fluent's alias names that point at those arrows (Fluent maps a few non-arrow names like `window-maximize` and `system-upgrade` to its up arrow; those follow). Then run `fluent-link.fish`. `--remove` takes out only links that lead into Breeze. The dark Fluent variants keep their own recolored `actions` and aren't covered.
