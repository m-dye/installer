#!/usr/bin/env fish
# Use Breeze's own arrows in Fluent, and nothing else of Breeze.
#
#   fish fluent-breeze-arrows.fish      then   fish fluent-link.fish
#
# Fluent's arrows are close to Breeze's, so the arrows some widgets hard-code don't clash;
# this makes them Breeze's exactly. For every arrow icon the installed Fluent base has
# (arrow-*, go-up/down/next/previous/first/last/top/bottom and their variants, pan-*,
# draw-arrow*, in 16, 22, 24 and 32 px actions and in symbolic/actions), it puts a link in
# ~/.local/share/icons/.Fluent-base/ to the same name in the installed Breeze, if Breeze
# has it at that size: symbolic/actions maps to Breeze's actions/16, where its -symbolic
# icons live. Fluent's other names that are links to one of these arrows get the same link
# locally, or they'd still resolve to Fluent's file. Everything else (refresh, home, and
# so on) stays Fluent. Rerun after a Breeze or Fluent update; nothing under /usr changes.
#
# Undo: fish fluent-breeze-arrows.fish --remove

set -l sys /usr/share/icons
set -q FLUENT_SYS; and set sys $FLUENT_SYS   # for testing
set -l fluent $sys/.Fluent-base
set -l breeze $sys/breeze/actions
set -l base $HOME/.local/share/icons/.Fluent-base
set -l pattern '^(arrow-|go-(up|down|next|previous|first|last|top|bottom)|pan-(up|down|start|end|left|right)|draw-arrow)'

if not test -d $fluent; or not test -d $breeze
    echo "Needs both Fluent ($fluent) and Breeze ($breeze) installed."
    exit 1
end

set -l remove (contains -- --remove $argv; and echo 1)

for pair in 16:16 22:22 24:24 32:32 symbolic:16
    set -l fdir (string split : $pair)[1]
    set -l bdir (string split : $pair)[2]
    set -l src $fluent/$fdir/actions
    set -l dst $base/$fdir/actions
    test -d $src; or continue

    if test -n "$remove"
        # Only links that lead into Breeze (directly or through local aliases); never your
        # other fixes.
        set -l real_breeze (realpath $breeze)
        set -l doomed
        for f in $dst/*.svg
            test -L $f; or continue
            string match -q -- "$real_breeze/*" (realpath $f 2>/dev/null); and set -a doomed $f
        end
        test -n "$doomed"; and rm $doomed
        continue
    end

    mkdir -p $dst
    set -l n 0
    for f in $src/*.svg
        set -l name (basename $f)
        string match -qr -- $pattern $name; or continue
        test -e $breeze/$bdir/$name; or continue
        if test -e $dst/$name; and not test -L $dst/$name
            continue        # a real local fix: leave it
        end
        ln -sfn $breeze/$bdir/$name $dst/$name
        set n (math $n + 1)
    end
    # Fluent aliases that point at an arrow we now take from Breeze.
    set -l a 0
    for pass in 1 2 3
        for f in $src/*.svg
            test -L $f; or continue
            set -l name (basename $f)
            test -e $dst/$name; and continue
            set -l t (readlink $f)
            string match -q '*/*' -- $t; and continue
            if test -L $dst/$t
                ln -s $t $dst/$name
                set a (math $a + 1)
            end
        end
    end
    echo "  $fdir/actions: $n Breeze arrows, $a aliases"
end

rm -f $HOME/.cache/icon-cache.kcache
test -n "$remove"; and echo "Removed. Run fluent-link.fish if folders are now empty."; or echo "Done. Now run fluent-link.fish so the themes pick them up."
