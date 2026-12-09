#!/usr/bin/env bash
# Add the Papirus annex (icons Papirus is missing, mostly for Hylki) to ~/.local/share/icons/Papirus.
# Works on any distro once Papirus itself is installed in /usr/share/icons/Papirus.
# Run as your normal user. Adds and replaces files only; never deletes anything.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
dest="$HOME/.local/share/icons"

if [[ ! -d /usr/share/icons/Papirus ]]; then
    echo "  Papirus isn't installed in /usr/share/icons yet; many annex icons link to it." >&2
    echo "  Installing anyway; those links will work once Papirus is installed." >&2
fi

mkdir -p "$dest"
cp -a "$here/papirus-annex/Papirus" "$dest/"

# Only refresh a cache that already exists, so a stale one can't hide the new icons.
if [[ -f "$dest/Papirus/icon-theme.cache" ]]; then
    gtk-update-icon-cache -qf "$dest/Papirus" || true
fi

echo "  Papirus annex installed in $dest/Papirus"
