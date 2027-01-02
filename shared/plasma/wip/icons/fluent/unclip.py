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
clips = {m.group(1): m.group(2) for m in re.finditer(r'<clipPath\b[^>]*\bid="([^"]+)"[^>]*(?<!/)>(.*?)</clipPath>', s, re.S)}
# an empty <clipPath id="x"/> clips everything away; an empty mask does the same
clips.update({m.group(1): '' for m in re.finditer(r'<clipPath\b[^>]*\bid="([^"]+)"[^>]*/>', s)})
used = set()
def rep(m):
    used.add(m.group(1)); return f'mask="url(#mask-{m.group(1)})"'
# Elements that already have a mask can't take a second one: put the clip's mask on a wrapping
# group instead, with the element's transform moved onto it (both are in that space).
def split_masked(s):
    out, i = [], 0
    tag_re = re.compile(r'<(/?)([a-zA-Z]+)\b((?:[^>"]|"[^"]*")*?)(/?)>')
    stack = []        # for open tags: whether we added a wrapper needing an extra </g>
    for m in tag_re.finditer(s):
        out.append(s[i:m.start()]); i = m.end()
        close, name, attrs, selfc = m.groups()
        if close:
            extra = stack.pop() if stack else False
            out.append(m.group(0) + ('</g>' if extra else '')); continue
        cm = re.search(r'\sclip-path="url\(#([^)]+)\)"', attrs)
        wrap = bool(cm and cm.group(1) in clips and re.search(r'\smask="', attrs))
        if wrap:
            used.add(cm.group(1))
            inner = attrs.replace(cm.group(0), '')
            tr = re.search(r'\stransform="[^"]*"', inner); t = ''
            if tr: inner = inner.replace(tr.group(0), ''); t = tr.group(0)
            out.append(f'<g{t} mask="url(#mask-{cm.group(1)})"><{name}{inner}{selfc}>' + ('</g>' if selfc else ''))
        else:
            out.append(m.group(0))
        if not selfc and name not in ('br',):
            stack.append(wrap and not selfc)
    out.append(s[i:]); return ''.join(out)
# Alpha masks as Cairo/GTK export them: mask content (in any color) run through a filter
# that turns every pixel white and keeps its alpha. Qt doesn't run filters inside masks, so
# the content stays dark and the mask hides what it should show. Paint the content white
# directly instead, same result everywhere.
WHITE = re.compile(r'<filter\b[^>]*\bid="([^"]+)"[^>]*>\s*<feColorMatrix\b[^>]*values="\s*0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 1 0\s*"[^>]*/>\s*</filter>')
white = set(WHITE.findall(s))
def whiten(m):
    body = m.group(2)
    for f in white:
        body = body.replace(f' filter="url(#{f})"', '')
    body = re.sub(r'\sfill="(?!none)[^"]*"', ' fill="#fff"', body)
    body = re.sub(r'<(path|rect|circle|ellipse|polygon|use)\b(?![^>]*\sfill=)', r'<\1 fill="#fff"', body)
    body = re.sub(r'\sstroke="(?!none)[^"]*"', ' stroke="#fff"', body)
    return m.group(1) + body + '</mask>'
if white:
    s = re.sub(r'(<mask\b[^>]*>)(.*?)</mask>', lambda m: whiten(m) if any(f'url(#{f})' in m.group(2) for f in white) else m.group(0), s, flags=re.S)
head, sep, rest = s.partition('</defs>')
if sep: s = head + sep + split_masked(rest)
else: s = split_masked(s)
s = re.sub(r'clip-path="url\(#([^)]+)\)"', lambda m: rep(m) if m.group(1) in clips else m.group(0), s)
masks = ''
for cid in sorted(used):
    # a clip shape's own fill and fill-rule don't count for clipping, only clip-rule does
    body = re.sub(r'\s(?:fill|fill-rule|opacity|fill-opacity|stroke|stroke-width|style)="[^"]*"', '', clips[cid])
    body = re.sub(r'\sclip-rule="', ' fill-rule="', body)
    body = re.sub(r'<(path|circle|rect|ellipse|polygon|use)\b', r'<\1 fill="#fff"', body)
    masks += (f'<mask id="mask-{cid}" maskUnits="userSpaceOnUse" x="-100000" y="-100000" width="200000" height="200000">'
              f'{body}</mask>')
if '</defs>' in s: s = s.replace('</defs>', masks + '</defs>', 1)
else: s = re.sub(r'(<svg\b[^>]*>)', r'\1<defs>' + masks.replace('\\', '\\\\') + '</defs>', s, count=1)
# Qt draws the contents of a <mask> or <clipPath> that isn't inside <defs> as if they were
# part of the picture (Inkscape and Cairo files often put them at the top level), which shows
# up as black rectangles. Wrap any such definitions in <defs>.
def in_defs(pos):
    return s.rfind('<defs', 0, pos) > s.rfind('</defs>', 0, pos)
spans = []
for m in re.finditer(r'<(mask|clipPath)\b[^>]*(?<!/)>.*?</\1>', s, re.S):
    if not in_defs(m.start()): spans.append((m.start(), m.end()))
for a, b in reversed(spans):
    s = s[:a] + '<defs>' + s[a:b] + '</defs>' + s[b:]
open(sys.argv[2], 'w').write(s)
print(f'{sys.argv[1]}: {len(used)} clip(s) now masks' + (f', alpha masks painted white' if white else ''))
