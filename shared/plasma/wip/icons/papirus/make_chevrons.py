"""Papirus arrows in Breeze's shape: chevrons instead of shafted arrows, at Papirus's weight.
usage: make_chevrons.py OUT_DIR TEXT_COLOR     (#444444 for Papirus, #dfdfdf for Papirus-Dark)
Writes 16x16, 22x22 and 24x24 actions: go-next/previous/up/down, go-first/last/top/bottom
(chevrons plus a bar, as Breeze draws them), arrow-left/right/up/down and the -double ones.
Breeze's own geometry (chevron angle, spacing, bar) with Papirus's 2 px line instead of
Breeze's 1 px, square ends. 16 px drawn on the 16 px grid; 22 px drawn for 22 (not the 16
px drawing centered, as Papirus does); 24 px is the 22 px drawing centered, as Breeze does."""
import os, sys
out, color = sys.argv[1], sys.argv[2]
STYLE = ('.ColorScheme-Text { color:%s; } .ColorScheme-Highlight { color:#4285f4; } .ColorScheme-NeutralText { color:#ff9800; } '
         '.ColorScheme-PositiveText { color:#4caf50; } .ColorScheme-NegativeText { color:#f44336; }' % color)
def svg(size, body, pad=0):
    g = body if not pad else f'<g transform="translate({pad},{pad})">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" version="1.1">\n <defs>\n'
            f'  <style id="current-color-scheme" type="text/css">\n   {STYLE}\n  </style>\n </defs>\n {g}\n</svg>\n')
LINE = 'fill="none" stroke="currentColor" class="ColorScheme-Text" stroke-width="2" stroke-linecap="butt" stroke-linejoin="miter"'
BAR = 'fill="currentColor" class="ColorScheme-Text"'
def rot(pts, d, c):
    # pts drawn pointing right around centre c; rotate for left/up/down
    out = []
    for x, y in pts:
        dx, dy = x - c, y - c
        if d == 'right': p = (c + dx, c + dy)
        elif d == 'left': p = (c - dx, c + dy)
        elif d == 'down': p = (c - dy, c + dx)
        else: p = (c + dy, c - dx)       # up
        out.append(p)
    return out
def chevron(tipx, c, h, d, size):
    pts = [(tipx - h, c - h), (tipx, c), (tipx - h, c + h)]
    p = rot(pts, d, size / 2)
    return '<path d="M %g,%g %g,%g %g,%g" %s/>' % (*p[0], *p[1], *p[2], LINE)
def bar(x0, x1, y0, y1, d, size):
    pts = rot([(x0, y0), (x1, y1)], d, size / 2)
    xs, ys = sorted([pts[0][0], pts[1][0]]), sorted([pts[0][1], pts[1][1]])
    return '<rect x="%g" y="%g" width="%g" height="%g" %s/>' % (xs[0], ys[0], xs[1] - xs[0], ys[1] - ys[0], BAR)
# geometry per drawing size: (single tip, half-span, double tips, bar x0-x1, bar y0-y1)
G = {16: dict(tip=10.5, h=5, tips=(7, 11), bar=(13, 15), span=(2, 14)),
     22: dict(tip=14.5, h=7, tips=(10, 15), bar=(17, 19), span=(3, 19))}
DIRS = {'next': 'right', 'previous': 'left', 'up': 'up', 'down': 'down'}
ENDS = {'last': 'right', 'first': 'left', 'top': 'up', 'bottom': 'down'}
ARROWS = {'right': 'right', 'left': 'left', 'up': 'up', 'down': 'down'}
def drawings(s):
    g = G[s]; c = s / 2; res = {}
    for n, d in DIRS.items(): res[f'go-{n}'] = chevron(g['tip'], c, g['h'], d, s)
    for n, d in ENDS.items():
        res[f'go-{n}'] = (''.join(chevron(t, c, g['h'], d, s) for t in g['tips'])
                          + bar(*g['bar'], *g['span'], d, s))
    for n, d in ARROWS.items():
        res[f'arrow-{n}'] = chevron(g['tip'], c, g['h'], d, s)
        res[f'arrow-{n}-double'] = ''.join(chevron(t + 1, c, g['h'], d, s) for t in g['tips'])
    return res
for size, draw, pad in ((16, 16, 0), (22, 22, 0), (24, 22, 1)):
    d = os.path.join(out, f'{size}x{size}', 'actions'); os.makedirs(d, exist_ok=True)
    for name, body in drawings(draw).items():
        open(os.path.join(d, name + '.svg'), 'w').write(svg(size, body, pad))
print('written', out)
