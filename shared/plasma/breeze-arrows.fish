#!/usr/bin/env fish
# Use Breeze's own arrows in another icon theme, and nothing else of Breeze.
#
#   fish breeze-arrows.fish Colloid WhiteSur            every installed theme whose name starts so
#   fish breeze-arrows.fish --remove Colloid WhiteSur   take them out again
#
# For themes laid out as <theme>/actions/<size> (Colloid, WhiteSur and other vinceliuice
# themes). For every arrow icon the installed theme has (arrow-*, go-up/down/next/previous/
# first/last/top/bottom and their variants, pan-*, draw-arrow*) in actions/16, 22, 24, 32
# and symbolic, it puts a link in ~/.local/share/icons/<theme>/actions/<size> to the same
# name in the installed Breeze, if Breeze has it at that size (symbolic maps to Breeze's
# actions/16, where its -symbolic icons live). Themes with -Dark or -dark in their name get
# breeze-dark's, so they're light on dark outside KDE too; in KDE both follow the color
# scheme. The theme's other names that are links to one of these arrows get the same link
# locally, or they'd still resolve to the theme's own file. At 2x and 3x scaling KDE looks in
# actions@2x first, so that gets linked to the local actions folder too.
# Everything else (refresh, home, and so on) stays the theme's own. Local fixes that are real
# files are left alone. Rerun after a Breeze or theme update; nothing under /usr changes.
# (Fluent has its own layout: see wip/icons/fluent/fluent-breeze-arrows.fish.)

set -l sys /usr/share/icons
set -q BREEZE_ARROWS_SYS; and set sys $BREEZE_ARROWS_SYS   # for testing
set -l icons $HOME/.local/share/icons
set -l pattern '^(arrow-|go-(up|down|next|previous|first|last|top|bottom)|pan-(up|down|start|end|left|right)|draw-arrow)'

set -l remove
set -l prefixes
for a in $argv
    if test "$a" = --remove
        set remove 1
    else
        set -a prefixes $a
    end
end
if test (count $prefixes) -eq 0
    echo "usage: fish breeze-arrows.fish [--remove] THEME-PREFIX..." >&2
    exit 1
end
if not test -d $sys/breeze/actions
    echo "Breeze isn't installed in $sys/breeze" >&2
    exit 1
end

set -l found 0
for prefix in $prefixes
    for tdir in $sys/$prefix*/
        set -l theme (basename $tdir)
        test -f $sys/$theme/index.theme; and test -d $sys/$theme/actions; or continue
        set found (math $found + 1)
        set -l breeze $sys/breeze/actions
        string match -qr -- '-[Dd]ark' $theme; and test -d $sys/breeze-dark/actions; and set breeze $sys/breeze-dark/actions
        set -l real_breeze (realpath $breeze)
        set -l summary

        for pair in 16:16 22:22 24:24 32:32 symbolic:16
            set -l tsize (string split : $pair)[1]
            set -l bsize (string split : $pair)[2]
            set -l src $sys/$theme/actions/$tsize
            set -l dst $icons/$theme/actions/$tsize
            test -d $src; or continue

            if test -n "$remove"
                # Only links that lead into Breeze (directly or through local aliases).
                set -l doomed
                for f in $dst/*.svg
                    test -L $f; or continue
                    string match -q -- "$real_breeze/*" (realpath $f 2>/dev/null); and set -a doomed $f
                end
                test -n "$doomed"; and rm $doomed
                test -d $dst; and rmdir $dst 2>/dev/null
                continue
            end

            mkdir -p $dst
            # every file name in the folder once, then the arrow names among them
            set -l all (path basename $src/*.svg)
            set -l n 0
            for name in (string match -r -- "$pattern.*" $all)
                test -e $breeze/$bsize/$name; or continue
                test -e $dst/$name; and not test -L $dst/$name; and continue   # a real local fix
                ln -sfn $breeze/$bsize/$name $dst/$name
                set n (math $n + 1)
            end
            # The theme's aliases that point at an arrow we now take from Breeze: read all of
            # the folder's links once ("name<TAB>target"), then follow chains a few times.
            set -l ours (string match -r -- "$pattern.*" (path basename $dst/*.svg))
            set -l pairs (find $src -maxdepth 1 -type l -name '*.svg' -printf '%f\t%l\n')
            set -l a 0
            for pass in 1 2 3
                set -l more 0
                for pr in $pairs
                    set -l kv (string split \t -- $pr)
                    contains -- $kv[1] $ours; and continue
                    string match -q '*/*' -- $kv[2]; and continue
                    contains -- $kv[2] $ours; or continue
                    ln -s $kv[2] $dst/$kv[1]
                    set -a ours $kv[1]
                    set a (math $a + 1); set more 1
                end
                test $more -eq 0; and break
            end
            test $n -eq 0; and rmdir $dst 2>/dev/null
            set -a summary "$tsize: $n+$a"
        end

        if test -n "$remove"
            rmdir $icons/$theme/actions $icons/$theme 2>/dev/null
            for scale in @2x @3x   # our scaled links, if nothing is left for them to show
                set -l sl $icons/$theme/actions$scale
                test -L $sl; and test (readlink $sl) = actions; and not test -e $sl; and rm $sl
            end
            rmdir $icons/$theme 2>/dev/null
            echo "  $theme: removed"
            continue
        end
        # Scaled folders: the installed theme has actions@2x -> actions; do the same locally.
        for scale in @2x @3x
            test -e $sys/$theme/actions$scale; or continue
            test -d $icons/$theme/actions; or continue
            set -l sl $icons/$theme/actions$scale
            if not test -e $sl; and not test -L $sl
                ln -s actions $sl
            else if test -d $sl; and not test -L $sl
                # a real local folder: link the arrows into it one by one
                for d in $icons/$theme/actions/*/
                    set -l size (basename $d)
                    mkdir -p $sl/$size
                    for f in $d*.svg
                        set -l nm (basename $f)
                        test -e $sl/$size/$nm; or ln -s ../../actions/$size/$nm $sl/$size/$nm
                    end
                end
            end
        end
        echo "  $theme ("(basename (dirname $breeze))"): "(string join ', ' $summary)
    end
end

test $found -eq 0; and echo "No installed theme in $sys starts with: $prefixes" >&2; and exit 1
rm -f $HOME/.cache/icon-cache.kcache
test -n "$remove"; and echo "Removed."; or echo "Done. Restart apps (or log out and in) to see them."
