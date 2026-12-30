#!/usr/bin/env fish
# colloid-sync.fish: gives standard Colloid the same status (tray) icons as Colloid-Light,
# including your own fixes in ~/.local/share/icons/Colloid-Light.
#
# Standard Colloid takes its status icons from Colloid-Dark, which suits a dark top bar but
# not a light Plasma panel. This builds ~/.local/share/icons/Colloid/status as a folder of
# links: every status icon from the system Colloid-Light, then your local fixes on top.
# Your home folder is searched first, so these win over the system's Colloid-Dark icons,
# name for name and size for size, exactly as they do in Colloid-Light.
#
# Includes @2x links for every local folder: at 2x scaling KDE checks those first.
# Also pads your 22 px action-icon fixes (e.g. Kontact's view-pim-*) to 24 px.
#
# Rerun it after adding a fix to Colloid-Light or after a Colloid update. It only touches
# ~/.local/share/icons/Colloid/status, which it rebuilds from scratch.

set sys /usr/share/icons/Colloid-Light/status
set fix ~/.local/share/icons/Colloid-Light/status
set out ~/.local/share/icons/Colloid/status

if not test -d $sys
    echo "Colloid-Light isn't installed in /usr/share/icons" >&2
    exit 1
end

# Fixes for Colloid-Light itself: the popup asks for battery-NNN(-charging)-symbolic at 32 px
# and up, where Colloid only has its 16 px design scaled up (bulky); use its 22 px design.
mkdir -p $fix/32
for l in 000 010 020 030 040 050 060 070 080 090 100
    for c in '' -charging
        ln -sf $sys/22/battery-$l$c.svg $fix/32/battery-$l$c-symbolic.svg
    end
end

# 24 px action icons from your 22 px fixes, the way Breeze makes its 24 px icons: the same
# 22 px glyph on a canvas 1 px bigger on every side. Only files this script made are replaced,
# so a 24 px icon you put there yourself is left alone.
set a22 ~/.local/share/icons/Colloid-Light/actions/22
set a24 ~/.local/share/icons/Colloid-Light/actions/24
if test -d $a22
    mkdir -p $a24
    for f in $a22/*.svg
        set out24 $a24/(basename $f)
        if test -e $out24; and not grep -q 'padded by colloid-sync' $out24
            continue
        end
        python3 -c '
import re, sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
m = re.search(r"<svg\b[^>]*>", s)
tag = m.group(0)
def attr(n):
    a = re.search(r"(?<![-\w:])" + n + r"\s*=\s*[\x22\x27]([^\x22\x27]*)[\x22\x27]", tag)
    return a.group(1) if a else None
def num(v):
    try:
        return float(v.replace("px", "")) if v else None
    except ValueError:
        return None
w, h, vb = num(attr("width")), num(attr("height")), attr("viewBox")
if vb:
    x, y, vw, vh = (float(v) for v in re.split(r"[\s,]+", vb.strip())[:4])
else:
    x, y, vw, vh = 0.0, 0.0, w, h
w, h = w or vw, h or vh
mx, my = vw / w, vh / h
fmt = lambda v: ("%.4f" % v).rstrip("0").rstrip(".")
t = re.sub(r"\s(width|height|viewBox)\s*=\s*[\x22\x27][^\x22\x27]*[\x22\x27]", "", tag)
t = t.replace("<svg", "<svg width=\x22%s\x22 height=\x22%s\x22 viewBox=\x22%s\x22" % (fmt(w + 2), fmt(h + 2), " ".join(fmt(v) for v in (x - mx, y - my, vw + 2 * mx, vh + 2 * my))), 1)
s = s[:m.start()] + t + "\n<!-- padded by colloid-sync from the 22 px icon -->" + s[m.end():]
open(dst, "w", encoding="utf-8").write(s)
' (realpath $f) $out24
        or echo "  couldn't pad "(basename $f) >&2
    end
end

# A plain folder (not a link) in Colloid, rebuilt each time
if test -L $out
    rm $out
end
rm -rf $out

for d in 16 22 24 32 symbolic
    mkdir -p $out/$d
    ln -s $sys/$d/*.svg $out/$d/
    if test -d $fix/$d
        for f in $fix/$d/*.svg
            ln -sfn $f $out/$d/
        end
    end
end

# Colloid also lists status@2x folders (a link to status). At 2x display scaling KDE looks
# in those first, so without a local status@2x the system's (Colloid-Dark's) icons win there.
ln -sfn status ~/.local/share/icons/Colloid/status@2x
for d in ~/.local/share/icons/Colloid-Light/*/
    set d (string trim -r -c / $d)
    if not string match -q '*@2x' $d; and not test -e $d@2x
        ln -s (basename $d) $d@2x
    end
end

# A local index.theme from an earlier attempt would hide these folders; use the system one
if test -f ~/.local/share/icons/Colloid/index.theme
    mv ~/.local/share/icons/Colloid/index.theme ~/.local/share/icons/Colloid/index.theme.unused
    echo "Moved aside ~/.local/share/icons/Colloid/index.theme (the system one is used now)"
end

set broken (find $out $fix -xtype l)
if test (count $broken) -gt 0
    echo "Broken links (their targets are missing):"
    printf '  %s\n' $broken
end

rm -f ~/.cache/icon-cache.kcache
echo "Colloid's status icons now follow Colloid-Light. Restart plasmashell to see them:"
echo "  systemctl --user restart plasma-plasmashell"
