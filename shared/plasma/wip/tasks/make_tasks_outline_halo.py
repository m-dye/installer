#!/usr/bin/env python3
"""Task manager style "outline": Plasma's own selection look for tasks.

Active task: accent fill (about 30%) inside a 1 px accent border, like the
selected tab in the application launcher. Open but not active: the same border
around a neutral fill at the same 30% (NEUTRAL_FILL below).
No pill or dot. The tile is inset from the panel's edges so there's a gap above
and below it. Progress is a green tint stretched by Plasma from the left.

Plasma draws each state as a 9-piece frame; corners stay fixed and edges stretch,
so a rounded, bordered tile is drawn as rounded corners plus straight edge strips.

Usage: make_tasks_outline.py ORIGINAL.svg OUT.svg   (only its colour style is used)
"""
import re
import sys

src, out = sys.argv[1], sys.argv[2]
orig = open(src).read()

# --- sizes (logical px) ---------------------------------------------------------
GAP_EDGE = 5   # gap between tile and the panel's edges (above and below on a bottom panel)
GAP_SIDE = 3   # gap between tile and the task's sides (so 6 px between tiles)
R = 5          # tile corner radius
BORDER = 1     # border width
ICON = 2       # space between the icon and the tile's edges

ACCENT = "ColorScheme-ButtonFocus"
NEUTRAL = "ColorScheme-NeutralText"
POSITIVE = "ColorScheme-PositiveText"
# Inside of open, not active tasks: "ColorScheme-Background" (light, frosted),
# "ColorScheme-Text" (dark gray), or None for the border alone.
NEUTRAL_FILL = "ColorScheme-Text"   # dark on light themes, light on dark ones

# state: (fill class, fill opacity, border class, border opacity)
STATES = {
    "normal":          (NEUTRAL_FILL, .08, NEUTRAL_FILL,  .18),
    "minimized":       (NEUTRAL_FILL, .04, NEUTRAL_FILL,  .10),
    "hover":           (ACCENT,  .30, ACCENT,  1),
    "normal-hover":    (ACCENT,  .30, ACCENT,  1),
    "minimized-hover": (ACCENT,  .30, ACCENT,  1),
    "launcher-hover":  (ACCENT,  .08, ACCENT,  .6),
    "focus":           (ACCENT,  .30, ACCENT,  1),
    "focus-hover":     (ACCENT,  .38, ACCENT,  1),
    "attention":       (NEUTRAL, .18, NEUTRAL, 1),
    "attention-hover": (NEUTRAL, .26, NEUTRAL, 1),
    "progress":        (POSITIVE, .30, None,   0),
}
# Top panels look the same as bottom ones, so they fall back to the generic frames.
# Extra emphasis for the active task, as on Plasma's calendar: rings just outside
# the border in the accent, from the border outward (each 1 px).
# Hovering a task that isn't active shows the plain active look: accent at 30%
# inside a solid accent border, without the halo.
HALO = {"focus": (.45, .7), "focus-hover": (.45, .7)}

EDGES = {"": "horizontal", "west-": "vertical", "east-": "vertical"}


def rounded(x, y, w, h, corner, r):
    """Rectangle with one rounded corner (tl/tr/bl/br), or none."""
    if not corner or r <= 0:
        return f"M{x},{y} H{x+w} V{y+h} H{x} Z"
    if corner == "tl":
        return f"M{x},{y+h} V{y+r} A{r},{r} 0 0 1 {x+r},{y} H{x+w} V{y+h} Z"
    if corner == "tr":
        return f"M{x},{y} H{x+w-r} A{r},{r} 0 0 1 {x+w},{y+r} V{y+h} H{x} Z"
    if corner == "bl":
        return f"M{x},{y} H{x+w} V{y+h} H{x+r} A{r},{r} 0 0 1 {x},{y+h-r} Z"
    return f"M{x},{y} H{x+w} V{y+h-r} A{r},{r} 0 0 1 {x+w-r},{y+h} H{x} Z"


def grow(rect, outer, k):
    """The tile rect pushed out by k on its outer sides."""
    tx, ty, tw, th = rect
    if "left" in outer: tx -= k; tw += k
    if "right" in outer: tw += k
    if "top" in outer: ty -= k; th += k
    if "bottom" in outer: th += k
    return tx, ty, tw, th


def piece(pid, x, y, w, h, trect, outer, corner, st, halo=()):
    """One frame piece: tile fill inside, border strip along its outer sides."""
    fcls, fop, bcls, bop = st
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" opacity="0.001"/>']
    tx, ty, tw, th = trect
    # inner area = tile minus the border on its outer sides
    ix, iy, iw, ih = tx, ty, tw, th
    if "top" in outer: iy += BORDER; ih -= BORDER
    if "bottom" in outer: ih -= BORDER
    if "left" in outer: ix += BORDER; iw -= BORDER
    if "right" in outer: iw -= BORDER
    outer_path = rounded(tx, ty, tw, th, corner, R)
    inner_path = rounded(ix, iy, iw, ih, corner, R - BORDER)
    if fcls and fop:
        parts.append(f'<path class="{fcls}" d="{inner_path}" fill="currentColor" fill-opacity="{fop}"/>')
    if bcls and bop and outer:
        parts.append(f'<path class="{bcls}" d="{outer_path} {inner_path}" fill="currentColor" '
                     f'fill-rule="evenodd" fill-opacity="{bop}"/>')
    for k, op in enumerate(halo, 1):
        if not outer:
            break
        a = rounded(*grow(trect, outer, k), corner, R + k)
        b = rounded(*grow(trect, outer, k - 1), corner, R + k - 1)
        parts.append(f'<path class="{bcls}" d="{a} {b}" fill="currentColor" '
                     f'fill-rule="evenodd" fill-opacity="{op}"/>')
    return f'<g id="{pid}">' + "".join(parts) + "</g>"


def frame(prefix, orient, state, ox, oy):
    st = STATES[state]
    # insets: horizontal panels have the edge gap above and below, vertical ones at the sides
    gx, gy = (GAP_SIDE, GAP_EDGE) if orient == "horizontal" else (GAP_EDGE, GAP_SIDE)
    L = Rt = gx + R
    Tp = Bt = gy + R
    E = 2
    xs = [ox, ox + L + 4, ox + L + E + 8]
    ys = [oy, oy + Tp + 4, oy + Tp + E + 8]
    ws, hs = [L, E, Rt], [Tp, E, Bt]
    names = [["topleft", "top", "topright"], ["left", "center", "right"],
             ["bottomleft", "bottom", "bottomright"]]
    corners = {"topleft": "tl", "topright": "tr", "bottomleft": "bl", "bottomright": "br"}
    res = []
    for r in range(3):
        for c in range(3):
            n = names[r][c]
            x, y, w, h = xs[c], ys[r], ws[c], hs[r]
            tx, ty, tw, th = x, y, w, h
            outer = set()
            if r == 0: ty, th = y + gy, h - gy; outer.add("top")
            if r == 2: th = h - gy; outer.add("bottom")
            if c == 0: tx, tw = x + gx, w - gx; outer.add("left")
            if c == 2: tw = w - gx; outer.add("right")
            res.append(piece(f"{prefix}{state}-{n}", x, y, w, h, (tx, ty, tw, th), outer,
                             corners.get(n), st, HALO.get(state, ())))
    return "\n".join(res)


def hints(prefix, orient, hx):
    gx, gy = (GAP_SIDE, GAP_EDGE) if orient == "horizontal" else (GAP_EDGE, GAP_SIDE)
    m = {"top": gy + BORDER + ICON, "bottom": gy + BORDER + ICON,
         "left": gx + BORDER + ICON - 2, "right": gx + BORDER + ICON - 2}
    res = []
    for s_, v in m.items():
        w_, h_ = (v, 4) if s_ in ("left", "right") else (4, v)
        res.append(f'<rect id="{prefix}normal-hint-{s_}-margin" x="{hx}" y="150" '
                   f'width="{w_}" height="{h_}" fill="#f0f"/>')
        hx += 14
    return res, hx


style = re.search(r'<style[^>]*id="current-color-scheme".*?</style>', orig, re.S).group(0)
body, hx, y = [], 0, 200
for prefix, orient in EDGES.items():
    h, hx = hints(prefix, orient, hx)
    body += h
for prefix, orient in EDGES.items():
    x = 0
    for state in STATES:
        body.append(frame(prefix, orient, state, x, y))
        x += 60
    y += 60

W = 60 * len(STATES)
open(out, "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}">
<defs>{style}</defs>
{chr(10).join(body)}
</svg>
''')
print(f"{len(EDGES)*len(STATES)} frames, {len(EDGES)*4} icon margins")
