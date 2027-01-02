# Fluent icon fixes (not installed)

vinceliuice's Fluent icon theme keeps its icons in a hidden shared base, `/usr/share/icons/.Fluent-base`; the visible themes (`Fluent`, `Fluent-light`, `Fluent-dark`, and the colors) link their folders into it. Local fixes mirror that: they live in `~/.local/share/icons/.Fluent-base/` (here in `.Fluent-base/`), laid out like the installed base, with copies of every link that leads to a fixed file (a link in the installed base still resolves to the installed, unfixed file). `fluent-link.fish` then links each fixed folder into every installed Fluent theme whose own copy of that folder is the shared base's, e.g. `~/.local/share/icons/Fluent/scalable/apps -> ~/.local/share/icons/.Fluent-base/scalable/apps`. Colored themes keep some folders as recolored copies; it skips and lists those, since a blue fix would replace their color. It links the matching `@2x` and `@3x` folders too (e.g. `16@2x/places`), because at 2x and 3x scaling KDE looks there first and the installed theme has them. Rerun it after adding fixes or installing another variant. Nothing under `/usr` changes.

## Blurry icons: clip-path

Qt's SVG renderer (Qt 6, which KDE uses for icons) doesn't support `clip-path`: it draws clipped shapes whole. Many Inkscape icons blur a shape and clip it to another to make a soft inner glow; in KDE the blur then spills past the icon's edges and it looks out of focus, though it's fine in Inkscape and rsvg. Qt does support masks, so `unclip.py IN OUT` turns each clipPath into an equivalent mask (its shapes in white) and each `clip-path` reference into a `mask` one, in the same coordinates. 37 of Fluent's icons clip blurred shapes (Firefox among them); 66 use clip-path at all.

`qtrender.py FILE,SIZE,OUT.png ...` renders icons with Qt's own SVG renderer (needs `pip install PySide6-Essentials`), to see them as KDE does.

## Projects place icon

Fluent has a colored `folder-projects` in `scalable/places` but no small or symbolic one, so the sidebar showed the colored folder among the line icons. `16/`, `22/` and `24/places/folder-projects.svg` and `symbolic/places/folder-projects-symbolic.svg` redraw its glyph in Fluent's sidebar style: 1 px lines in the text color within the 12 px glyph area, a protractor (outer and inner arc, baseline) with the wrench lying across it, tilted so it no longer reads as a lid's handle. 22 and 24 px are the 16 px drawing centered, as Fluent does.
