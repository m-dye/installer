#!/usr/bin/env fish
# Link local Fluent fixes into every installed Fluent theme.
#
#   fish fluent-link.fish
#
# Fixes live in ~/.local/share/icons/.Fluent-base, laid out like the installed
# /usr/share/icons/.Fluent-base (scalable/apps/firefox.svg and so on). The visible themes
# (Fluent, Fluent-dark, Fluent-red-light, ...) link their folders into that hidden base, so
# for each folder the local base has fixes in, and each installed theme whose own copy of
# that folder is the shared base's, this links ~/.local/share/icons/<theme>/<folder> to the
# local one. KDE then finds the fixed files first and everything else in the installed theme.
#
# Colored themes keep some folders as their own recolored copies rather than links into the
# base; those are skipped and listed, since a blue fix would replace their color. Rerun after
# adding fixes or installing another Fluent variant. Nothing outside your home folder changes.

set -l sys /usr/share/icons
set -q FLUENT_SYS; and set sys $FLUENT_SYS   # for testing
set -l base $HOME/.local/share/icons/.Fluent-base
set -l icons $HOME/.local/share/icons

if not test -d $base
    echo "No local fixes yet: $base doesn't exist."
    exit 1
end
if not test -d $sys/.Fluent-base
    echo "Fluent isn't installed in $sys."
    exit 1
end
set -l sysbase (realpath $sys/.Fluent-base)

# Folders that hold fixes, e.g. scalable/apps or 22/actions.
set -l folders
for f in (find $base -mindepth 2 -maxdepth 2 -type d | sort)
    set -a folders (string replace -- "$base/" '' $f)
end

for theme in $sys/Fluent*
    test -f $theme/index.theme; or continue
    set -l name (basename $theme)
    for fixed in $folders
      # At 2x and 3x display scaling KDE looks in 16@2x/places and so on first, and the
      # installed theme has those (pointing at the same shared folders), so they need the
      # same link or the installed icons win.
      set -l size (string split -m1 / -- $fixed)[1]
      set -l sub (string split -m1 / -- $fixed)[2]
      for folder in $fixed $size@2x/$sub $size@3x/$sub
        set -l installed $theme/$folder
        test -e $installed; or continue
        if test (realpath $installed) != $sysbase/$fixed
            echo "  skipped $name/$folder (its own recolored copy)"
            continue
        end
        mkdir -p $icons/$name/(dirname $folder)
        set -l link $icons/$name/$folder
        if test -e $link; and not test -L $link
            echo "  skipped $name/$folder (a real folder is already there)"
            continue
        end
        ln -sfn $base/$fixed $link
        echo "  linked  $name/$folder"
      end
    end
end

rm -f $HOME/.cache/icon-cache.kcache
echo "Done. Restart apps (or log out and in) to see the fixed icons."
