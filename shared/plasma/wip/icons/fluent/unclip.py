"""Make clipped SVG icons draw correctly in KDE.
usage: unclip.py IN.svg OUT.svg

Qt's SVG renderer (Qt 6, used by KDE for icons) doesn't support clip-path: it ignores it
and draws the clipped shapes whole. In Inkscape-made icons that clip blurred glows this
spills blur over the icon's edges, so it looks out of focus (rsvg and Inkscape are fine).
Qt does support masks, so this turns every clipPath into an equivalent mask (its shapes in
white) and every clip-path="url(#x)" into mask="url(#mask-x)". A mask is applied in the same
coordinates as the clip it replaces, so every renderer draws the icon the same."""
import re, sys
s = open(sys.argv[1]).read()
clips = {m.group(1): m.group(2) for m in re.finditer(r'<clipPath\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</clipPath>', s, re.S)}
used = set()
def rep(m):
    used.add(m.group(1)); return f'mask="url(#mask-{m.group(1)})"'
s = re.sub(r'clip-path="url\(#([^)]+)\)"', lambda m: rep(m) if m.group(1) in clips else m.group(0), s)
masks = ''
for cid in sorted(used):
    body = re.sub(r'\s(?:fill|opacity|fill-opacity|stroke|stroke-width|style|clip-rule)="[^"]*"', '', clips[cid])
    body = re.sub(r'<(path|circle|rect|ellipse|polygon|use)\b', r'<\1 fill="#fff"', body)
    masks += (f'<mask id="mask-{cid}" maskUnits="userSpaceOnUse" x="-1000" y="-1000" width="2000" height="2000">'
              f'{body}</mask>')
if '</defs>' in s: s = s.replace('</defs>', masks + '</defs>', 1)
else: s = re.sub(r'(<svg\b[^>]*>)', r'\1<defs>' + masks.replace('\\', '\\\\') + '</defs>', s, count=1)
open(sys.argv[2], 'w').write(s)
print(f'{sys.argv[1]}: {len(used)} clip(s) now masks')
