# WhiteSur folder fixes (not installed)

vinceliuice's WhiteSur icon theme (the alternative, less macOS look) has 35 folder icons in `places/scalable` still drawn on an older folder: a flat `ColorScheme-Highlight` folder with a white sheen (`linearGradient946`), greyer and paler than the finished ones. Their glyphs are right.

`refolder.py SRC OUT` copies each unfinished icon's glyph (everything after the old folder's sheen) onto the theme's own finished `folder.svg` from `SRC`, unchanged: same position and the same black at 15% as the finished icons. It finds unfinished icons by the old sheen gradient, so it should work for the other color variants too, given each variant's own `folder.svg`.

For the default blue: book, build, calculate, chart, comic, database, design, development, docker, drawing, dropbox, extension, flatpak, gdrive, git, godot, language, library, locked, log, mac, mail, notes, paint, presentation, print, script, sign, snap, steam, table, tar, torrent, unlocked, windows. Install the results over the theme locally, e.g. into `~/.local/share/icons/WhiteSur/places/scalable/`.

`accentize.py SRC OUT` is an experiment on top of that: the folders' back and front take KDE's accent color (`ColorScheme-Accent`, fallback Breeze blue), with WhiteSur's shading kept as translucent overlays, and the baked-in light blue glow under each folder turned into a neutral shadow. Run it on the fixed set. Installed as its own small theme, **WhiteSur Accent** (`index.theme` with `Inherits=WhiteSur` and `FollowsColorScheme=true`, one `places/scalable` folder), so it can be switched on and off in System Settings.

`recolor.py COLOR_SRC BLUE_DIR OUT` rebuilds the seven color variants (red, orange, yellow, green, pink, purple, grey, 25 icons each plus links), which are all still the old flat folder, from the finished blue icons of the same name: same glyphs and highlights, with the folder's gradients and its glow moved to the color. `MODE=absolute` (the default, "vivid") uses the blue's own saturation and lightness in each color's hue, so they're as punchy as the blue; `MODE=relative` ("soft") keeps each color's own pastel lightness. Grey is the same either way.
