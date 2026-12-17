#!/usr/bin/env python3
"""Build tasks.svg (design D): a light tile for the active task, a solid accent bar
for the active task, and a small grey bar for every open window.

Plasma draws each state as a 9-piece frame (corners fixed, edges and centre
stretched). The bar sits in the stretchable edge piece facing the screen edge, so
the fixed corners on either side centre it; the corners' length along that edge
sets how short the bar is. Progress is drawn as the same bar, stretched by Plasma
from the task's left edge to the current progress.
"""
import re
import sys

src, out = sys.argv[1], sys.argv[2]
orig = open(src).read()

R = 5      # tile corner radius
B = 7      # thickness of the frame side that carries the bar
T = 5      # thickness of the opposite side
BAR = 3    # bar thickness
GAP = 1    # gap between bar and the tile's edge
P = 3      # inset of the tile from the panel's edges (top and bottom on a bottom panel)
M = 4      # spacing between the icon and the tile's edge

# state: (tile class, tile opacity, bar class, bar opacity, corner length)
# corner length along the bar's edge: longer corners -> shorter bar
STATES = {
    "normal":          (None, 0, "ColorScheme-Text", .35, 21),
    "minimized":       (None, 0, "ColorScheme-Text", .20, 21),
    "hover":           ("ColorScheme-Background", .25, "ColorScheme-Text", .35, 21),
    "launcher-hover":  ("ColorScheme-Background", .25, None, 0, 21),
    "focus":           ("ColorScheme-Background", .45, "ColorScheme-ButtonFocus", 1, 15),
    "focus-hover":     ("ColorScheme-Background", .55, "ColorScheme-ButtonFocus", 1, 15),
    "attention":       ("ColorScheme-NeutralText", .15, "ColorScheme-NeutralText", 1, 15),
    "attention-hover": ("ColorScheme-NeutralText", .22, "ColorScheme-NeutralText", 1, 15),
    # Progress (downloads etc.): Plasma stretches this frame from the task's left edge
    # to the current progress, so a bar alone becomes a growing underline.
    "progress":        (None, 0, "ColorScheme-ButtonFocus", 1, 3),
}
# edge prefix -> which side the bar is on ("" = generic, used for bottom panels)
EDGES = {"": "bottom", "north-": "top", "west-": "left", "east-": "right"}


def corner_path(x, y, w, h, corner):
    """A w x h rectangle whose outer `corner` (tl/tr/bl/br) is rounded by R."""
    r = R
    if corner == "tl":
        return f"M{x},{y+h} V{y+r} A{r},{r} 0 0 1 {x+r},{y} H{x+w} V{y+h} Z"
    if corner == "tr":
        return f"M{x},{y} H{x+w-r} A{r},{r} 0 0 1 {x+w},{y+r} V{y+h} H{x} Z"
    if corner == "bl":
        return f"M{x},{y} H{x+w} V{y+h} H{x+r} A{r},{r} 0 0 1 {x},{y+h-r} Z"
    return f"M{x},{y} H{x+w} V{y+h-r} A{r},{r} 0 0 1 {x+w-r},{y+h} H{x} Z"


def piece(pid, x, y, w, h, tile, trect, corner=None, bar=None):
    """One frame piece. A near-invisible rect fixes its bounds to exactly w x h;
    the tile fills trect, the part of the piece inside the tile."""
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" opacity="0.001"/>']
    tcls, top = tile
    tx, ty, tw, th = trect
    if tcls and top:
        if corner:
            parts.append(f'<path class="{tcls}" d="{corner_path(tx, ty, tw, th, corner)}" '
                         f'fill="currentColor" fill-opacity="{top}"/>')
        else:
            parts.append(f'<rect class="{tcls}" x="{tx}" y="{ty}" width="{tw}" height="{th}" '
                         f'fill="currentColor" fill-opacity="{top}"/>')
    if bar:
        bcls, bop, (bx, by, bw, bh) = bar
        parts.append(f'<rect class="{bcls}" x="{bx}" y="{by}" width="{bw}" height="{bh}" '
                     f'fill="currentColor" fill-opacity="{bop}"/>')
    return f'<g id="{pid}">' + "".join(parts) + "</g>"


def frame(prefix, side, state, ox, oy):
    tcls, top, bcls, bop, C = STATES[state]
    tile = (tcls, top)
    # border sizes: left, right, top, bottom
    if side in ("bottom", "top"):
        L = Rt = C
        Tp, Bt = (T + P, B + P) if side == "bottom" else (B + P, T + P)
    else:
        Tp = Bt = C
        L, Rt = (B + P, T + P) if side == "left" else (T + P, B + P)
    E = 2  # length of stretchable pieces
    xs = [ox, ox + L + 4, ox + L + E + 8]          # left / middle / right columns
    ys = [oy, oy + Tp + 4, oy + Tp + E + 8]        # top / middle / bottom rows
    ws = [L, E, Rt]
    hs = [Tp, E, Bt]
    names = [["topleft", "top", "topright"],
             ["left", "center", "right"],
             ["bottomleft", "bottom", "bottomright"]]
    corners = {"topleft": "tl", "topright": "tr", "bottomleft": "bl", "bottomright": "br"}
    bar_piece = {"bottom": "bottom", "top": "top", "left": "left", "right": "right"}[side]
    out = []
    for r in range(3):
        for c in range(3):
            n = names[r][c]
            x, y, w, h = xs[c], ys[r], ws[c], hs[r]
            # trim the inset P from the sides that face the panel's edges
            tx, ty, tw, th = x, y, w, h
            if side in ("bottom", "top"):
                if r == 0: ty, th = y + P, h - P
                if r == 2: th = h - P
            else:
                if c == 0: tx, tw = x + P, w - P
                if c == 2: tw = w - P
            bar = None
            if bcls and n == bar_piece:
                if side == "bottom":
                    geo = (x, ty + th - GAP - BAR, w, BAR)
                elif side == "top":
                    geo = (x, ty + GAP, w, BAR)
                elif side == "left":
                    geo = (tx + GAP, y, BAR, h)
                else:
                    geo = (tx + tw - GAP - BAR, y, BAR, h)
                bar = (bcls, bop, geo)
            out.append(piece(f"{prefix}{state}-{n}", x, y, w, h, tile, (tx, ty, tw, th),
                             corners.get(n), bar))
    return "\n".join(out)


# Keep the original style (plus Background), progress graphics and margin hints.
style = re.search(r'<style id="current-color-scheme".*?</style>', orig, re.S).group(0)
style = style.replace("</style>", """        .ColorScheme-Background {
            color:#eff0f1;
        }</style>""")
keep = []
for m in re.finditer(r'<(g|rect)\b[^>]*\bid="(__none__)"', orig):
    tag, start = m.group(1), m.start()
    if tag == "rect":
        end = orig.index(">", start) + 1
    else:  # balanced <g>...</g>
        depth, i = 0, start
        for t in re.finditer(r"<(/?)g\b[^>]*?(/?)>", orig[start:]):
            if t.group(1):
                depth -= 1
            elif not t.group(2):
                depth += 1
            if depth == 0:
                end = start + t.end()
                break
    keep.append(orig[start:end])

body = []
# Icon margins for every edge: the inset P plus M on the sides facing the panel's
# edges, M on the others (Plasma reads these from the "normal" frame only).
hx = 0
for prefix, side in EDGES.items():
    across = ("top", "bottom") if side in ("bottom", "top") else ("left", "right")
    for s_ in ("top", "bottom", "left", "right"):
        v = M + P if s_ in across else M
        w_, h_ = (v, 4) if s_ in ("left", "right") else (4, v)
        body.append(f'<rect id="{prefix}normal-hint-{s_}-margin" x="{hx}" y="150" '
                    f'width="{w_}" height="{h_}" fill="#f0f"/>')
        hx += 14
y = 200
for prefix, side in EDGES.items():
    x = 0
    for state in STATES:
        body.append(frame(prefix, side, state, x, y))
        x += 70
    y += 70

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{y}" viewBox="0 0 600 {y}">
<defs>{style}</defs>
<!-- design D frames -->
{chr(10).join(body)}
</svg>
'''
open(out, "w").write(svg)
print(f"{len(EDGES)*len(STATES)} frames and {len(EDGES)*4} margin hints written")
