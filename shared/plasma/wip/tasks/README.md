# Task manager style (work in progress)

Work on a replacement for `widgets/tasks.svgz` in the
`default` (Breeze) Plasma style, to make the active task easier to spot over
busy wallpapers.

Design "D", macOS / Windows 11 style:

- Pinned, not running: nothing. Open: a small grey bar.
- Active: a light tile and a solid accent-colour bar; hovering keeps the bar.
- Minimized: a dimmer grey bar. Needs attention: orange tint and bar.
- Progress (downloads): an accent underline growing from the tile's left edge.
- Tiles are inset 3 px from the panel's edges; icon margins widened to match.
- Versions for bottom, top, left and right panels, with the bar facing the screen edge.

## Pill design (development idea)

Based on `tasks-pill-source.svgz`, a third-party design with a faint tile for the
active task and a small pill under the icon (grey when open, accent when active,
short when minimized, orange for attention, green progress). As shipped it drew
everything in the stretched centre piece, so the pill stretched with each task,
shifted between states (the active state's centre is 1 px larger), and sat behind
the icon, with progress behind it too.

`make_tasks_pill.py` rebuilds it: the pill lives in the fixed-height edge facing
the screen, centred by fixed corners (pill length = task length minus twice the
corner, sized for 52 px tasks; change TASK or PILLS at the top), and icon margins
keep the icon above the pill row. Colours follow the colour scheme (tile in the
text colour, pill in the accent colour) instead of fixed greys and blue. Versions
for all four panel edges. `preview_pill.py` renders `preview-pill.png`.

`python3 make_tasks_pill.py tasks-pill-source.svg tasks.svg`, then gzip
(decompress the source first).

## Outline design (was the default)

Superseded by the halo version below. Before it, the default was Breeze's own
shapes at 80% opacity, `tasks-breeze-80.svgz`.

`tasks-outline.svgz`, made by `make_tasks_outline.py` (see `preview-outline.png` and `preview-outline-neutral.png`):
Plasma's own selection look, as on the launcher's category tabs. The active task
gets the accent at 30% inside a solid 1 px accent border, the same as the task
switcher's highlight (Plasma's viewitem hover). Open tasks get a faint tile in the
text color (8% fill, 18% border), so it's a little darker than the panel on light
themes and a little lighter on dark ones: one file covers both. Hovering
strengthens it; minimized tasks are fainter; attention is orange; progress is a
green tint growing from the left. No pill or dot. Tiles sit 5 px in from the
panel's edges with 6 px between them, and the icon 2 px inside the border. Colors
come from the file's color-scheme classes; the opacities are the constants to
tune (`preview-outline-spacing.png` is the latest look).
Top panels use the bottom-panel frames (they're symmetric).

`python3 make_tasks_outline.py tasks-pill-source.svg tasks.svg`, then gzip.

## Design D

Files:

- `tasks-design-d.svgz`: design D (see `preview.png`); the testbed now has the
  pill design instead.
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

## Open issue: outline progress at low percentages

While the progress frame is narrower than its two corners together (about the
first quarter of a download), Plasma misplaces the corners, and the green block
spills out past the tile's left border (`issue-progress-overflow.png`).
Tried and dropped: a thin bar with rounded ends (stray dots at low progress) and
the same bar with empty corners (nothing visible at all). Also dropped: the
fill in the frame's center only (square ends, short of top and bottom: looked
broken). The stock Breeze progress overflows the same way, unnoticed because
it's square. Best options so far: keep the full block, or a progress pill.

## Outline with an active halo (was the default)

`tasks-outline-halo.svgz`, made by `make_tasks_outline_halo.py` (the default
outline design plus `HALO`), tried in Breeze Testbed: the active task gets
extra emphasis as on Plasma's calendar, two 1 px accent rings just outside its
border (45%, then 70% outermost). Hovering any other task shows the plain
active look (accent at 30% in a solid accent border), and so does a pinned launcher. See `preview-outline-halo.png`.

## Outline with Breeze's focus ring (development idea)

`tasks-outline-glow.svgz`, made by `make_tasks_outline_glow.py`, last tried in
`../themes/breeze-testbed/`. Same as the default, but the active task's two rings become
Breeze's own focus ring from its buttons and radio buttons: a 2 px accent outline
at 33% outside the solid 1 px border, with a pale fill at 12% (33% on hover, like every blue hover). See `preview-outline-glow.png` (halo above, glow below).

In the testbed, the blue fills that were 30% are 33%, KDE's usual value
(Breeze's focus rings), and every blue hover fill is 33%: hovering a task, a
launcher or the active task looks the same. Progress is 33% too.

## Breeze Stock (the default)

`tasks-outline-stock.svgz`, made by `make_tasks_outline_stock.py`, installed as
`desktoptheme/default/widgets/tasks.svgz`. Follows Breeze's tool button rules: hover is a 1 px accent
border with no added fill, the active window is the checked look (accent at 33%
in a 1 px border), and there's no focus ring (in Breeze that means keyboard
focus). Open and minimized windows keep our faint text-color tile. Same spacing
as the testbed. See `preview-outline-stock.png`.

## Tried and dropped: a base layer under the active task

A layer of the panel's background color at 55% under the active task's 33% accent,
so the blue would look the same on every wallpaper. In practice it came out too
pale over blue wallpapers and read more like hover than selected; the accent
tinting the wallpaper directly looks better.

Also tried: the active task's accent at 40% instead of 33%. It lost some of the
Breeze-like contrast; 33% stays, and the panel's opacity is the dial to adjust.
