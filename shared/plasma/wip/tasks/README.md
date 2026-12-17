# Task manager style (work in progress)

Being tried out in the Breeze Testbed style. A replacement for `widgets/tasks.svgz` in the
`default` (Breeze) Plasma style, to make the active task easier to spot over
busy wallpapers.

Design "D", macOS / Windows 11 style:

- Pinned, not running: nothing. Open: a small grey bar.
- Active: a light tile and a solid accent-colour bar; hovering keeps the bar.
- Minimized: a dimmer grey bar. Needs attention: orange tint and bar.
- Progress (downloads): an accent underline growing from the tile's left edge.
- Tiles are inset 3 px from the panel's edges; icon margins widened to match.
- Versions for bottom, top, left and right panels, with the bar facing the screen edge.

Files:

- The current `tasks.svgz` lives in the **Breeze Testbed** style,
  `shared/plasma/desktoptheme/breeze-testbed/widgets/` (see `preview.png`).
- `make_tasks.py`: generates it; sizes, opacities and colours are constants at
  the top. `python3 make_tasks.py tasks-original.svg tasks.svg`, then gzip.
- `preview.py`: renders a mock dock from the SVG with `rsvg-convert`
  (needs Pillow and OpenCV; the background comes from a screenshot).
- `tasks-original.svgz`: the file this replaces, for comparison.

To try it: pick **Breeze Testbed** in System Settings → Colors & Themes → Plasma Style.
After regenerating, copy the new file into
`~/.local/share/plasma/desktoptheme/breeze-testbed/widgets/`, delete
`~/.cache/plasma_theme_*.kcache` and `~/.cache/plasma-svgelements*`, and run
`systemctl --user restart plasma-plasmashell`.

Open questions: whether the inset (and smaller icons) is right, and whether the
progress bar should look different from the active bar.
