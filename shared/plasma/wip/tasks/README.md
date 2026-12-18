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
- `tasks-faint-active.svgz`: a hand-tuned variant of the original with a much
  fainter active tint (about 12%) and hover at about 18%, for comparison. The
  Breeze style currently uses the original with every background at 80%.

To try it: pick **Breeze Testbed** in System Settings → Colors & Themes → Plasma Style.
After regenerating, copy the new file into
`~/.local/share/plasma/desktoptheme/breeze-testbed/widgets/`, delete
`~/.cache/plasma_theme_*.kcache` and `~/.cache/plasma-svgelements*`, and run
`systemctl --user restart plasma-plasmashell`.

Open questions:

- Spacing needs more work: the inset from the panel's edges, the icon margins
  (and smaller icons), and the gap between bar and tile.
- Check the icon and bar are truly centred in the tile on a real panel.
- How the bar reads on a docked (non-floating) panel, where the bottom edge is
  the screen edge; if it gets lost, try the bar at the top of the tile instead.
- Whether the progress bar should look different from the active bar.
