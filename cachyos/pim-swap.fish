#!/usr/bin/env fish
# Swap KDE's mail, calendar and contacts apps: Kontact (KMail, KOrganizer, KAddressBook)
# for Merkuro (Mail, Calendar, Contacts), or back.
#
#   fish pim-swap.fish kontact    switch to Kontact
#   fish pim-swap.fish merkuro    switch to Merkuro
#   fish pim-swap.fish            switch to whichever one isn't installed
#
# Both suites keep their mail, calendars and contacts in Akonadi, which stays installed,
# so your accounts and data carry over; only the apps change. The new suite is installed
# before the old one is removed, so nothing they share is taken out in between.
# kdepim-addons stays either way (it also shows your events in the panel clock's calendar).
# Keep these lists in step with pim_kontact and pim_merkuro in setup-cachyos.fish.

set -l kontact kontact kmail kaddressbook korganizer
set -l merkuro merkuro

function installed
    pacman -Qq $argv >/dev/null 2>&1
end

set -l want (string lower -- "$argv[1]")
if test -z "$want"
    if installed merkuro; and not installed kontact
        set want kontact
    else if installed kontact; and not installed merkuro
        set want merkuro
    else
        echo "Both or neither suite is installed; say which one you want:"
        echo "  fish pim-swap.fish kontact"
        echo "  fish pim-swap.fish merkuro"
        exit 1
    end
end

set -l new
set -l old
set -l name
switch $want
    case kontact
        set new $kontact
        set old $merkuro
        set name Kontact
    case merkuro
        set new $merkuro
        set old $kontact
        set name Merkuro
    case '*'
        echo "Unknown suite '$want'; use kontact or merkuro."
        exit 1
end

read -P "Switch to $name? Installs $new, then removes whichever of $old are installed. [Y/n] " -l reply
switch (string lower -- (string trim -- "$reply"))
    case '' y yes
    case '*'
        echo "Nothing changed."
        exit 0
end

# 1. Install the new suite (a full -Syu, never a partial upgrade).
echo "==> Installing $name"
sudo pacman -Syu --needed $new; or begin
    echo "Install failed; nothing was removed."
    exit 1
end

# 2. Remove the old one, package by package, with dependencies nothing else needs.
# Akonadi and kdepim-runtime are still needed by the new suite, so they stay.
echo "==> Removing the other suite"
for pkg in $old
    installed $pkg; or continue
    sudo pacman -Rns --noconfirm $pkg >/dev/null 2>&1
    and echo "  removed $pkg"
    or echo "  kept    $pkg (still required by something)"
end

# 3. Make the new apps the defaults for mail links, calendar files and contact cards.
echo "==> Default apps"
function set_default --argument-names desktop
    set -l file /usr/share/applications/$desktop
    test -f $file; or return
    for mime in $argv[2..-1]
        xdg-mime default $desktop $mime
    end
    echo "  $desktop"
end
if test $want = kontact
    set_default org.kde.kmail2.desktop x-scheme-handler/mailto message/rfc822
    set_default org.kde.korganizer.desktop text/calendar
    set_default org.kde.kaddressbook.desktop text/vcard text/x-vcard
else
    set_default org.kde.merkuro.mail.desktop x-scheme-handler/mailto message/rfc822
    set_default org.kde.merkuro.calendar.desktop text/calendar
    set_default org.kde.merkuro.contact.desktop text/vcard text/x-vcard
end

echo "==> Done. $name is installed. Pinned launchers for the old apps in your panel or"
echo "    favorites will show as missing; replace them with the new ones."
