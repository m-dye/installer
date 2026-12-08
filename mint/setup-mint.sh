#!/usr/bin/env bash
# Linux Mint: override Mint's own Mint-Y icon themes with the customised copies in
# resources/icons (Mint-Y folders, Papirus for everything else). Run as your normal user (not root).
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"

if [[ $EUID -eq 0 ]]; then
    echo "Run this as your normal user, not root (it writes to your home and calls sudo itself)."
    exit 1
fi

# step "Title" → 0 to run it, 1 to skip; q quits. Enter runs it.
step() {
    echo
    echo "==== $1 ===="
    read -rp "Run this step? [Y/n/q] " reply
    case "${reply,,}" in
        q|quit) echo "==> Aborted."; exit 0 ;;
        n|no) echo "  skipped"; return 1 ;;
        *) return 0 ;;
    esac
}

if step "Papirus icon theme (from its PPA)"; then
    sudo add-apt-repository -y ppa:papirus/papirus-dev
    sudo apt-get update
    sudo apt-get install -y papirus-icon-theme
    # papirus-folders recolours Papirus folders; kept separate so a missing package can't block the theme
    sudo apt-get install -y papirus-folders || echo "  papirus-folders not available from the PPA; skipped."
fi

if step "Custom icons (override Mint-Y with Papirus-based versions)"; then
    # resources/icons holds:
    #  - Mint-Y and its colour variants: folder icons plus links for app and folder names.
    #    Mint-Y's index.theme inherits Papirus, so everything else comes from Papirus.
    #  - Papirus: xsi-* links (the names Mint's XApps ask for) to Papirus's own icons in
    #    /usr/share/icons/Papirus, so Papirus must be installed first.
    mkdir -p "$HOME/.local/share/icons"
    cp -a "$here/resources/icons/." "$HOME/.local/share/icons/"
    # Refresh caches only where a theme already has one, so new icons aren't hidden by a stale one.
    for dir in "$HOME"/.local/share/icons/*/; do
        [[ -f "$dir/icon-theme.cache" ]] && gtk-update-icon-cache -qf "$dir"
    done
    echo "  Installed. These take priority over Mint's own Mint-Y themes in /usr/share/icons."
fi

echo
echo "==> Done. Log out and back in if icons don't update straight away."
