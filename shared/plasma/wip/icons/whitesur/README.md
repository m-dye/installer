# WhiteSur folder fixes (not installed)

vinceliuice's WhiteSur icon theme (the alternative, less macOS look) has 35 folder icons in `places/scalable` still drawn on an older folder: a flat `ColorScheme-Highlight` folder with a white sheen (`linearGradient946`), greyer and paler than the finished ones. Their glyphs are right.

`refolder.py SRC OUT` copies each unfinished icon's glyph (everything after the old folder's sheen) onto the theme's own finished `folder.svg` from `SRC`, unchanged: same position and the same black at 15% as the finished icons. It finds unfinished icons by the old sheen gradient, so it should work for the other color variants too, given each variant's own `folder.svg`.

For the default blue: book, build, calculate, chart, comic, database, design, development, docker, drawing, dropbox, extension, flatpak, gdrive, git, godot, language, library, locked, log, mac, mail, notes, paint, presentation, print, script, sign, snap, steam, table, tar, torrent, unlocked, windows. Install the results over the theme locally, e.g. into `~/.local/share/icons/WhiteSur/places/scalable/`.
