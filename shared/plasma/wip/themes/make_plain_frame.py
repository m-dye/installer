#!/usr/bin/env python3
"""Rounds the corners of the "plain" frame in widgets/frame.svgz (Application Menu's sidebar,
PlasmaComponents Frame and GroupBox). Breeze draws it with square corners, which look clumsy
inside a rounded popup; this gives it corners concentric with the popup: the popup's radius
minus its 4 px content margin. Raised and sunken frames are left alone.

    make_plain_frame.py RADIUS OUT.svgz      (standard theme: 3; Breeze Curved: 9)

Same colors as Breeze's plain frame: a Text 20% border and a ViewBackground 40% fill.
The edges are as thick as the corners, so the 9-slice frame holds together.
"""
import gzip, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', 'desktoptheme', 'default', 'widgets', 'frame.svgz'))
PIECES = ('topleft', 'top', 'topright', 'left', 'center', 'right', 'bottomleft', 'bottom', 'bottomright')


def f(x):
    return ('%.4f' % x).rstrip('0').rstrip('.')


def arc(cx, cy, r, sx, sy, reverse=False):
    """Breeze-shaped quarter curve (control points 1/3 of the radius from the corner), like the panel's."""
    k = r / 3.0
    kx, ky = cx + sx * r, cy + sy * r
    ph, pv = (cx, ky), (kx, cy)
    c1, c2 = (kx - sx * k, ky), (kx, ky - sy * k)
    if reverse:
        ph, pv, c1, c2 = pv, ph, c2, c1
    return ph, 'C %s,%s %s,%s %s,%s' % (f(c1[0]), f(c1[1]), f(c2[0]), f(c2[1]), f(pv[0]), f(pv[1]))


def plain(r):
    N = int(round(r))
    W = 20
    BORDER = 'class="ColorScheme-Text" style="fill:currentColor;opacity:0.2"'
    FILL = 'class="ColorScheme-ViewBackground" style="fill:currentColor;opacity:0.4"'
    inv = lambda x, y, w, h: '<rect x="%s" y="%s" width="%s" height="%s" style="fill:#000000;opacity:0.001"/>' % (f(x), f(y), f(w), f(h))
    rect = lambda x, y, w, h, st: '<rect %s x="%s" y="%s" width="%s" height="%s"/>' % (st, f(x), f(y), f(w), f(h))
    X, Y = 400, 0                       # out of the way of the other frames
    xs, ys = (X, X + N, X + N + W), (Y, Y + N, Y + N + W)
    out = {}
    for name, sx, sy in (('topleft', -1, -1), ('topright', 1, -1), ('bottomleft', -1, 1), ('bottomright', 1, 1)):
        tx, ty = xs[0] if sx < 0 else xs[2], ys[0] if sy < 0 else ys[2]
        cx, cy = tx + (N if sx < 0 else 0), ty + (N if sy < 0 else 0)
        p0, a = arc(cx, cy, N - 1, sx, sy)
        fill = 'M %s,%s L %s,%s %s Z' % (f(cx), f(cy), f(p0[0]), f(p0[1]), a)
        o0, oa = arc(cx, cy, N, sx, sy)
        i0, ia = arc(cx, cy, N - 1, sx, sy, reverse=True)
        ring = 'M %s,%s %s L %s,%s %s Z' % (f(o0[0]), f(o0[1]), oa, f(i0[0]), f(i0[1]), ia)
        out[name] = inv(tx, ty, N, N) + '<path %s d="%s"/><path %s d="%s"/>' % (FILL, fill, BORDER, ring)
    out['top'] = inv(xs[1], ys[0], W, N) + rect(xs[1], ys[0] + 1, W, N - 1, FILL) + rect(xs[1], ys[0], W, 1, BORDER)
    out['bottom'] = inv(xs[1], ys[2], W, N) + rect(xs[1], ys[2], W, N - 1, FILL) + rect(xs[1], ys[2] + N - 1, W, 1, BORDER)
    out['left'] = inv(xs[0], ys[1], N, W) + rect(xs[0] + 1, ys[1], N - 1, W, FILL) + rect(xs[0], ys[1], 1, W, BORDER)
    out['right'] = inv(xs[2], ys[1], N, W) + rect(xs[2], ys[1], N - 1, W, FILL) + rect(xs[2] + N - 1, ys[1], 1, W, BORDER)
    out['center'] = inv(xs[1], ys[1], W, W) + rect(xs[1], ys[1], W, W, FILL)
    return out


def build(r, src=SRC):
    s = gzip.open(src).read().decode()
    pieces = plain(r)
    n = 0
    for name in PIECES:
        # Breeze has some pieces as groups and some as single rects or paths; replace whichever
        i = s.index('id="plain-%s"' % name)
        start = s.rindex('<', 0, i)
        tag_end = s.index('>', i) + 1
        if s[start:start + 2] == '<g' and s[tag_end - 2] != '/':
            end = s.index('</g>', tag_end) + len('</g>')
        else:
            end = tag_end
        s = s[:start] + '<g id="plain-%s">%s</g>' % (name, pieces[name]) + s[end:]
        n += 1
    assert n == 9, n
    return s.replace('</svg>', '<!-- plain-* rebuilt by wip/themes/make_plain_frame.py: radius %s -->\n</svg>' % f(r))


if __name__ == '__main__':
    r, out = float(sys.argv[1]), sys.argv[2]
    data = build(r).encode()
    with gzip.GzipFile(out, 'wb', 9, mtime=0) as fh:
        fh.write(data)
    print('plain frame: radius %s -> %s' % (f(r), out))
