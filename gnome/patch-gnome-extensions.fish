#!/usr/bin/env fish
# Re-applies setup-cachyos.fish's GNOME extension tweaks. Installed to ~/.local/bin and run
# automatically (patch-gnome-extensions.path) whenever extensions are installed or updated,
# including updates GNOME has downloaded but not yet applied; safe to run by hand any time.
# Changes take effect at your next login.
#
# Which extensions get which tweak is listed in ~/.config/patch-gnome-extensions.conf:
#   lock <uuid>     keep running on the lock screen, unless the developer declares session-modes
#   compat <uuid>   declare support for the running GNOME version, unless already declared

set -l conf $HOME/.config/patch-gnome-extensions.conf
test -f $conf; or exit 0
set -l shell (gnome-shell --version | string match -rg '(\d+)')
set -l bases $HOME/.local/share/gnome-shell/extensions $HOME/.local/share/gnome-shell/extension-updates

while read -l rule uuid
    for base in $bases
        set -l meta $base/$uuid/metadata.json
        test -f $meta; or continue
        switch $rule
            case lock
                jq -e 'has("session-modes")' $meta >/dev/null; and continue
                jq '. + {"session-modes": ["user", "unlock-dialog"]}' $meta >$meta.new
                and mv $meta.new $meta
                and echo "$uuid: added lock-screen session mode"
            case compat
                jq -e --arg v $shell '."shell-version" // [] | any(. == $v)' $meta >/dev/null; and continue
                jq --arg v $shell '."shell-version" = ((."shell-version" // []) + [$v])' $meta >$meta.new
                and mv $meta.new $meta
                and echo "$uuid: marked compatible with GNOME $shell"
        end
    end
end <$conf
