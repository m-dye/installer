#!/usr/bin/env python3
"""Task manager style: faint tile for the active task, a small pill under the icon.

Based on the look of the uploaded pill design, rebuilt so it doesn't stretch:
Plasma draws each state as a 9-piece frame (corners fixed, edges and centre
stretched). The pill sits in the fixed-height edge piece facing the screen edge,
so it keeps its thickness and position; the fixed corners on either side centre
it, and their length along that edge sets how long it is (pill = task width - 2C).
Icon margins keep the icon clear of the pill row. Progress is the same row,
stretched by Plasma from the task's left edge to the current progress.

Usage: make_tasks_pill.py ORIGINAL.svg OUT.svg   (thick-hint margins are copied)
"""
import re
import sys

src, out = sys.argv[1], sys.argv[2]
orig = open(src).read()

# --- sizes (logical px) ---------------------------------------------------------
INSET = 2     # transparent gap between tile and the task's edges (all sides)
R = 4         # tile corner radius
PILL = 2      # pill thickness
PILL_GAP = 2  # space between pill and the tile's edge
ABOVE = 2     # space between pill and the icon
TASK = 52     # expected task length along the panel edge, to size the pills
PILLS = {"focus": 10, "normal": 8, "minimized": 4, "attention": 10, "progress": None}

# --- look ----------------------------------------------------------------------
TILE = "ColorScheme-Text"            # dark tint on light schemes, light on dark
GREY = ("ColorScheme-Text", .55)      # about the original's #858585 on light schemes
ACCENT = ("ColorScheme-ButtonFocus", 1)
NEUTRAL = ("ColorScheme-NeutralText", 1)
PROGRESS = ("ColorScheme-PositiveText", 1)

def corner_for(length):
    """Corner length along the pill's edge that leaves a pill of `length` on TASK."""
    return max(INSET + R, (TASK - length) // 2)

# state: (tile opacity, pill colour, pill length)
STATES = {
    "normal":          (0,      GREY,     PILLS["normal"]),
    "minimized":       (0,      GREY,     PILLS["minimized"]),
    "attention":       (0,      NEUTRAL,  PILLS["attention"]),
    "focus":           (.09,    ACCENT,   PILLS["focus"]),
    "hover":           (.035,   ACCENT,   PILLS["focus"]),
    "normal-hover":    (.035,   GREY,     PILLS["normal"]),
    "minimized-hover": (.035,   GREY,     PILLS["minimized"]),
    "attention-hover": (.035,   NEUTRAL,  PILLS["attention"]),
    "focus-hover":     (.12,    ACCENT,   PILLS["focus"]),
    "launcher-hover":  (.035,   None,     None),
    "progress":        (0,      PROGRESS, None),      # full width, from the left
}
EDGES = {"": "bottom", "north-": "top", "west-": "left", "east-": "right"}

BAR_SIDE = INSET + PILL_GAP + PILL + ABOVE   # thickness of the edge holding the pill
FAR_SIDE = INSET + R                          # thickness of the opposite edge


def corner_path(x, y, w, h, corner):
    r = R
    if corner == "tl":
        return f"M{x},{y+h} V{y+r} A{r},{r} 0 0 1 {x+r},{y} H{x+w} V{y+h} Z"
    if corner == "tr":
        return f"M{x},{y} H{x+w-r} A{r},{r} 0 0 1 {x+w},{y+r} V{y+h} H{x} Z"
    if corner == "bl":
        return f"M{x},{y} H{x+w} V{y+h} H{x+r} A{r},{r} 0 0 1 {x},{y+h-r} Z"
    return f"M{x},{y} H{x+w} V{y+h-r} A{r},{r} 0 0 1 {x+w-r},{y+h} H{x} Z"


def piece(pid, x, y, w, h, top, trect, corner, bar):
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" opacity="0.001"/>']
    tx, ty, tw, th = trect
    if top and tw > 0 and th > 0:
        if corner:
            parts.append(f'<path class="{TILE}" d="{corner_path(tx, ty, tw, th, corner)}" '
                         f'fill="currentColor" fill-opacity="{top}"/>')
        else:
            parts.append(f'<rect class="{TILE}" x="{tx}" y="{ty}" width="{tw}" height="{th}" '
                         f'fill="currentColor" fill-opacity="{top}"/>')
    if bar:
        (cls, op), (bx, by, bw, bh) = bar
        parts.append(f'<rect class="{cls}" x="{bx}" y="{by}" width="{bw}" height="{bh}" '
                     f'fill="currentColor" fill-opacity="{op}"/>')
    return f'<g id="{pid}">' + "".join(parts) + "</g>"


def frame(prefix, side, state, ox, oy):
    top, pill, length = STATES[state]
    # corner length along the pill's edge
    C = (INSET + 2) if state == "progress" else corner_for(length) if length else INSET + R
    horiz = side in ("bottom", "top")
    if horiz:
        L = Rt = C
        Tp, Bt = (FAR_SIDE, BAR_SIDE) if side == "bottom" else (BAR_SIDE, FAR_SIDE)
    else:
        Tp = Bt = C
        L, Rt = (BAR_SIDE, FAR_SIDE) if side == "left" else (FAR_SIDE, BAR_SIDE)
    E = 2
    xs = [ox, ox + L + 4, ox + L + E + 8]
    ys = [oy, oy + Tp + 4, oy + Tp + E + 8]
    ws, hs = [L, E, Rt], [Tp, E, Bt]
    names = [["topleft", "top", "topright"], ["left", "center", "right"],
             ["bottomleft", "bottom", "bottomright"]]
    corners = {"topleft": "tl", "topright": "tr", "bottomleft": "bl", "bottomright": "br"}
    bar_piece = {"bottom": "bottom", "top": "top", "left": "left", "right": "right"}[side]
    res = []
    for r in range(3):
        for c in range(3):
            n = names[r][c]
            x, y, w, h = xs[c], ys[r], ws[c], hs[r]
            # tile = piece minus the INSET on the task's outer sides
            tx, ty, tw, th = x, y, w, h
            if r == 0: ty, th = y + INSET, h - INSET
            if r == 2: th = h - INSET
            if c == 0: tx, tw = x + INSET, w - INSET
            if c == 2: tw = w - INSET
            bar = None
            if pill and n == bar_piece:
                off = INSET + PILL_GAP          # from the screen-edge side
                if side == "bottom":
                    geo = (x, y + h - off - PILL, w, PILL)
                elif side == "top":
                    geo = (x, y + off, w, PILL)
                elif side == "left":
                    geo = (x + off, y, PILL, h)
                else:
                    geo = (x + w - off - PILL, y, PILL, h)
                bar = (pill, geo)
            res.append(piece(f"{prefix}{state}-{n}", x, y, w, h, top, (tx, ty, tw, th),
                             corners.get(n), bar))
    return "\n".join(res)


# Icon margins per edge: clear of the pill row on the screen-edge side.
def hints(prefix, side, hx):
    m = {"top": INSET + 2, "bottom": INSET + 2, "left": INSET + 2, "right": INSET + 2}
    m[side] = BAR_SIDE
    out = []
    for s_, v in m.items():
        w_, h_ = (v, 4) if s_ in ("left", "right") else (4, v)
        out.append(f'<rect id="{prefix}normal-hint-{s_}-margin" x="{hx}" y="150" '
                   f'width="{w_}" height="{h_}" fill="#f0f"/>')
        hx += 14
    return out, hx


style = re.search(r'<style[^>]*id="current-color-scheme".*?</style>', orig, re.S).group(0)
thick = re.findall(r'<rect\s[^>]*?id="thick-hint-[a-z]+-margin"[^>]*?/>', orig, re.S)

body, hx, y = [], 0, 200
for prefix, side in EDGES.items():
    h, hx = hints(prefix, side, hx)
    body += h
for prefix, side in EDGES.items():
    x = 0
    for state in STATES:
        body.append(frame(prefix, side, state, x, y))
        x += 80
    y += 80

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{80*len(STATES)}" height="{y}" viewBox="0 0 {80*len(STATES)} {y}">
<defs>{style}</defs>
{chr(10).join(t for t in thick)}
{chr(10).join(body)}
</svg>
'''
open(out, "w").write(svg)
print(f"{len(EDGES)*len(STATES)} frames, {len(EDGES)*4} icon margins, {len(thick)} thick margins kept")
for s, (_, _, l) in STATES.items():
    if l: print(f"  {s:16} corner {corner_for(l)} -> pill {TASK-2*corner_for(l)} px on a {TASK} px task")
