"""WhiteSur's color variants, rebuilt on the finished (blue) folders.
usage: recolor.py COLOR_SRC_DIR FINISHED_BLUE_DIR OUT_DIR
Each color's icons (red-*, orange-*, ...) are still the old flat folder. For every one, this
takes the finished blue icon of the same name and moves its folder colors, and the light
glow under it, from blue to that color: each blue shade keeps its relation to the old flat
blue (#60c0f0) in hue, saturation and lightness, applied to the color's own flat shade (from
its COLOR-folder.svg). Glyphs and highlights are the blue icon's, unchanged. Links are kept."""
import re, sys, os, colorsys, base64, io, shutil
from PIL import Image
src, blue, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
BLUE_FLAT = '#60c0f0'
def hls(h): r, g, b = (int(h[i:i+2], 16) / 255 for i in (1, 3, 5)); return colorsys.rgb_to_hls(r, g, b)
def hexc(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h % 1, min(1, max(0, l)), min(1, max(0, s)))
    return '#%02x%02x%02x' % tuple(round(v * 255) for v in (r, g, b))
bh, bl, bs = hls(BLUE_FLAT)
MODE = os.environ.get('MODE', 'relative')
# How much of the blue's extra saturation each color takes in relative mode: 1 = all of it,
# 0 = the color's own flat saturation, below 0 = less than that. Matt's picks: the warm
# colors take it, purple half, green a little less than its own (any more glares).
BOOST = {'red': 1, 'orange': 1, 'yellow': 1, 'pink': 1, 'purple': 0.5, 'green': -0.4, 'grey': 0,
         'cyan': 0.5, 'brown': 0.5, 'black': 0}
for kv in os.environ.get('BOOST', '').split(','):
    if '=' in kv: k, v = kv.split('='); BOOST[k] = float(v)
# Lightness offset per color (HLS, -1..1), for colors that glare even unsaturated: green is
# far brighter to the eye than red or blue at the same lightness.
LIGHT = {}
for kv in os.environ.get('LIGHT', '').split(','):
    if '=' in kv: k, v = kv.split('='); LIGHT[k] = float(v)
# Hue shift per color in degrees and a plain saturation factor, for taming a color outright.
HUE = {}; SAT = {}
for env, d in (('HUE', HUE), ('SAT', SAT)):
    for kv in os.environ.get(env, '').split(','):
        if '=' in kv: k, v = kv.split('='); d[k] = float(v)
CUR = None
def shift(stop, flat):
    h, l, s = hls(stop); fh, fl, fs = hls(flat)
    if MODE == 'relative':
        k = BOOST.get(CUR, 1)
        return hexc(fh + (h - bh) + HUE.get(CUR, 0) / 360, fl + (l - bl) + LIGHT.get(CUR, 0), (fs * (1 + k * (s / bs - 1)) if bs else fs) * SAT.get(CUR, 1))
    # absolute: the blue shade's own saturation and lightness, in the color's hue
    # (grey keeps no saturation and gets the blue's lightness pulled toward its own)
    if fs < 0.05:
        return hexc(0, l - bl + fl, 0)
    return hexc(fh + (h - bh), l + (fl - bl) * 0.5, s)
def tint_png(b64, color):
    im = Image.open(io.BytesIO(base64.b64decode(re.sub(r'\s', '', b64)))).convert('RGBA')
    px = [p for p in im.getdata() if p[3] > 40]
    if not px or sum(p[2] for p in px) / len(px) < sum(p[0] for p in px) / len(px) + 60:
        return b64                                  # not the blue glow
    r, g, b = (int(color[i:i+2], 16) for i in (1, 3, 5))
    t = Image.new('RGBA', im.size, (r, g, b, 0)); t.putalpha(im.getchannel('A'))
    buf = io.BytesIO(); t.save(buf, 'PNG', optimize=True); return base64.b64encode(buf.getvalue()).decode()
colors = sorted({f.split('-')[0] for f in os.listdir(src) if re.match(r'^(red|orange|yellow|green|pink|purple|grey)-', f)})
for c in colors:
    CUR = c
    flat = re.search(r'fill="(#[0-9a-fA-F]{3,6})"', open(os.path.join(src, f'{c}-folder.svg')).read()).group(1)
    if len(flat) == 4: flat = '#' + ''.join(ch * 2 for ch in flat[1:])
    glow = None; n = 0
    for f in sorted(os.listdir(src)):
        if not f.startswith(c + '-'): continue
        p = os.path.join(src, f); name = f[len(c) + 1:]
        if os.path.islink(p):
            t = os.readlink(p); dst = os.path.join(out, f)
            if os.path.lexists(dst): os.remove(dst)
            os.symlink(t, dst); continue
        bp = os.path.join(blue, name)
        s = open(os.path.realpath(bp)).read()
        s = re.sub(r'stop-color="(#[0-9a-fA-F]{6})"', lambda m: f'stop-color="{shift(m.group(1), flat)}"', s)
        glow_color = shift('#60c4fb', flat)
        s = re.sub(r'(data:image/png;base64,)([^"]+)', lambda m: m.group(1) + tint_png(m.group(2), glow_color), s)
        open(os.path.join(out, f), 'w').write(s); n += 1
    print(f'{c:7} flat {flat}: {n} icons, front {shift("#3ab8fb", flat)}->{shift("#60c4fb", flat)}, back {shift("#009ef8", flat)}->{shift("#27affa", flat)}')

# KDE's folder colors that WhiteSur only has as one flat folder each (no set): rebuilt from
# the finished folder.svg the same way. folder-blue becomes a link to folder.svg itself.
for c in ('cyan', 'brown', 'black'):
    p = os.path.join(src, f'folder-{c}.svg')
    if not os.path.isfile(p) or os.path.islink(p): continue
    CUR = c
    flat = re.search(r'fill="(#[0-9a-fA-F]{6})"', open(p).read()).group(1)
    s = open(os.path.realpath(os.path.join(blue, 'folder.svg'))).read()
    s = re.sub(r'stop-color="(#[0-9a-fA-F]{6})"', lambda m: f'stop-color="{shift(m.group(1), flat)}"', s)
    s = re.sub(r'(data:image/png;base64,)([^"]+)', lambda m: m.group(1) + tint_png(m.group(2), shift('#60c4fb', flat)), s)
    open(os.path.join(out, f'folder-{c}.svg'), 'w').write(s)
    print(f'{c:7} flat {flat}: folder-{c}.svg')
dst = os.path.join(out, 'folder-blue.svg')
if os.path.lexists(dst): os.remove(dst)
os.symlink('folder.svg', dst)
