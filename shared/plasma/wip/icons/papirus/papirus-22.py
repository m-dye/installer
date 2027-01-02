#!/usr/bin/env python3
"""Papirus for KDE: monochrome 22 px folder and device icons.

Papirus's 16 px places and devices are flat, text-colored glyphs, but its 22 px ones are the
full-color folders and drives. KDE asks for 22 px in Dolphin's Places panel, KMail's folder
tree and other sidebars, so those end up colorful next to 16 px-style toolbar icons. Papirus's
own 22 px actions are its 16 px drawings centered on a 22 px canvas; this does the same for
places and devices.

    python3 papirus-22.py            build ~/.local/share/icons/<theme>/22x22/{places,devices}
    python3 papirus-22.py --remove   take them out again

Reads the installed theme in /usr/share/icons (PAPIRUS_SYS overrides, for testing), so rerun
it after a Papirus update. For each of Papirus, Papirus-Dark and Papirus-Light:
  - every 16 px icon is written at 22 px, centered (3 px on each side), same colors;
  - the 16 px folder's links (same-folder aliases) are copied as links;
  - 22 px names that Papirus links to one of those icons get the same link locally, so they
    don't resolve to the colored file inside the installed theme;
  - 22x22@2x and 22x22@3x link to the local 22x22, as in the installed theme.
Each generated file carries a marker comment, so --remove deletes only what this made.
Nothing under /usr changes. A local 22x22/places or devices that is only a link back to the
installed folder (the GNOME annex makes those) is replaced by a real folder.
"""
import os, re, shutil, sys

SYS = os.environ.get('PAPIRUS_SYS', '/usr/share/icons')
LOCAL = os.path.join(os.path.expanduser('~'), '.local/share/icons')
MARK = '<!-- papirus-22: generated from the 16 px icon -->'
CONTEXTS = ('places', 'devices')
SIZE, PAD = 22, 3
remove = '--remove' in sys.argv

def wrap(svg):
    m = re.search(r'<svg\b[^>]*>', svg)
    if not m or '</svg>' not in svg:
        return None
    root = m.group(0)
    xmlns = ' '.join(re.findall(r'xmlns(?::\w+)?="[^"]*"', root)) or 'xmlns="http://www.w3.org/2000/svg"'
    body = svg[m.end():svg.rindex('</svg>')]
    defs = ''.join(re.findall(r'<defs\b.*?</defs>', body, re.S))
    body = re.sub(r'<defs\b.*?</defs>', '', body, flags=re.S).strip()
    vb = re.search(r'viewBox="([^"]*)"', root)
    t = f'translate({PAD},{PAD})'
    if vb:  # map the 16 px viewBox onto the 16 px square
        x, y, w, h = map(float, vb.group(1).replace(',', ' ').split())
        t += f' scale({16 / w:g},{16 / h:g}) translate({-x:g},{-y:g})'
    return (f'<svg {xmlns} width="{SIZE}" height="{SIZE}" version="1.1">\n{MARK}\n'
            f'{defs}\n<g transform="{t}">\n{body}\n</g>\n</svg>\n')

def is_ours(p):
    try:
        with open(p, encoding='utf-8') as f:
            return MARK in f.read(300)
    except OSError:
        return False

for theme in ('Papirus', 'Papirus-Dark', 'Papirus-Light'):
    if not os.path.isdir(os.path.join(SYS, theme)):
        continue
    for ctx in CONTEXTS:
        src = os.path.join(SYS, theme, '16x16', ctx)
        sys22 = os.path.join(SYS, theme, f'{SIZE}x{SIZE}', ctx)
        dst = os.path.join(LOCAL, theme, f'{SIZE}x{SIZE}', ctx)
        if not os.path.isdir(src):
            continue

        if remove:
            if not os.path.isdir(dst) or os.path.islink(dst):
                continue
            ours = {n for n in os.listdir(dst)
                    if not os.path.islink(os.path.join(dst, n)) and is_ours(os.path.join(dst, n))}
            for n in os.listdir(dst):
                p = os.path.join(dst, n)
                if os.path.islink(p) and os.readlink(p) in ours or n in ours:
                    os.remove(p)
            # links to links of ours, now dangling
            for n in os.listdir(dst):
                p = os.path.join(dst, n)
                if os.path.islink(p) and not os.path.exists(p):
                    os.remove(p)
            if not os.listdir(dst):
                os.rmdir(dst)
            continue

        # a local folder that just points back at the installed one: make it real
        if os.path.islink(dst):
            if os.path.realpath(dst) in (os.path.realpath(sys22), os.path.realpath(src)):
                os.remove(dst)
            else:
                print(f'  skipping {dst}: it links somewhere else ({os.readlink(dst)})')
                continue
        os.makedirs(dst, exist_ok=True)

        made = links = 0
        names = set()
        for n in sorted(os.listdir(src)):
            if not n.endswith('.svg'):
                continue
            p, out = os.path.join(src, n), os.path.join(dst, n)
            if os.path.islink(p):
                continue
            if os.path.lexists(out) and not (not os.path.islink(out) and is_ours(out)):
                names.add(n)  # someone else's local icon (e.g. the annex): keep it
                continue
            with open(p, encoding='utf-8') as f:
                w = wrap(f.read())
            if w is None:
                print(f'  could not read {p}')
                continue
            with open(out, 'w', encoding='utf-8') as f:
                f.write(w)
            names.add(n); made += 1

        def add_links(folder):
            global links
            added = True
            while added:  # repeat so chains of aliases resolve
                added = False
                for n in sorted(os.listdir(folder)):
                    p, out = os.path.join(folder, n), os.path.join(dst, n)
                    if not os.path.islink(p) or os.path.lexists(out):
                        continue
                    t = os.readlink(p)
                    if '/' in t or t not in names:
                        continue
                    os.symlink(t, out); names.add(n); links += 1; added = True

        add_links(src)            # the 16 px folder's own aliases
        if os.path.isdir(sys22):  # 22 px names that point at one of ours
            add_links(sys22)

        for scale in ('@2x', '@3x'):
            if not os.path.lexists(os.path.join(SYS, theme, f'{SIZE}x{SIZE}{scale}')):
                continue
            sl = os.path.join(LOCAL, theme, f'{SIZE}x{SIZE}{scale}')
            if not os.path.lexists(sl):
                os.symlink(f'{SIZE}x{SIZE}', sl)
            elif os.path.isdir(sl) and not os.path.islink(sl):
                os.makedirs(os.path.join(sl, ctx), exist_ok=True)
                for n in names:
                    q = os.path.join(sl, ctx, n)
                    if not os.path.lexists(q):
                        os.symlink(f'../../{SIZE}x{SIZE}/{ctx}/{n}', q)
        print(f'  {theme}/{SIZE}x{SIZE}/{ctx}: {made} icons, {links} aliases')

try:
    os.remove(os.path.expanduser('~/.cache/icon-cache.kcache'))
except OSError:
    pass
print('Removed.' if remove else 'Done. Restart apps (or log out and in) to see them.')
