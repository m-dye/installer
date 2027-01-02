#!/usr/bin/env fish
# Install the Breeze-shaped Papirus arrows into ~/.local/share/icons.
#
#   fish papirus-chevrons.fish            install (rerun after a Papirus update)
#   fish papirus-chevrons.fish --remove   take them out again
#
# For each installed Papirus theme (Papirus, Papirus-Dark, Papirus-Light) this copies the
# chevron arrows into ~/.local/share/icons/<theme>/<size>/actions (16x16, 22x22, 24x24):
# Papirus-Dark gets the light-on-dark set, the others the dark-on-light one. Papirus's other
# names that are links to one of these arrows (go-right, go-next-view, ...) get the same
# link locally, or they'd still resolve to Papirus's own file. At 2x and 3x scaling KDE looks
# in <size>@2x first, so those folders get linked to the local <size> folder too. Nothing
# under /usr changes.

set -l here (status dirname)
set -l sys /usr/share/icons
set -q PAPIRUS_SYS; and set sys $PAPIRUS_SYS   # for testing
set -l icons $HOME/.local/share/icons
set -l remove (contains -- --remove $argv; and echo 1)
set -l names (for f in $here/Papirus/16x16/actions/*.svg; basename $f; end)

for theme in Papirus Papirus-Dark Papirus-Light
    test -d $sys/$theme; or continue
    set -l set $here/Papirus
    test $theme = Papirus-Dark; and set set $here/Papirus-Dark
    for size in 16x16 22x22 24x24
        set -l src $sys/$theme/$size/actions
        test -d $src; or continue
        set -l dst $icons/$theme/$size/actions

        if test -n "$remove"
            test -d $dst; or continue
            # Aliases first (links to one of our arrows), then the arrows themselves.
            for f in $dst/*.svg
                test -L $f; and contains -- (readlink $f) $names; and rm $f
            end
            for n in $names
                test -f $dst/$n; and not test -L $dst/$n; and cmp -s $dst/$n $set/$size/actions/$n; and rm $dst/$n
            end
            continue
        end

        mkdir -p $dst
        cp $set/$size/actions/*.svg $dst/
        set -l a 0
        for pass in 1 2 3
            for f in $src/*.svg
                test -L $f; or continue
                set -l name (basename $f)
                test -e $dst/$name; or test -L $dst/$name; and continue
                set -l t (readlink $f)
                string match -q '*/*' -- $t; and continue
                # points at one of our arrows, directly or through an alias made earlier
                if contains -- $t $names; or test -L $dst/$t
                    ln -s $t $dst/$name
                    set a (math $a + 1)
                end
            end
        end
        # Scaled folders: the installed theme has <size>@2x -> <size>; do the same locally.
        for scale in @2x @3x
            test -e $sys/$theme/$size$scale; or continue
            set -l sl $icons/$theme/$size$scale
            if not test -e $sl; and not test -L $sl
                ln -s $size $sl
            else if test -d $sl; and not test -L $sl
                # a real local folder: link the arrows into it one by one
                mkdir -p $sl/actions
                for f in $dst/*.svg
                    set -l n (basename $f)
                    test -e $sl/actions/$n; or ln -s ../../$size/actions/$n $sl/actions/$n
                end
            end
        end
        echo "  $theme/$size/actions: "(count $names)" arrows, $a aliases"
    end
end

rm -f $HOME/.cache/icon-cache.kcache
test -n "$remove"; and echo "Removed."; or echo "Done. Restart apps (or log out and in) to see them."
