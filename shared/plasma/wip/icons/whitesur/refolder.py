"""Put the glyphs of WhiteSur's unfinished folder icons on its finished folder.
usage: refolder.py SRC_DIR OUT_DIR   (reads SRC_DIR/folder.svg as the folder)
An icon is unfinished if it still has the old folder's sheen gradient
(linearGradient946); this works for every color variant. Its old
folder is the first 8 elements (shadow image, Highlight back and front, overlays,
gradient sheen); everything after them is the glyph, copied over unchanged."""
import re, sys, os, shutil
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
folder = open(os.path.join(src, 'folder.svg')).read()
ELEM = r'<(?:image|path|rect|circle|ellipse|g|use|polygon)\b[^>]*?(?:/>|>.*?</(?:g|path)>)'
done = []
for f in sorted(os.listdir(src)):
    p = os.path.join(src, f)
    if os.path.islink(p) or not f.startswith('folder-') or not f.endswith('.svg'):
        continue
    s = open(p).read()
    if 'url(#linearGradient946)' not in s:
        continue
    body = s[s.find('</defs>') + 7: s.rfind('</svg>')]
    els = re.findall(ELEM, body, re.S)
    sheen = next(i for i, e in enumerate(els) if 'url(#linearGradient946)' in e)
    glyph = ''.join(els[sheen + 1:])
    assert glyph, f
    open(os.path.join(out, f), 'w').write(folder[:folder.rfind('</svg>')] + glyph + '</svg>')
    done.append(f)
print(len(done), 'rebuilt:', ' '.join(x[7:-4] for x in done))
