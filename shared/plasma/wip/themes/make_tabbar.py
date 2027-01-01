#!/usr/bin/env python3
"""Breeze's tab bar with a translucent outer edge on the active-tab line.

    make_tabbar.py OUT_SVGZ [EDGE_OPACITY]        (default 0.3)

The active-tab line (3 px, ButtonFocus) is also what Plasma draws on a panel applet
whose popup is open, stretched to the panel's edge. There it lands on the panel's
border, so the solid blue line looks pasted on. This keeps the inner 2 px solid and
makes the outermost pixel row (the one at the frame's edge) the accent at
EDGE_OPACITY, so whatever is under it, the panel's border or a separator, shows
through tinted with the accent. All four orientations; same 3 px, nothing moves.

Source: stock/tabbar.svg (Breeze, from libplasma). Output is gzip with mtime 0."""
import re, sys, gzip, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
op = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
s = open(os.path.join(HERE, 'stock', 'tabbar.svg')).read()
# Which local row/column of the line is at the frame's edge, per prefix.
# north/south groups are translated; east/west groups are rotated 90°
# (matrix(0,1,-1,0,..)), so their frame edge is the line's local bottom/top row.
OUTER = {'north': 'bottom', 'south': 'top', 'east': 'bottom', 'west': 'top'}
n = 0
def group_span(s, pid):
    i = s.find(f'id="{pid}"'); st = s.rfind('<', 0, i)
    depth = 0
    for m in re.finditer(r'<g\b|</g>', s[st:]):
        depth += 1 if m.group(0) == '<g' else -1
        if depth == 0: return st, st + m.end()
for side in OUTER:
    for piece in re.findall(rf'id="({side}-active-tab-[a-z]+)"', s):
        span = group_span(s, piece)
        if not span or not s.startswith('<g', span[0]): continue
        body = s[span[0]:span[1]]
        extra = ''
        def split(m):
            global n
            r = m.group(0)
            a = {k: float(v) for k, v in re.findall(r'\b(x|y|width|height)="([-\d.]+)"', r)}
            solid_y = a['y'] if OUTER[side] == 'bottom' else a['y'] + 1
            edge_y = a['y'] + a['height'] - 1 if OUTER[side] == 'bottom' else a['y']
            n += 1
            solid = re.sub(r'\by="[-\d.]+"', f'y="{solid_y:g}"', re.sub(r'\bheight="[-\d.]+"', f'height="{a["height"] - 1:g}"', r))
            return solid + (f'<rect class="ColorScheme-ButtonFocus" x="{a["x"]:g}" y="{edge_y:g}" width="{a["width"]:g}" '
                            f'height="1" style="fill:currentColor;opacity:{op:g};stroke:none"/>')
        new_body = re.sub(r'<rect[^>]*ColorScheme-ButtonFocus[^>]*/>', split, body)
        extra = new_body != body
        body = new_body[:-4] + '</g>' if extra else body
        if extra:
            s = s[:span[0]] + body + s[span[1]:]
with open(out, 'wb') as f:
    f.write(gzip.compress(s.encode(), mtime=0))
print(f'{out}: outer row of {n} line pieces at accent {op:g}')
