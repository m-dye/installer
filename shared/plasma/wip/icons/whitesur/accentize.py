"""Make WhiteSur's finished folders follow KDE's accent color.
usage: accentize.py SRC_DIR OUT_DIR
The folder's back and front get fill="currentColor" with class ColorScheme-Accent, which KDE
sets to your accent; WhiteSur's shading is kept as translucent overlays on top (the back a little
darker toward the front edge, the front a little lighter toward the bottom), so any accent gets
the same depth. The baked-in folder glow (light blue) becomes a neutral one (black at 35% of its\nstrength); other shadows, highlights and glyphs are unchanged. Links are copied as links."""
import re, sys, os, shutil, base64, io
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out, symlinks=True)
FALLBACK = '#3daee9'   # Breeze's default accent, for apps that don't recolor
SHADOW_ALPHA = 0.35   # WhiteSur's glow is light blue; make it a neutral shadow for any accent
_cache = {}
def neutral(b64):
    if b64 not in _cache:
        im = Image.open(io.BytesIO(base64.b64decode(re.sub(r'\s', '', b64)))).convert('RGBA')
        seen = [px for px in im.getdata() if px[3] > 40]
        r, g, b = (sum(px[i] for px in seen) / max(1, len(seen)) for i in range(3))
        if b < r + 60:          # not the blue folder glow (e.g. an app tile's grey shadow): keep it
            _cache[b64] = b64
            return b64
        a = im.getchannel('A').point(lambda v: int(v * SHADOW_ALPHA))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a)
        buf = io.BytesIO(); sh.save(buf, 'PNG', optimize=True)
        _cache[b64] = base64.b64encode(buf.getvalue()).decode()
    return _cache[b64]
n = 0
for f in sorted(os.listdir(out)):
    p = os.path.join(out, f)
    if os.path.islink(p) or not f.endswith('.svg'): continue
    s = open(p).read()
    grads = {}
    for m in re.finditer(r'(<linearGradient[^>]*id="([^"]+)"[^>]*>)(.*?)</linearGradient>', s, re.S):
        grads[m.group(2)] = (m.group(1), m.group(3))
    tab = next((i for i, (_, st) in grads.items() if '#009ef8' in st), None)
    front = next((i for i, (_, st) in grads.items() if '#3ab8fb' in st), None)
    if not (tab and front): continue
    def overlay(gid, new, stops):
        head = re.sub(r'id="[^"]+"', f'id="{new}"', grads[gid][0])
        return head + stops + '</linearGradient>'
    defs = (overlay(tab, 'accent-tab-shade', '<stop offset="0" stop-color="#000" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity=".03"/>') +
            overlay(front, 'accent-front-shade', '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".16"/>'))
    def split(gid, shade):
        def rep(m):
            e = m.group(0)
            base = e.replace(f'fill="url(#{gid})"', 'fill="currentColor"')
            base = re.sub(r'class="([^"]*)"', r'class="\1 ColorScheme-Accent"', base) if 'class="' in base else base.replace('fill="currentColor"', 'fill="currentColor" class="ColorScheme-Accent"')
            base = re.sub(r'\s(?:color="[^"]*"|style="color:[^"]*")', '', base)
            return base + e.replace(f'fill="url(#{gid})"', f'fill="url(#{shade})"')
        return rep
    s = re.sub(rf'<(?:path|rect)\b[^>]*fill="url\(#{tab}\)"[^>]*/>', split(tab, 'accent-tab-shade'), s)
    s = re.sub(rf'<(?:path|rect)\b[^>]*fill="url\(#{front}\)"[^>]*/>', split(front, 'accent-front-shade'), s)
    rule = '.ColorScheme-Accent{color:%s}' % FALLBACK
    if 'id="current-color-scheme"' in s:
        s = re.sub(r'(<style[^>]*id="current-color-scheme"[^>]*>)', r'\1' + rule, s, count=1)
        s = s.replace('</defs>', defs + '</defs>', 1)
    else:
        s = s.replace('</defs>', defs + f'<style id="current-color-scheme" type="text/css">{rule}</style></defs>', 1)
    s = re.sub(r'(<image[^>]*xlink:href="data:image/png;base64,)([^"]+)', lambda m: m.group(1) + neutral(m.group(2)), s)
    open(p, 'w').write(s); n += 1
print(n, 'folders now follow the accent')
