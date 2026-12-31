#!/usr/bin/env python3
"""Rebuilds widgets/button.svgz and widgets/lineedit.svgz at another corner radius, keeping
everything else from the standard theme's (default/) versions: the same states, colors and
opacities, the same content margins and hints, the masked button background, the 2 px focus
glow, and the button's drop shadow (heavier below, faint at the sides, none on top).

    make_controls.py RADIUS OUTDIR [TOOLBUTTON_RADIUS [TOOLBUTTON_FOCUS_RADIUS]]      (Breeze: 5)

Corner and edge pieces are always the same size within a state, so the 9-slice frames hold
together. Curves are circular, like Breeze's.
"""
import gzip, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.normpath(os.path.join(HERE, '..', '..', 'desktoptheme', 'default', 'widgets'))
CORNERS = (('topleft', -1, -1), ('topright', 1, -1), ('bottomleft', -1, 1), ('bottomright', 1, 1))
W = 18                      # edge and center length


def f(x):
    return ('%.4f' % x).rstrip('0').rstrip('.')


def inv(x, y, w, h):
    return '<rect x="%s" y="%s" width="%s" height="%s" style="fill:#000000;opacity:0.001"/>' % (f(x), f(y), f(w), f(h))


def paint(cls, op):
    st = 'fill:currentColor' + ('' if op in (None, 1, '1') else ';opacity:%s' % op)
    return ('class="ColorScheme-%s" ' % cls if cls else '') + 'style="%s"' % st


def quarter(cx, cy, r, sx, sy, back=False):
    """Circular quarter around (cx, cy) toward corner (sx, sy): from the horizontal edge point to
    the vertical one, or back."""
    a, b = (cx, cy + sy * r), (cx + sx * r, cy)
    sweep = 1 if sx * sy < 0 else 0
    if back:
        a, b, sweep = b, a, 1 - sweep
    return a, 'A %s,%s 0 0 %d %s,%s' % (f(r), f(r), sweep, f(b[0]), f(b[1]))


def pie(cx, cy, r, sx, sy):
    p, a = quarter(cx, cy, r, sx, sy)
    return 'M %s,%s L %s,%s %s Z' % (f(cx), f(cy), f(p[0]), f(p[1]), a)


def ring(cx, cy, ro, ri, sx, sy):
    p, a = quarter(cx, cy, ro, sx, sy)
    q, b = quarter(cx, cy, ri, sx, sy, back=True)
    return 'M %s,%s %s L %s,%s %s Z' % (f(p[0]), f(p[1]), a, f(q[0]), f(q[1]), b)


class Sheet:
    """Lays out one prefix's nine pieces from a list of layers.

    Layers, from the bottom up, each (kind, cls, opacity, a, b), radii counted from the corner
    curve's center (the tile's inner corner), the tile being T px:
      ('fill', cls, op)          the whole shape (pie of radius `inner`, full edges, center)
      ('ring', cls, op, ro, ri)  band between radii ro and ri; edges get it at the same depth
      ('edgefill', cls, op)      like fill but corners and edges only (no center)
      ('center', cls, op)        center only
    """

    def __init__(self, x, y, T, inner):
        self.x, self.y, self.T, self.inner = x, y, T, inner

    def build(self, prefix, layers, invisible_center=True):
        T, x, y = self.T, self.x, self.y
        xs, ys = (x, x + T, x + T + W), (y, y + T, y + T + W)
        out = []
        for name, sx, sy in CORNERS:
            tx, ty = xs[0] if sx < 0 else xs[2], ys[0] if sy < 0 else ys[2]
            cx, cy = tx + (T if sx < 0 else 0), ty + (T if sy < 0 else 0)
            body = inv(tx, ty, T, T)
            for L in layers:
                kind = L[0]
                if kind in ('fill', 'edgefill'):
                    body += '<path %s d="%s"/>' % (paint(L[1], L[2]), pie(cx, cy, self.inner, sx, sy))
                elif kind == 'ring':
                    body += '<path %s d="%s"/>' % (paint(L[1], L[2]), ring(cx, cy, L[3], L[4], sx, sy))
            out.append('<g id="%s-%s">%s</g>' % (prefix, name, body))
        # edges: (name, tile rect, depth axis) depth measured inward from the outer side
        edges = (('top', xs[1], ys[0], W, T, 'y', 1), ('bottom', xs[1], ys[2], W, T, 'y', -1),
                 ('left', xs[0], ys[1], T, W, 'x', 1), ('right', xs[2], ys[1], T, W, 'x', -1))
        for name, ex, ey, ew, eh, axis, d in edges:
            body = inv(ex, ey, ew, eh)
            for L in layers:
                kind = L[0]
                if kind in ('fill', 'edgefill'):
                    a0, a1 = T - self.inner, T          # depth band from the outer side
                elif kind == 'ring':
                    a0, a1 = T - L[3], T - L[4]
                else:
                    continue
                if axis == 'y':
                    yy = ey + a0 if d > 0 else ey + eh - a1
                    body += '<rect %s x="%s" y="%s" width="%s" height="%s"/>' % (paint(L[1], L[2]), f(ex), f(yy), f(ew), f(a1 - a0))
                else:
                    xx = ex + a0 if d > 0 else ex + ew - a1
                    body += '<rect %s x="%s" y="%s" width="%s" height="%s"/>' % (paint(L[1], L[2]), f(xx), f(ey), f(a1 - a0), f(eh))
            out.append('<g id="%s-%s">%s</g>' % (prefix, name, body))
        body = inv(xs[1], ys[1], W, W)
        for L in layers:
            if L[0] in ('fill', 'center'):
                body += '<rect %s x="%s" y="%s" width="%s" height="%s"/>' % (paint(L[1], L[2]), f(xs[1]), f(ys[1]), f(W), f(W))
        out.append('<g id="%s-center">%s</g>' % (prefix, body))
        return out


def keep_from(src, pred):
    """Top-level-safe copies of the source's hint elements (single tags)."""
    raw = gzip.open(src).read().decode()
    tags = []
    for m in re.finditer(r'<(rect|path)\b[^>]*\bid="([^"]+)"[^>]*/>', raw, re.S):
        if pred(m.group(2)):
            tags.append(re.sub(r'\s+(?:sodipodi|inkscape):[\w-]+="[^"]*"', '', m.group(0)))
    style = re.search(r'<style[^>]*id="current-color-scheme".*?</style>', raw, re.S).group(0)
    return tags, style


def svg(style, defs, body, w, h, r):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" version="1.1">\n'
            '<!-- Generated by wip/themes/make_controls.py (radius %s) from default/ -->\n<defs>\n%s\n</defs>\n%s\n%s\n</svg>\n'
            % (w, h, f(r), '\n'.join(defs), style, '\n'.join(body)))


def button(r, rt=None, rf=None):
    """rt: radius for the tool buttons (flat buttons: close buttons, toolbar icons), default r.
    rf: radius for the tool button focus ring, default rt. The calendar draws its focused day
    with toolbutton-focus around a view-item highlight, so a theme whose tool buttons are rounder
    than its view items gives the ring the view items' radius to keep the two concentric."""
    rt = r if rt is None else rt
    rf = rt if rf is None else rf
    hints, style = keep_from(os.path.join(DEFAULT, 'button.svgz'), lambda i: 'hint' in i)
    body, defs = [], []
    row = lambda i: 400 + i * 60
    R = r
    body += Sheet(0, row(0), R, R).build('normal', [('edgefill', 'Background', '0.001'),
                                                     ('ring', 'Text', '0.2', R, R - 1),
                                                     ('center', 'Background', '0.33')])
    # mask: the whole shape in black (the normal center is stretched under the frame and masked)
    m = Sheet(100, row(0), R, R).build('mask-normal', [('fill', None, None)])
    body += [s.replace('style="fill:currentColor"', 'style="fill:#000000"') for s in m]
    body += Sheet(0, row(1), R, R).build('hover', [('ring', 'Highlight', None, R, R - 1)])
    body += Sheet(0, row(2), R + 2, R).build('focus', [('ring', 'Highlight', '0.33', R + 2, R),
                                                         ('ring', 'Highlight', None, R, R - 1)])
    body += Sheet(0, row(3), R, R).build('pressed', [('fill', 'ButtonBackground', None),
                                                       ('fill', 'Highlight', '0.33'),
                                                       ('ring', 'Highlight', None, R, R - 1)])
    Q = rt
    body += Sheet(100, row(1), Q, Q).build('toolbutton-hover', [('ring', 'Highlight', None, Q, Q - 1)])
    F = rf
    body += Sheet(100, row(2), F + 2, F).build('toolbutton-focus', [('ring', 'Highlight', '0.33', F + 2, F),
                                                                      ('ring', 'Highlight', None, F, F - 1)])
    body += Sheet(100, row(3), Q, Q).build('toolbutton-pressed', [('fill', 'Highlight', '0.33'),
                                                                    ('ring', 'Highlight', None, Q, Q - 1)])
    # Shadow: tiles reach R px under the button and 3 px out. Breeze's falloffs, by distance
    # outside the button: below 0.2 -> 0 over 3 px; sides 0.05 -> 0 over 2.5 px; none on top.
    T = R + 3
    sx0, sy0 = 200, row(0)
    xs, ys = (sx0, sx0 + T, sx0 + T + W), (sy0, sy0 + T, sy0 + T + W)
    BOTTOM = [(0, 0.2), (1 / 3., 0.1), (0.5, 0.047), (1, 0)]       # over 3 px
    SIDE = [(0, 0.05), (1, 0)]                                     # over 2.5 px

    def grad(gid, x1, y1, x2, y2, st):
        defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>'
                    % (gid, f(x1), f(y1), f(x2), f(y2), ''.join('<stop offset="%s" style="stop-color:#000000;stop-opacity:%s"/>' % (f(o), f(a)) for o, a in st)))
        return 'url(#%s)' % gid
    body.append('<g id="shadow-top">%s</g>' % inv(xs[1], ys[0], W, T))
    body.append('<g id="shadow-bottom">%s<rect x="%s" y="%s" width="%s" height="3" style="fill:%s"/></g>'
                % (inv(xs[1], ys[2], W, T), f(xs[1]), f(ys[2] + R), f(W), grad('sh-b', 0, ys[2] + R, 0, ys[2] + R + 3, BOTTOM)))
    body.append('<g id="shadow-left">%s<rect x="%s" y="%s" width="3" height="%s" style="fill:%s"/></g>'
                % (inv(xs[0], ys[1], T, W), f(xs[0]), f(ys[1]), f(W), grad('sh-l', xs[0] + 3, 0, xs[0] + 0.5, 0, SIDE)))
    body.append('<g id="shadow-right">%s<rect x="%s" y="%s" width="3" height="%s" style="fill:%s"/></g>'
                % (inv(xs[2], ys[1], T, W), f(xs[2] + R), f(ys[1]), f(W), grad('sh-r', xs[2] + R, 0, xs[2] + R + 2.5, 0, SIDE)))
    body.append('<g id="shadow-center">%s</g>' % inv(xs[1], ys[1], W, W))
    for name, sx, sy in CORNERS:
        tx, ty = xs[0] if sx < 0 else xs[2], ys[0] if sy < 0 else ys[2]
        cx, cy = tx + (T if sx < 0 else 0), ty + (T if sy < 0 else 0)    # the button's corner curve center
        # elliptical gradient around the curve's center, matching the edges' falloffs
        if sy > 0:
            H, V = R + 1.5, R + 3
            st = [(R / V + o * 3 / V, a) for o, a in BOTTOM]
            st = [(0, 0.2)] + st
        else:
            H, V = R + 2.5, R
            st = [(0, 0.05), (R / H, 0.05), (1, 0)]
        gid = 'sh-' + name
        defs.append('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="matrix(%s 0 0 %s %s %s)">%s</radialGradient>'
                    % (gid, f(H), f(V), f(cx), f(cy), ''.join('<stop offset="%s" style="stop-color:#000000;stop-opacity:%s"/>' % (f(min(o, 1)), f(a)) for o, a in st)))
        # the tile less the button's quarter disc: tile corner -> along the tile to the button's
        # edges -> round the button's curve
        x_out, y_out = cx + sx * (R + 3), cy + sy * (R + 3)
        d = 'M %s,%s L %s,%s L %s,%s L %s,%s %s Z' % (
            f(cx), f(y_out), f(x_out), f(y_out), f(x_out), f(cy), f(cx + sx * R), f(cy),
            quarter(cx, cy, R, sx, sy, back=True)[1])
        body.append('<g id="shadow-%s">%s<path style="fill:url(#%s)" d="%s"/></g>'
                    % (name, inv(min(tx, tx + T), min(ty, ty + T), T, T), gid, d))
    return svg(style, defs, body + hints, 320, 680, r)


def lineedit(r):
    hints, style = keep_from(os.path.join(DEFAULT, 'lineedit.svgz'), lambda i: 'hint' in i)
    body = []
    R = r
    body += Sheet(0, 0, R, R).build('base', [('fill', 'ViewBackground', '0.85'), ('ring', 'Text', '0.2', R, R - 1)])
    body += Sheet(0, 60, R, R).build('hover', [('ring', 'ViewHover', None, R, R - 1)])
    body += Sheet(0, 120, R, R).build('focus', [('ring', 'ViewFocus', None, R, R - 1)])
    body += Sheet(0, 180, R + 2, R).build('focusframe', [('ring', 'ViewFocus', '0.33', R + 2, R),
                                                           ('ring', 'ViewFocus', None, R, R - 1)])
    return svg(style, [], body + hints, 200, 260, r)


def write(path, text):
    with gzip.GzipFile(path, 'wb', 9, mtime=0) as fh:
        fh.write(text.encode())


if __name__ == '__main__':
    r, outdir = float(sys.argv[1]), sys.argv[2]
    rt = float(sys.argv[3]) if len(sys.argv) > 3 else None
    rf = float(sys.argv[4]) if len(sys.argv) > 4 else None
    os.makedirs(outdir, exist_ok=True)
    write(os.path.join(outdir, 'button.svgz'), button(r, rt, rf))
    write(os.path.join(outdir, 'lineedit.svgz'), lineedit(r))
    print('button and lineedit: radius %s -> %s' % (f(r), outdir))
