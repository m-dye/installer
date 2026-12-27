#!/usr/bin/env python3
"""Bulges the rounded corners of a panel/popup blur mask a little toward the border.

KWin's blur region is made of whole pixels (those at least half covered by the mask). With
the mask's corners following the fill's curve exactly, pixels along the curve that the fill
only partly covers were left out of the blur, and the sharp background showed through them as
dark, jagged dots on high-contrast backgrounds, made worse by Better Blur's refraction.

A first try moved the whole corner half a pixel out. That also moved the ends of the curve,
where they meet the straight edges, closer to the outside than the edge pieces' mask, and at
fractional scaling that rounded up to a row of blurred pixels past the border near each
corner. So this keeps the curve's ends exactly where the edges' mask is (1 px in) and only
pushes its middle out, by bringing the control points BULGE px toward the corner (0.75 px:
the curve's middle moves about 0.4 px out along the diagonal).

    widen_mask.py FILE.svgz...        (edits in place; run once per file)
"""
import gzip, re, sys

BULGE = 0.75      # px the control points move toward the corner

def f(x):
    return ('%.4f' % x).rstrip('0').rstrip('.')

def widen(s):
    n = 0
    for corner, (sx, sy) in (('topleft', (-1, -1)), ('topright', (1, -1)), ('bottomleft', (-1, 1)), ('bottomright', (1, 1))):
        k = s.index('id="mask-%s"' % corner)
        a = s.rindex('<', 0, k)
        e = s.index('</g>', k)
        g = s[a:e]
        # the corner's tile comes from its invisible bounding rect; the black path is the pie
        rx, ry, rw = (float(re.search(r'\b%s="(-?[\d.]+)"' % k_, re.search(r'<rect\b[^>]*>', g).group(0)).group(1)) for k_ in ('x', 'y', 'width'))
        m = re.search(r'<path\b[^>]*style="fill:#000000"[^>]*\sd="([^"]+)"', g)
        r = rw - 1                                      # the mask stops 1 px in, at the fill
        cx = rx + rw if sx < 0 else rx                  # the tile's inner corner
        cy = ry + rw if sy < 0 else ry
        old = m.group(1)
        if 'L' in old:
            raise SystemExit('mask-%s already widened' % corner)
        k3 = r / 3.0 - BULGE
        kx, ky = cx + sx * r, cy + sy * r               # the sharp corner
        d = 'M %s,%s L %s,%s C %s,%s %s,%s %s,%s Z' % (
            f(cx), f(cy), f(cx), f(ky), f(kx - sx * k3), f(ky), f(kx), f(ky - sy * k3), f(kx), f(cy))
        g2 = g[:m.start(1)] + d + g[m.end(1):]
        s = s[:a] + g2 + s[e:]
        n += 1
    assert n == 4
    return s

for path in sys.argv[1:]:
    s = gzip.open(path).read().decode()
    s = widen(s)
    with gzip.GzipFile(path, 'wb', 9, mtime=0) as fh:
        fh.write(s.encode())
    print('widened mask corners:', path)
