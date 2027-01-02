# Fluent icon fixes (not installed)

vinceliuice's Fluent icon theme keeps its icons in a hidden shared base, `/usr/share/icons/.Fluent-base`; the visible themes (`Fluent`, `Fluent-light`, `Fluent-dark`, and the colors) link their folders into it. Local fixes go in `~/.local/share/icons/<theme name>/`, in the same subfolder as the original, along with copies of every link that leads to the fixed file (a link in the installed theme still resolves to the installed, unfixed file).

## Blurry icons: clip-path

Qt's SVG renderer (Qt 6, which KDE uses for icons) doesn't support `clip-path`: it draws clipped shapes whole. Many Inkscape icons blur a shape and clip it to another to make a soft inner glow; in KDE the blur then spills past the icon's edges and it looks out of focus, though it's fine in Inkscape and rsvg. Qt does support masks, so `unclip.py IN OUT` turns each clipPath into an equivalent mask (its shapes in white) and each `clip-path` reference into a `mask` one, in the same coordinates. 37 of Fluent's icons clip blurred shapes (Firefox among them); 66 use clip-path at all.

`qtrender.py FILE,SIZE,OUT.png ...` renders icons with Qt's own SVG renderer (needs `pip install PySide6-Essentials`), to see them as KDE does.
