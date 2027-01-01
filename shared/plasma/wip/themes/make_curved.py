#!/usr/bin/env python3
"""Builds Breeze Curved: rounder task tiles, and the standard panel/popup background and popup
heading with a larger corner radius to match, so the tiles (6 px in from the panel edge) sit
concentric with the panel.

    make_curved.py [TILE_RADIUS]     (default 7; the panel gets TILE_RADIUS + 6)

Writes into shared/plasma/desktoptheme/breeze-curved/:
  translucent/widgets/panel-background.svgz   fill 66%, no side margins (the panel)
  translucent/widgets/tooltip.svgz, translucent/dialogs/background.svgz   the same with 4 px side margins
  solid/...                                   the same three with fill 100%
  widgets/panel-background, widgets/tooltip,  the solid versions again at the top level, where lookups without the
  dialogs/background                          translucent selector land (otherwise stock Breeze's 7 px shadows)
  widgets/plasmoidheading.svgz                header/footer concentric with the popup fill
  widgets/tasks.svgz                          the task tiles (wip/tasks/make_tasks_outline_stock.py)
  widgets/pager.svgz                          default/'s pager with those same tiles
  widgets/frame.svgz                          plain frame rounded concentric with the popups (make_plain_frame.py)
  widgets/viewitem.svgz                       hover/selected highlights at TILE_RADIUS (make_viewitem.py)
  widgets/button.svgz, widgets/lineedit.svgz  buttons and text fields at TILE_RADIUS - 1, tool buttons at
                                              the panel's radius - 2, the tool button focus ring at TILE_RADIUS
                                              to match the calendar's day highlight (make_controls.py)
  widgets/tabbar.svgz                         Breeze's tab bar with the active-tab line's outer pixel translucent, so
                                              the border under it shows through tinted (make_tabbar.py)

Everything matches the standard default/ files except the radius: same colors and opacities,
the 14 px offset Breeze-style shadow with the same falloff, a blur mask inside the border,
the same content margins and the floating-panel gaps (8 px, 12 px at the bottom).
Corner curves use the same shape as Breeze's (control points 1/3 of the radius from the corner).
"""
import gzip, os, sys

TR = float(sys.argv[1]) if len(sys.argv) > 1 else 7.0  # task tile corner radius
GAP = 6                      # tiles sit 6 px in from the panel's edge
R = TR + GAP                 # panel's outer radius (outside of the border)
N = int(round(R))            # corner tile size: border (1) + fill (R-1)
O = N - 1                    # how far the shadow's corner tiles reach under the panel
T = O + 14                   # shadow corner tile size (14 px of shadow outside)
S = R - 3.8                  # corner radius of the shape casting the shadow (Breeze: 7 -> 3.2)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'desktoptheme', 'breeze-curved'))

def f(x):
    return ('%.4f' % x).rstrip('0').rstrip('.')

COLORS = '''<style id="current-color-scheme" type="text/css">
.ColorScheme-Text { color:#232629; }
.ColorScheme-Background { color:#eff0f1; }
.ColorScheme-ViewText { color:#232629; }
.ColorScheme-ViewBackground { color:#ffffff; }
.ColorScheme-ViewHover { color:#3daee9; }
.ColorScheme-ViewFocus { color:#3daee9; }
.ColorScheme-ButtonText { color:#232629; }
.ColorScheme-ButtonBackground { color:#fcfcfc; }
.ColorScheme-ButtonHover { color:#3daee9; }
.ColorScheme-ButtonFocus { color:#3daee9; }
.ColorScheme-Highlight { color:#3daee9; }
.ColorScheme-HighlightedText { color:#ffffff; }
.ColorScheme-NegativeText { color:#da4453; }
.ColorScheme-PositiveText { color:#27ae60; }
.ColorScheme-NeutralText { color:#f67400; }
</style>'''

def inv(x, y, w, h):
    """Invisible rect that fixes an element's bounds."""
    return '<rect x="%s" y="%s" width="%s" height="%s" style="fill:#000000;opacity:0.001"/>' % (f(x), f(y), f(w), f(h))

def rect(x, y, w, h, cls, op):
    return '<rect class="ColorScheme-%s" style="fill:currentColor;opacity:%s" x="%s" y="%s" width="%s" height="%s"/>' % (cls, op, f(x), f(y), f(w), f(h))

def path(d, cls, op):
    return '<path class="ColorScheme-%s" style="fill:currentColor;opacity:%s" d="%s"/>' % (cls, op, d)

def arc(cx, cy, r, sx, sy, reverse=False, bulge=0.0):
    """Quarter curve around (cx, cy) toward the corner (sx, sy) = (+-1, +-1), Breeze-shaped.
    Returns (start, segment) from the point on the horizontal edge to the one on the vertical
    edge (or the other way round)."""
    k = r / 3.0 - bulge
    cx_, cy_ = cx + sx * r, cy + sy * r           # the sharp corner
    ph = (cx, cy_)                                # on the horizontal edge
    pv = (cx_, cy)                                # on the vertical edge
    c1 = (cx_ - sx * k, cy_)
    c2 = (cx_, cy_ - sy * k)
    if reverse:
        ph, pv, c1, c2 = pv, ph, c2, c1
    return ph, 'C %s,%s %s,%s %s,%s' % (f(c1[0]), f(c1[1]), f(c2[0]), f(c2[1]), f(pv[0]), f(pv[1]))

def pie(cx, cy, r, sx, sy, bulge=0.0):
    p0, seg = arc(cx, cy, r, sx, sy, bulge=bulge)
    return 'M %s,%s L %s,%s %s Z' % (f(cx), f(cy), f(p0[0]), f(p0[1]), seg)

def ring(cx, cy, r1, r2, sx, sy):
    """Band between radius r1 (outer) and r2 (inner)."""
    a0, a = arc(cx, cy, r1, sx, sy)
    b0, b = arc(cx, cy, r2, sx, sy, reverse=True)
    return 'M %s,%s %s L %s,%s %s Z' % (f(a0[0]), f(a0[1]), a, f(b0[0]), f(b0[1]), b)

CORNERS = {'topleft': (-1, -1), 'topright': (1, -1), 'bottomleft': (-1, 1), 'bottomright': (1, 1)}

# ---------------------------------------------------------------- panel / popup background
def frame(fill_op):
    out = []
    X, Y, W = 0, 0, 32                 # frame laid out at (X, Y); edges and center are W long
    x0, x1, x2 = X, X + N, X + N + W   # columns: left corner, middle, right corner
    y0, y1, y2 = Y, Y + N, Y + N + W
    FILL, HI, BORDER = ('Background', fill_op), ('Background', '0.44'), ('Text', '0.2')
    for name, (sx, sy) in CORNERS.items():
        tx = x0 if sx < 0 else x2
        ty = y0 if sy < 0 else y2
        cx = tx + (N if sx < 0 else 0)    # center of curvature: the tile's inner corner
        cy = ty + (N if sy < 0 else 0)
        out.append('<g id="%s">%s%s%s%s</g>' % (name, inv(tx, ty, N, N),
                   path(pie(cx, cy, N - 1, sx, sy), *FILL),
                   path(ring(cx, cy, N - 1, N - 2, sx, sy), *HI),
                   path(ring(cx, cy, N, N - 1, sx, sy), *BORDER)))
    # edges: border on the outer side, then the 1 px highlight inside the fill
    out.append('<g id="top">%s%s%s%s</g>' % (inv(x1, y0, W, N), rect(x1, y0 + 1, W, N - 1, *FILL), rect(x1, y0 + 1, W, 1, *HI), rect(x1, y0, W, 1, *BORDER)))
    out.append('<g id="bottom">%s%s%s%s</g>' % (inv(x1, y2, W, N), rect(x1, y2, W, N - 1, *FILL), rect(x1, y2 + N - 2, W, 1, *HI), rect(x1, y2 + N - 1, W, 1, *BORDER)))
    out.append('<g id="left">%s%s%s%s</g>' % (inv(x0, y1, N, W), rect(x0 + 1, y1, N - 1, W, *FILL), rect(x0 + 1, y1, 1, W, *HI), rect(x0, y1, 1, W, *BORDER)))
    out.append('<g id="right">%s%s%s%s</g>' % (inv(x2, y1, N, W), rect(x2, y1, N - 1, W, *FILL), rect(x2 + N - 2, y1, 1, W, *HI), rect(x2 + N - 1, y1, 1, W, *BORDER)))
    out.append('<g id="center">%s%s</g>' % (inv(x1, y1, W, W), rect(x1, y1, W, W, *FILL)))

    # Blur mask: same tiles, filled inside the border, with the corners' middles bulged 0.75 px
    # toward the border so KWin's whole-pixel blur region covers the fill's edge pixels along
    # the curve (see widen_mask.py); the curves' ends stay level with the edges' mask
    MX = 100
    m = lambda d: '<path style="fill:#000000" d="%s"/>' % d
    mr = lambda x, y, w, h: '<rect style="fill:#000000" x="%s" y="%s" width="%s" height="%s"/>' % (f(x), f(y), f(w), f(h))
    for name, (sx, sy) in CORNERS.items():
        tx = MX + (0 if sx < 0 else N + W)
        ty = 0 if sy < 0 else N + W
        cx = tx + (N if sx < 0 else 0)
        cy = ty + (N if sy < 0 else 0)
        out.append('<g id="mask-%s">%s%s</g>' % (name, inv(tx, ty, N, N), m(pie(cx, cy, N - 1, sx, sy, bulge=0.75))))
    out.append('<g id="mask-top">%s%s</g>' % (inv(MX + N, 0, W, N), mr(MX + N, 1, W, N - 1)))
    out.append('<g id="mask-bottom">%s%s</g>' % (inv(MX + N, N + W, W, N), mr(MX + N, N + W, W, N - 1)))
    out.append('<g id="mask-left">%s%s</g>' % (inv(MX, N, N, W), mr(MX + 1, N, N - 1, W)))
    out.append('<g id="mask-right">%s%s</g>' % (inv(MX + N + W, N, N, W), mr(MX + N + W, N, N - 1, W)))
    out.append('<g id="mask-center">%s%s</g>' % (inv(MX + N, N, W, W), mr(MX + N, N, W, W)))
    return out

SIDE_STOPS = [(0.0, 0.2), (0.08, 0.1937), (0.16, 0.1761), (0.24, 0.1501), (0.32, 0.12), (0.40, 0.09),
              (0.48, 0.0631), (0.56, 0.0414), (0.64, 0.0252), (0.72, 0.0141), (0.80, 0.0071),
              (0.88, 0.0030), (0.94, 0.0011), (1.0, 0.0)]

def stops(lead):
    """The side falloff, starting after `lead` (0..1) of solid 0.2 (for the corner gradients)."""
    s = ['<stop offset="0" style="stop-color:#000000;stop-opacity:0.2"/>'] if lead else []
    for o, a in SIDE_STOPS:
        s.append('<stop offset="%.4f" style="stop-color:#000000;stop-opacity:%.4f"/>' % (lead + o * (1 - lead), a))
    return ''.join(s)

def shadow():
    """Breeze's shadow: 14 px, starting at the panel's bottom edge, 2.8 px in at the sides and
    5.6 px in at the top. Corner tiles reach O px under the panel and are cut along the panel's
    curve (0.25 px inside the border), so no shadow shows through the translucent fill."""
    defs, out = [], []
    SX, SY = 200, 0
    # edges: tile = 14 px outside + O px under the panel, the same thickness as the corner
    # tiles. In-window tooltips draw the shadow as a 9-slice frame whose borders take the
    # edges' thickness, so corners and edges must match or the corners come apart.
    def lin(gid, x1, y1, x2, y2):
        defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>'
                    % (gid, f(x1), f(y1), f(x2), f(y2), stops(0)))
        return 'url(#%s)' % gid
    L = 32
    x, y = SX, SY                                              # shadow-top: panel edge at y+14
    out.append('<g id="shadow-top">%s<rect x="%s" y="%s" width="%s" height="14" style="fill:%s"/></g>'
               % (inv(x, y, L, T), f(x), f(y), L, lin('sg-top', 0, y + 19.6, 0, y + 5.6)))
    y = SY + 30                                                # shadow-bottom: panel edge at y+O
    out.append('<g id="shadow-bottom">%s<rect x="%s" y="%s" width="%s" height="14" style="fill:%s"/></g>'
               % (inv(x, y, L, T), f(x), f(y + O), L, lin('sg-bottom', 0, y + O, 0, y + O + 14)))
    x, y = SX + 40, SY                                         # shadow-left: panel edge at x+14
    out.append('<g id="shadow-left">%s<rect x="%s" y="%s" width="14" height="%s" style="fill:%s"/></g>'
               % (inv(x, y, T, L), f(x), f(y), L, lin('sg-left', x + 16.8, 0, x + 2.8, 0)))
    x = SX + 70                                                # shadow-right: panel edge at x+O
    out.append('<g id="shadow-right">%s<rect x="%s" y="%s" width="14" height="%s" style="fill:%s"/></g>'
               % (inv(x, y, T, L), f(x + O), f(y), L, lin('sg-right', x + O - 2.8, 0, x + O + 11.2, 0)))
    out.append('<g id="shadow-center">%s</g>' % inv(SX + 100, SY, 32, 32))

    # corners, worked out for the bottom-right one (panel in u < O, v < O) and mirrored
    import math
    rr = R - 0.25                       # cut-out radius: just inside the border
    c = O - R                           # center of the panel's corner curve (both axes)
    def bez(t, p):
        a, b, cc, d = p
        mt = 1 - t
        return (mt**3 * a[0] + 3 * mt * mt * t * b[0] + 3 * mt * t * t * cc[0] + t**3 * d[0],
                mt**3 * a[1] + 3 * mt * mt * t * b[1] + 3 * mt * t * t * cc[1] + t**3 * d[1])
    k = rr / 3.0
    P = [(c, c + rr), (c + rr - k, c + rr), (c + rr, c + rr - k), (c + rr, c)]   # bottom edge -> right edge
    pts = [bez(i / 400.0, P) for i in range(401)]
    # keep the part inside the tile (u, v >= 0), with exact crossings
    cut = []
    for (a, b) in zip(pts, pts[1:]):
        if a[0] < 0 <= b[0]:
            t = -a[0] / (b[0] - a[0]); cut.append((0.0, a[1] + t * (b[1] - a[1])))
        if b[0] >= 0 and b[1] >= 0:
            cut.append(b)
        if a[1] >= 0 > b[1]:
            t = a[1] / (a[1] - b[1]); cut.append((a[0] + t * (b[0] - a[0]), 0.0)); break
    for name, (sx, sy) in CORNERS.items():
        top = sy < 0
        tx = SX + 140 + (0 if sx > 0 else T + 4)
        ty = SY + (0 if sy > 0 else T + 4)
        def mp(u, v):   # canonical -> tile, panel toward the inner side of each corner
            return (tx + (u if sx > 0 else T - u), ty + (v if sy > 0 else T - v))
        cxg, cyg = mp(0, -2.8 if top else 2.8)
        gid = 'sg-' + name
        defs.append('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%s" cy="%s" fx="%s" fy="%s" r="%s">%s</radialGradient>'
                    % (gid, f(cxg), f(cyg), f(cxg), f(cyg), f(S + 14), stops(S / (S + 14))))
        sq = [mp(0, 0), mp(T, 0), mp(T, T), mp(0, T)]
        hole = [mp(0, 0)] + [mp(u, v) for u, v in cut]
        d = 'M ' + ' L '.join('%s,%s' % (f(a), f(b)) for a, b in sq) + ' Z M ' + \
            ' L '.join('%s,%s' % (f(a), f(b)) for a, b in hole) + ' Z'
        out.append('<g id="shadow-%s">%s<path style="fill:url(#%s);fill-rule:evenodd" d="%s"/></g>'
                   % (name, inv(min(sq[0][0], sq[2][0]), min(sq[0][1], sq[2][1]), T, T), gid, d))
    return defs, out

def hints(side=4):
    g = lambda v: v if isinstance(v, str) else f(v)
    h = lambda i, x, y, w, hh, col='#ff00ff': '<rect id="%s" x="%s" y="%s" width="%s" height="%s" style="fill:%s"/>' % (i, f(x), f(y), g(w), g(hh), col)
    o = []
    # content margins and insets: unchanged from the standard panel (4 px)
    o += [h('hint-top-margin', 400, 0, 4, 4), h('hint-bottom-margin', 406, 0, 4, 4),
          h('hint-left-margin', 412, 0, side, 4), h('hint-right-margin', 418, 0, side, 4)]  # side may be a string such as '1e-08'
    o += [h('hint-top-inset', 400, 10, 4, '1e-08', '#00ff00'), h('hint-bottom-inset', 406, 10, 4, '1e-08', '#00ff00'),
          h('hint-left-inset', 412, 10, '1e-08', 4, '#00ff00'), h('hint-right-inset', 418, 10, '1e-08', 4, '#00ff00')]
    o += [h('shadow-hint-%s-margin' % s, 400 + 20 * i, 20, 14, 14) for i, s in enumerate(('top', 'bottom', 'left', 'right'))]
    o += [h('shadow-hint-%s-inset' % s, 400 + 20 * i, 40, 10, 10, '#00ff00') for i, s in enumerate(('top', 'bottom', 'left', 'right'))]
    o.append('<rect id="hint-tile-center" x="400" y="60" width="5" height="5" style="fill:#ff6600"/>')
    # thick panels (legacy pieces kept from Breeze)
    o.append('<rect id="thick-center" class="ColorScheme-Background" style="fill:currentColor" x="400" y="80" width="32" height="32"/>')
    o += [h('thick-hint-%s-margin' % s, 440 + 10 * i, 80, 4, 8, '#800080') for i, s in enumerate(('top', 'bottom'))]
    o += [h('thick-hint-%s-margin' % s, 460 + 10 * i, 80, 8, 4, '#800080') for i, s in enumerate(('left', 'right'))]
    # floating panels: gap to the screen edge, 12 px at the bottom, 8 elsewhere
    o.append('<!-- Floating panels: gap to the screen edge (default without these is 8 px). 12 px at the bottom -->')
    o.append('<rect id="floating-center" x="500" y="0" width="4" height="4" style="fill:#000000;opacity:0.001"/>')
    o.append('<rect id="floating-hint-top-margin" x="500" y="6" width="4" height="8" style="fill:#ff00ff;opacity:0.001"/>')
    o.append('<rect id="floating-hint-bottom-margin" x="506" y="6" width="4" height="12" style="fill:#ff00ff;opacity:0.001"/>')
    o.append('<rect id="floating-hint-left-margin" x="512" y="6" width="8" height="4" style="fill:#ff00ff;opacity:0.001"/>')
    o.append('<rect id="floating-hint-right-margin" x="522" y="6" width="8" height="4" style="fill:#ff00ff;opacity:0.001"/>')
    return o

def svg(defs, body, w=560, h=140):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" '
            'xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" version="1.1">\n'
            '<!-- Generated by wip/themes/make_curved.py (radius %s) -->\n<defs>\n%s\n%s\n</defs>\n%s\n</svg>\n'
            % (w, h, f(R), COLORS, '\n'.join(defs), '\n'.join(body)))

def panel(fill_op, side=4):
    """side: left/right content margin. The panel itself uses 0, since Plasma adds 4 px of
    spacing at its ends anyway (last task tile 8 px from the end instead of 12); tooltips and
    dialogs keep 4."""
    d, s = shadow()
    return svg(d, frame(fill_op) + s + hints(side))

# ---------------------------------------------------------------- popup heading
def heading():
    """Header and footer, 1 px in from the popup's outer edges so its border shows, corners
    concentric with the popup's fill (radius N-1, N px in)."""
    BG, LINE = ('Background', '0.33'), ('Text', '0.2')
    W = 32
    o = ['<path id="hint-stretch-borders" d="m-7-7h5v5h-5z" opacity=".6"/>',
         '<path id="hint-top-margin" d="m233 12h4v6h-4z" fill="#f0f"/>',
         '<path id="hint-bottom-margin" d="m233 38h4v6h-4z" fill="#f0f"/>',
         '<path id="hint-right-margin" d="m245 26h6v4h-6z" fill="#f0f"/>',
         '<path id="hint-left-margin" d="m219 26h6v4h-6z" fill="#f0f"/>']
    # header: rounded on top; bottom row 6 px tall: 5 px fill + the 1 px separator
    X, Y = 0, 0
    xs = (X, X + N, X + N + W)
    ys = (Y, Y + N, Y + N + W)
    for name, sx in (('topleft', -1), ('topright', 1)):
        tx = xs[0] if sx < 0 else xs[2]
        cx = tx + (N if sx < 0 else 0)
        o.append('<g id="header-%s">%s%s</g>' % (name, inv(tx, ys[0], N, N), path(pie(cx, ys[0] + N, N - 1, sx, -1), *BG)))
    o.append('<g id="header-top">%s%s</g>' % (inv(xs[1], ys[0], W, N), rect(xs[1], ys[0] + 1, W, N - 1, *BG)))
    o.append('<g id="header-left">%s%s</g>' % (inv(xs[0], ys[1], N, W), rect(xs[0] + 1, ys[1], N - 1, W, *BG)))
    o.append('<g id="header-center">%s%s</g>' % (inv(xs[1], ys[1], W, W), rect(xs[1], ys[1], W, W, *BG)))
    o.append('<g id="header-right">%s%s</g>' % (inv(xs[2], ys[1], N, W), rect(xs[2], ys[1], N - 1, W, *BG)))
    for name, x, w, fx, fw in (('bottomleft', xs[0], N, xs[0] + 1, N - 1), ('bottom', xs[1], W, xs[1], W), ('bottomright', xs[2], N, xs[2], N - 1)):
        o.append('<g id="header-%s">%s%s%s</g>' % (name, inv(x, ys[2], w, 6), rect(fx, ys[2], fw, 5, *BG), rect(fx, ys[2] + 5, fw, 1, *LINE)))
    # footer: separator on top, rounded at the bottom
    X = 100
    xs = (X, X + N, X + N + W)
    ys = (0, 6, 6 + W)
    for name, x, w, fx, fw in (('topleft', xs[0], N, xs[0] + 1, N - 1), ('top', xs[1], W, xs[1], W), ('topright', xs[2], N, xs[2], N - 1)):
        o.append('<g id="footer-%s">%s%s%s</g>' % (name, inv(x, ys[0], w, 6), rect(fx, ys[0], fw, 1, *LINE), rect(fx, ys[0] + 1, fw, 5, *BG)))
    o.append('<g id="footer-left">%s%s</g>' % (inv(xs[0], ys[1], N, W), rect(xs[0] + 1, ys[1], N - 1, W, *BG)))
    o.append('<g id="footer-center">%s%s</g>' % (inv(xs[1], ys[1], W, W), rect(xs[1], ys[1], W, W, *BG)))
    o.append('<g id="footer-right">%s%s</g>' % (inv(xs[2], ys[1], N, W), rect(xs[2], ys[1], N - 1, W, *BG)))
    for name, sx in (('bottomleft', -1), ('bottomright', 1)):
        tx = xs[0] if sx < 0 else xs[2]
        cx = tx + (N if sx < 0 else 0)
        o.append('<g id="footer-%s">%s%s</g>' % (name, inv(tx, ys[2], N, N), path(pie(cx, ys[2], N - 1, sx, 1), *BG)))
    o.append('<g id="footer-bottom">%s%s</g>' % (inv(xs[1], ys[2], W, N), rect(xs[1], ys[2], W, N - 1, *BG)))
    return svg([], o, 260, 60)

def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with gzip.GzipFile(p, 'wb', 9, mtime=0) as fh:
        fh.write(text.encode())

def link(rel, target):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.lexists(p):
        os.remove(p)
    os.symlink(target, p)

def tiles():
    """Task tiles at radius TR from the task generator, and the pager with the same pieces."""
    import re, subprocess, tempfile
    plasma = os.path.normpath(os.path.join(HERE, '..', '..'))
    default = os.path.join(plasma, 'desktoptheme', 'default', 'widgets')
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'src.svg')
        open(src, 'wb').write(gzip.open(os.path.join(default, 'tasks.svgz')).read())
        out = os.path.join(tmp, 'tasks.svg')
        subprocess.run([sys.executable, os.path.join(plasma, 'wip', 'tasks', 'make_tasks_outline_stock.py'),
                        src, out, f(TR)], check=True, stdout=subprocess.DEVNULL)
        tasks = open(out).read()
    write('widgets/tasks.svgz', tasks)
    # pager: replace default's normal/hover/active pieces with the horizontal task pieces
    # (the active desktop uses the active window's "focus" look)
    pager = gzip.open(os.path.join(default, 'pager.svgz')).read().decode()
    n = 0
    for state, src_state in (('normal', 'normal'), ('hover', 'hover'), ('active', 'focus')):
        for piece in ('topleft', 'top', 'topright', 'left', 'center', 'right', 'bottomleft', 'bottom', 'bottomright'):
            new = re.search(r'<g id="%s-%s">.*?</g>' % (src_state, piece), tasks, re.S).group(0)
            new = new.replace('id="%s-%s"' % (src_state, piece), 'id="%s-%s"' % (state, piece), 1)
            pager, k = re.subn(r'<g id="%s-%s">.*?</g>' % (state, piece), lambda m: new, pager, count=1, flags=re.S)
            n += k
    assert n == 27, n
    write('widgets/pager.svgz', pager)

def plain_frame():
    """Plain frame (Application Menu's sidebar etc.) concentric with the popup: its radius less the 4 px margin."""
    import subprocess
    out = os.path.join(OUT, 'widgets', 'frame.svgz')
    subprocess.run([sys.executable, os.path.join(HERE, 'make_plain_frame.py'), f(R - 4), out], check=True, stdout=subprocess.DEVNULL)

def viewitem():
    """Highlights for hovered and selected items, at the tiles' radius."""
    import subprocess
    out = os.path.join(OUT, 'widgets', 'viewitem.svgz')
    subprocess.run([sys.executable, os.path.join(HERE, 'make_viewitem.py'), f(TR), out], check=True, stdout=subprocess.DEVNULL)

def controls():
    """Buttons and text fields: a little rounder than Breeze's 5 px, a little less than the tiles.
    Tool buttons get the popup's radius less 2 (as in Breeze: 7 and 5), since Plasma puts the
    notification close button flush in the popup's corner."""
    import subprocess
    subprocess.run([sys.executable, os.path.join(HERE, 'make_controls.py'), f(TR - 1), os.path.join(OUT, 'widgets'), f(R - 2), f(TR)], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, os.path.join(HERE, 'make_tabbar.py'), os.path.join(OUT, 'widgets', 'tabbar.svgz')], check=True, stdout=subprocess.DEVNULL)

if __name__ == '__main__':
    tiles()
    plain_frame()
    viewitem()
    controls()
    for sel, fill in (('translucent', '0.66'), ('solid', '1')):
        write(sel + '/widgets/panel-background.svgz', panel(fill, '1e-08'))
        for rel in ('/widgets/tooltip.svgz', '/dialogs/background.svgz'):
            p = os.path.join(OUT, sel + rel)
            if os.path.islink(p):
                os.remove(p)
            write(sel + rel, panel(fill))
    # Also at the top level, as stock Breeze has them. Anything that looks these up without the
    # "translucent" selector (Plasma only sets it while it sees a blur effect) would otherwise fall
    # back to stock Breeze and get its 7 px shadows, e.g. the docked panel's shadow corners.
    write('widgets/panel-background.svgz', panel('1', '1e-08'))
    write('widgets/tooltip.svgz', panel('1'))
    write('dialogs/background.svgz', panel('1'))
    write('widgets/plasmoidheading.svgz', heading())
    print('Breeze Curved: task tiles %s px, panel %s px, shadow corner tiles %d px -> %s' % (f(TR), f(R), T, OUT))
