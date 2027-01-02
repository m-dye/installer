#!/usr/bin/env fish
# Set up GNOME, COSMIC or KDE Plasma on a no-desktop CachyOS install.
# Run as your normal user from a TTY.

if test (id -u) -eq 0
    echo "Run this as your normal user, not root (it writes to your home and calls sudo itself)."
    exit 1
end

# Files shared with other setups (GNOME launchers, icons, extension patcher, MoreWaita
# recolouring) live in the repo's shared/ folder, next to this script's cachyos/ folder.
set -g shared_dir (path resolve (status dirname)/../shared)

# ─── Helpers ────────────────────────────────────────────────────────────────

# ask "Question?" y|n  → 0 on yes, 1 on no; 'q' aborts the script. Enter takes the default.
function ask --argument-names question default
    set -l hint y/N/q
    test "$default" = y; and set hint Y/n/q
    read -P "$question [$hint] " -l reply
    set reply (string lower -- (string trim -- "$reply"))
    test -z "$reply"; and set reply $default
    switch $reply
        case q quit
            echo "==> Aborted."
            exit 0
        case y yes
            return 0
        case '*'
            return 1
    end
end

function step --argument-names title
    echo
    echo "==== $title ===="
    ask "Run this step?" y; and return 0
    echo "  skipped"
    return 1
end

function aur
    if type -q paru
        paru -S --needed --noconfirm $argv
    else
        echo "  paru not found; can't install: $argv"
        return 1
    end
end

# Removes whichever of the given packages are installed, one at a time,
# so a single package that's still required doesn't block the rest.
# List dependents before what they depend on.
function remove_installed
    for pkg in $argv
        pacman -Qq $pkg >/dev/null 2>&1; or continue
        sudo pacman -Rns --noconfirm $pkg >/dev/null 2>&1
        and echo "  removed $pkg"
        or echo "  kept    $pkg (still required by something)"
    end
end

# Installs whichever of the given packages exist in the repos and reports any that don't,
# so one wrong or renamed package can't stop the whole install.
function install_repo
    sudo pacman -Sy
    set -l avail (pacman -Slq)
    set -l ok
    set -l missing
    for pkg in $argv
        if contains -- $pkg $avail
            set -a ok $pkg
        else
            set -a missing $pkg
        end
    end
    test (count $missing) -gt 0; and echo "  Not in the repos, skipped: $missing"
    sudo pacman -Su --needed --noconfirm $ok
end

# Hides an app launcher for your user: a copy of its .desktop file in ~/.local/share/applications
# with NoDisplay=true and Hidden=true (GNOME honours NoDisplay; Plasma reliably honours Hidden).
# Both go in the [Desktop Entry] group (appending at the end can land in an action group).
function hide_launcher --argument-names src mode
    # NoDisplay only. Hidden=true means "deleted" to KDE: it drops the whole file,
    # NoDisplay included, so the system's visible copy shows instead (GNOME differs).
    # NoDisplay keeps an app out of menus and search, but not out of "Open With";
    # with mode "no-open-with" the file types it claims (MimeType=) are dropped too.
    set -l drop_mime   # empty list: adds nothing to the sed command
    test "$mode" = no-open-with; and set drop_mime -e '/^MimeType=/d'
    mkdir -p $HOME/.local/share/applications
    sed $drop_mime -e '/^NoDisplay=/d' -e '/^Hidden=/d' \
        -e '/^\[Desktop Entry\]/a NoDisplay=true' $src \
        >$HOME/.local/share/applications/(basename $src)
    echo "  hidden "(basename $src)
end

# Prints the PAM service named in one [section] of COSMIC's greetd config (empty if unset).
function cosmic_greeter_service --argument-names section
    for toml in /etc/greetd/cosmic-greeter.toml /etc/cosmic-greeter.toml
        test -f $toml; or continue
        awk -F"[\"']" -v want="[$section]" '/^[[:space:]]*\[/ {sec=$1; gsub(/[[:space:]]/, "", sec)} sec == want && /^[[:space:]]*service[[:space:]]*=/ {print $2; exit}' $toml
        return
    end
end

# Installs GNOME Shell extensions from extensions.gnome.org, choosing the release made for the
# installed GNOME version, and switches them on for your next login. Each argument is an
# extension's exact name, or "Name:ID" to pin one by the number in its extensions.gnome.org
# address (for names that more than one extension uses).
#   keep_on_lock: kept running on the lock screen (no flicker on unlock)
#   force_compat: works on this GNOME but isn't marked for it; installs the newest release
#                 and declares this GNOME version
# Both tweaks are reapplied automatically after updates by patch-gnome-extensions.
function install_gnome_extensions
    set -l keep_on_lock dashcraft
    set -l force_compat gravatar

    set -l shell (gnome-shell --version | string match -rg '(\d+)')
    set -l dest $HOME/.local/share/gnome-shell/extensions
    set -l ego https://extensions.gnome.org
    set -l installed
    set -l installed_names
    set -l rules
    mkdir -p $dest
    for entry in $argv
        set -l parts (string split -m1 : -- $entry)
        set -l name $parts[1]
        set -l lname (string lower -- $name)
        set -l uuid
        if test (count $parts) -eq 2
            set uuid (curl -fsS "$ego/extension-info/?pk=$parts[2]" | jq -r '.uuid // empty')
        else
            set -l q (string escape --style=url -- $name)
            set uuid (curl -fsS "$ego/extension-query/?search=$q&n_per_page=30" \
                | jq -r --arg n $name '[.extensions[] | select(.name | ascii_downcase == ($n | ascii_downcase))][0].uuid // empty')
        end
        if test -z "$uuid"
            echo "  $name: not found on extensions.gnome.org"
            continue
        end
        set -l url (curl -fsS "$ego/extension-info/?uuid=$uuid&shell_version=$shell" | jq -r '.download_url // empty')
        if test -z "$url"; and contains -- $lname $force_compat
            # Newest release, whichever GNOME it was made for; declared compatible below.
            set url (curl -fsS "$ego/extension-info/?uuid=$uuid" | jq -r --arg u $uuid \
                '(.shell_version_map // {}) | to_entries | if length == 0 then empty else
                 (max_by(.value.version) | "/download-extension/\($u).shell-extension.zip?version_tag=\(.value.pk)") end')
            test -n "$url"; and echo "  $name: no release for GNOME $shell; using its newest one"
        end
        if test -z "$url"
            echo "  $name: no release for GNOME $shell yet"
            continue
        end
        set -l zip (mktemp --suffix=.zip)
        rm -rf $dest/$uuid
        mkdir -p $dest/$uuid
        if curl -fsSLo $zip "$ego$url"; and unzip -qo $zip -d $dest/$uuid; and test -f $dest/$uuid/metadata.json
            test -d $dest/$uuid/schemas; and glib-compile-schemas $dest/$uuid/schemas
            contains -- $lname $keep_on_lock; and set -a rules "lock $uuid"
            contains -- $lname $force_compat; and set -a rules "compat $uuid"
            set -a installed $uuid
            set -a installed_names $lname
            echo "  installed $name"
        else
            rm -rf $dest/$uuid
            echo "  $name: download or unpacking failed"
        end
        rm -f $zip
    end
    test (count $installed) -eq 0; and return

    if test (count $rules) -gt 0
        install_extension_patcher $rules
    end

    # Add them to whatever is already switched on (e.g. by cachyos-gnome-settings).
    set -l on (gsettings get org.gnome.shell enabled-extensions | string match -rag "'([^']+)'")
    # Better Tray Icons conflicts with the AppIndicator extension.
    contains -- "better tray icons" $installed_names
    and set on (string match -v '*appindicator*' -- $on)
    for uuid in $installed
        contains -- $uuid $on; or set -a on $uuid
    end
    set -l list "['"(string join "', '" -- $on)"']"
    printf '%s\n' "org.gnome.shell disable-user-extensions false" \
        "org.gnome.shell enabled-extensions $list" | gset_batch
    echo "  Switched on for your next login: "(count $installed)" extension(s)"
end

# Installs gnome/patch-gnome-extensions.fish as ~/.local/bin/patch-gnome-extensions with the
# given rules ("lock <uuid>", "compat <uuid>"), applies them now, and sets up a user service
# that reapplies them whenever extensions are installed or updated.
function install_extension_patcher
    set -l src $shared_dir/gnome/patch-gnome-extensions.fish
    if not test -f $src
        echo "  $src not found; extension tweaks not applied."
        return 1
    end
    set -l units $HOME/.config/systemd/user
    install -Dm755 $src $HOME/.local/bin/patch-gnome-extensions
    mkdir -p $HOME/.config $units/default.target.wants
    printf '%s\n' $argv >$HOME/.config/patch-gnome-extensions.conf

    printf '%s\n' '[Unit]' 'Description=Re-apply GNOME extension tweaks' '' \
        '[Service]' 'Type=oneshot' \
        '# Give an install or update a moment to finish writing its files.' \
        'ExecStartPre=/usr/bin/sleep 3' \
        'ExecStart=%h/.local/bin/patch-gnome-extensions' >$units/patch-gnome-extensions.service
    printf '%s\n' '[Unit]' 'Description=Re-apply GNOME extension tweaks when extensions change' '' \
        '[Path]' \
        'PathChanged=%h/.local/share/gnome-shell/extensions' \
        'PathChanged=%h/.local/share/gnome-shell/extension-updates' \
        'MakeDirectory=yes' '' \
        '[Install]' 'WantedBy=default.target' >$units/patch-gnome-extensions.path
    ln -sf ../patch-gnome-extensions.path $units/default.target.wants/patch-gnome-extensions.path

    $HOME/.local/bin/patch-gnome-extensions | string replace -r '^' '  '
    echo "  Extension tweaks will be reapplied automatically after updates"
end

# Installs shared/maps-to-google.sh as ~/.local/bin/maps-to-google, with a hidden launcher,
# and makes it the default for maps: and geo: links, so addresses in Calendar, Contacts and
# the like open in Google Maps in the browser. Nothing in it is GNOME-specific: other
# desktops and distros want the same (see "Every new setup" in the repo's README).
function install_maps_handler
    set -l src $shared_dir/maps-to-google.sh
    if not test -f $src
        echo "  $src not found; map links left alone."
        return 1
    end
    install -Dm755 $src $HOME/.local/bin/maps-to-google
    # Exec needs the full path: GIO ignores a launcher whose program isn't on its PATH.
    mkdir -p $HOME/.local/share/applications
    printf '%s\n' '[Desktop Entry]' 'Type=Application' 'Name=Google Maps (browser)' \
        "Exec=$HOME/.local/bin/maps-to-google %u" \
        'MimeType=x-scheme-handler/maps;x-scheme-handler/geo;' \
        'NoDisplay=true' >$HOME/.local/share/applications/maps-to-google.desktop
    type -q update-desktop-database; and update-desktop-database $HOME/.local/share/applications 2>/dev/null
    for scheme in maps geo
        # gio mime is what GNOME reads; xdg-mime covers desktops without it.
        if type -q gio
            gio mime x-scheme-handler/$scheme maps-to-google.desktop >/dev/null
        else
            xdg-mime default maps-to-google.desktop x-scheme-handler/$scheme
        end
        or echo "  couldn't set the default for $scheme: links"
    end
    echo "  Map links (maps:, geo:) now open in Google Maps"
end

# Reads "schema key value" lines on stdin and applies them with gsettings.
# From a bare TTY there may be no session bus, so start a throwaway one if needed.
function gset_batch
    set -l bus
    set -q DBUS_SESSION_BUS_ADDRESS; or set bus dbus-run-session --
    env $bus fish -c '
        while read -l schema key value
            gsettings set $schema $key $value
            or echo "  gsettings failed: $schema $key" >&2
        end'
end

# ─── Choose the desktop ─────────────────────────────────────────────────────

echo "Which desktop do you want?"
echo "  1) GNOME"
echo "  2) COSMIC"
echo "  3) KDE Plasma"
set -g de
while test -z "$de"
    read -P "Choose 1, 2 or 3 (q to quit): " -l choice
    switch (string trim -- "$choice")
        case 1
            set de gnome
        case 2
            set de cosmic
        case 3
            set de plasma
        case q Q
            exit 0
    end
end
echo "==> Setting up: $de"

# KDE's two PIM suites; the one you don't pick is removed if it's installed.
set -g pim_kontact kontact kmail kaddressbook korganizer
set -g pim_merkuro merkuro
set -g pim
if test $de = plasma
    echo
    echo "Which mail, calendar and contacts apps?"
    echo "  1) Kontact: KMail, KOrganizer and KAddressBook (full-featured)"
    echo "  2) Merkuro: Merkuro Mail, Calendar and Contacts (newer, simpler)"
    while test -z "$pim"
        read -P "Choose 1 or 2 (q to quit): " -l choice
        switch (string trim -- "$choice")
            case 1
                set pim kontact
            case 2
                set pim merkuro
            case q Q
                exit 0
        end
    end
    echo "==> PIM: $pim"
end

# ─── 1. Snapshot ────────────────────────────────────────────────────────────

if step "Snapshot the root filesystem (kept permanently)"
    # One snapshot of the fresh install, before anything changes. No cleanup algorithm, so
    # Snapper's automatic cleanup never deletes it; only removing it by hand does.
    set -l desc "blank cachyos"
    set -l fstype (findmnt -no FSTYPE /)
    if test "$fstype" != btrfs
        echo "  / is $fstype, not btrfs; nothing to snapshot."
    else if type -q snapper; and sudo snapper -c root list >/dev/null 2>&1
        if sudo snapper -c root list --columns description | string match -q "*$desc*"
            echo "  Snapper already has a '$desc' snapshot; keeping that one."
        else
            sudo snapper -c root create --type single --description $desc --userdata important=yes
            and echo "  Snapper snapshot created: $desc (never cleaned up automatically)"
        end
    else
        set -l dest /.snapshots
        test -d $dest; or set dest ""
        set -l path $dest/blank-cachyos
        if test -e $path
            echo "  $path already exists; keeping that one."
        else
            sudo btrfs subvolume snapshot -r / $path
        end
    end
end

# ─── 2. Clear leftover configs ──────────────────────────────────────────────

echo
echo "==== Clear leftover configs from a previous install ===="
set -l keep \
    $HOME/.config/fish \
    $HOME/.config/1Password \
    $HOME/.config/mozilla \
    $HOME/.local/share/fish \
    $HOME/.local/share/icons \
    $HOME/.local/share/Steam
set -g targets
# Collect what to delete in a folder. A folder holding a kept path further down
# is looked inside rather than deleted whole, so only that path survives.
function collect_purge_targets --argument-names dir
    for item in $dir/* $dir/.*
        contains -- $item $argv[2..]; and continue
        # Claude desktop app: config, data and cache, whatever the folder is called
        string match -qi '*claude*' -- (basename $item); and continue
        if test -d $item; and not test -L $item; and string match -q -- "$item/*" $argv[2..]
            collect_purge_targets $item $argv[2..]
        else
            set -a targets $item
        end
    end
end
for dir in $HOME/.config $HOME/.local/share $HOME/.local/state $HOME/.cache
    collect_purge_targets $dir $keep
end
for f in .gtkrc-2.0 .kde .kde4 .xsettingsd
    test -e $HOME/$f -o -L $HOME/$f; and set -a targets $HOME/$f
end

if test (count $targets) -eq 0
    echo "  Nothing to clear."
else
    printf '  %s\n' (string replace -- $HOME '~' $targets)
    echo "  Kept: ~/.steam, anything named Claude, and "(string join ', ' (string replace -- $HOME '~' $keep))
    if ask "Delete the "(count $targets)" items above? Your home folder isn't in the root snapshot, so this can't be undone." n
        rm -rf -- $targets
        echo "  Done."
    else
        echo "  skipped"
    end
end

# ─── 3. Remove unneeded packages ────────────────────────────────────────────

if step "Remove unneeded packages"
    # From the installer's defaults
    set -l unneeded \
        cachyos-hello cachyos-wallpapers cachyos-micro-settings cachyos-zsh-config \
        alacritty btop duf glances micro vim fsarchiver meld \
        dmraid hdparm lsscsi sg3_utils pavucontrol efitools nfs-utils nilfs-utils \
        libgsf libdvdcss \
        ufw-extras ufw dnsmasq ethtool modemmanager networkmanager-openvpn usb_modeswitch xl2tpd \
        bluez-hid2hci reflector \
        haruna mpv simple-scan skanpage skanlite hylki cantarell-fonts nautilus-open-in-ptyxis \
        cachyos-kde-settings cosmic-initial-setup
    # English Firefox language packs add nothing to an English Firefox.
    set -a unneeded (pacman -Qq | string match 'firefox-i18n-en-*')

    # Apps belonging to the desktops you didn't pick
    set -l kde_apps \
        kate kwrite konsole dolphin-plugins dolphin okular koko gwenview kcalc spectacle ark haruna \
        filelight partitionmanager kolourpaint kamoso krename ghostwriter marknote tokodon ktorrent \
        $pim_kontact $pim_merkuro kdepim-addons plasma-systemmonitor \
        phonon-qt6-vlc vlc
    set -l gnome_apps \
        ptyxis gnome-text-editor gnome-calculator gnome-weather resources gnome-disk-utility baobab \
        papers evince loupe eog snapshot file-roller showtime decibels nautilus sushi \
        gnome-calendar gnome-contacts evolution-data-server malcontent gnome-power-manager gnome-tweaks \
        fragments
    set -l cosmic_apps \
        cosmic-files cosmic-player cosmic-screenshot cosmic-terminal cosmic-term cosmic-text-editor \
        cosmic-edit cosmic-store cosmic-viewer cosmic-monitor

    switch $de
        case gnome
            set -a unneeded $kde_apps $cosmic_apps
        case cosmic
            set -a unneeded $kde_apps $gnome_apps
        case plasma
            # gnome-keyring would take over saved logins from KWallet.
            # poppler-glib only serves GTK apps.
            set -a unneeded $gnome_apps $cosmic_apps gnome-keyring poppler-glib
            # The PIM suite you didn't pick
            if test $pim = kontact
                set -a unneeded $pim_merkuro
            else
                set -a unneeded $pim_kontact
            end
    end

    remove_installed $unneeded

    # Optional: asked one at a time, only if installed. Enter keeps them.
    set -l optional \
        shelly "graphical package manager; overlaps with paru and cachyos-packageinstaller" \
        bluez-obex "sending files over Bluetooth" \
        cpupower "CPU tuning tool; power-profiles-daemon already handles power" \
        hwinfo "hardware report tool"
    for i in (seq 1 2 (count $optional))
        set -l pkg $optional[$i]
        pacman -Qq $pkg >/dev/null 2>&1; or continue
        set -l why $optional[(math $i + 1)]
        ask "  Remove $pkg ($why)?" n; and remove_installed $pkg
    end
end

# ─── 4. Repo packages ───────────────────────────────────────────────────────

if step "Install $de and repo packages"
    # Shared by every desktop
    set -l pkgs \
        networkmanager iwd wpa_supplicant wireless-regdb nss-mdns dnsutils \
        xdg-user-dirs xdg-utils bash-completion accountsservice plocate \
        linux-firmware dmidecode mesa-utils mtools hwdetect xorg-xwayland \
        fprintd fwupd speech-dispatcher bluez bluez-utils \
        inter-font ttf-ibm-plex ttf-ibmplex-mono-nerd ttf-googlesanscode-nerd \
        ffmpeg ffmpegthumbnailer libopenraw gst-plugin-dav1d \
        gstreamer gst-plugins-base gst-plugins-good gst-plugins-bad gst-plugins-ugly \
        gst-libav gst-plugin-pipewire \
        libreoffice-fresh hunspell hunspell-en_us hyphen hyphen-en mythes-en \
        inkscape firefox-adblock-plus \
        fastfetch steam proton-cachyos-native paru cachyos-gaming-meta cachy-update cachyos-settings \
        cachyos-fish-config cachyos-kernel-manager cachyos-packageinstaller

    switch $de
        case gnome
            set -a pkgs \
                gdm gnome-shell gnome-session gnome-settings-daemon gnome-control-center \
                gnome-keyring gnome-backgrounds gnome-tweaks mutter libadwaita libnma \
                xdg-desktop-portal xdg-desktop-portal-gnome xdg-user-dirs-gtk gnome-browser-connector \
                cachyos-gnome-settings adwaita-icon-theme adw-gtk-theme capitaine-cursors \
                poppler-glib \
                gvfs-mtp gvfs-smb gvfs-gphoto2 gvfs-afc gvfs-dnssd \
                ptyxis nautilus sushi tesseract-data-eng gnome-text-editor gnome-calculator \
                gnome-weather resources gnome-disk-utility baobab gnome-power-manager loupe snapshot \
                papers file-roller showtime decibels \
                evolution-data-server gnome-calendar gnome-contacts flatpak \
                fragments gimp libgda6 jq unzip python \
                gnome-menus
        case cosmic
            set -a pkgs \
                cosmic-session cosmic-comp cosmic-panel cosmic-applets cosmic-app-library cosmic-launcher \
                cosmic-bg cosmic-osd cosmic-notifications cosmic-randr cosmic-workspaces \
                cosmic-settings cosmic-settings-daemon cosmic-greeter cosmic-icon-theme cosmic-wallpapers \
                xdg-desktop-portal-cosmic xdg-desktop-portal-gtk gnome-keyring adw-gtk-theme \
                poppler-glib gvfs-mtp \
                cosmic-files cosmic-terminal cosmic-text-editor cosmic-player cosmic-viewer \
                cosmic-screenshot cosmic-monitor \
                thunderbird
        case plasma
            set -a pkgs \
                plasma-desktop plasma-workspace kdeplasma-addons kwin kscreen powerdevil plasma-nm \
                plasma-pa bluedevil plasma-firewall plasma-systemmonitor plasma-thunderbolt \
                plasma-login-manager plymouth-kcm kinfocenter \
                xdg-desktop-portal xdg-desktop-portal-kde plasma-browser-integration \
                kwallet-pam kwalletmanager ksshaskpass kdialog kdeconnect \
                breeze breeze-icons breeze-gtk kde-gtk-config xsettingsd \
                dolphin dolphin-plugins kdegraphics-thumbnailers ffmpegthumbs kio-admin filelight \
                partitionmanager tesseract-data-eng ark \
                konsole kate spectacle kcalc okular gwenview kamoso krename kolourpaint ghostwriter \
                marknote tokodon ktorrent \
                kaccounts-integration kaccounts-providers \
                kdepim-addons \
                vlc vlc-plugins-all phonon-qt6-vlc ttf-opensans \
                git gcc cmake extra-cmake-modules libplasma kauth  # to build Wallpaper Sync
            # The PIM suite you picked
            if test $pim = kontact
                set -a pkgs $pim_kontact
            else
                set -a pkgs $pim_merkuro
            end
    end

    install_repo $pkgs
end

# ─── 5. AUR packages ────────────────────────────────────────────────────────

if step "Install AUR packages (and Flatpaks on GNOME)"
    set -l pkgs 1password-beta ytmdesktop-bin claude-desktop ttf-garamontio-variable \
        ttf-google-sans-flex-variable \
        ttf-geist-variable ttf-geist-mono-variable ttf-geist-serif-variable otf-geist-mono-nerd
    switch $de
        case gnome
            set -a pkgs extension-manager gdm-settings nautilus-open-any-terminal
        case plasma
            set -a pkgs breeze-plus kwin-effects-better-blur-dx plasma6-applets-appgrid-git appmenu-gtk-module-wayland \
                plasma6-wallpapers-blurredwallpaper
    end
    aur $pkgs

    # Colloid icons and cursors, each on its own and falling back to the -git package
    # if the release package isn't available.
    if test $de = plasma
        for pkg in colloid-icon-theme colloid-cursors
            aur $pkg
            or begin
                echo "  $pkg failed; trying $pkg-git instead."
                aur $pkg-git
            end
        end
    end

    # Klassy on its own, so a failure here can't stop the packages above.
    # Prefer the prebuilt klassy-bin; if it fails (its download from openSUSE's
    # servers sometimes breaks), build klassy from source instead. The two
    # conflict, so an existing install is only ever updated, never swapped.
    if test $de = plasma
        if pacman -Q klassy-bin >/dev/null 2>&1
            aur klassy-bin
            or echo "  Couldn't update klassy-bin; keeping the installed version."
        else if pacman -Q klassy >/dev/null 2>&1
            aur klassy
        else
            aur klassy-bin
            or begin
                echo "  klassy-bin failed; building klassy from source instead."
                aur klassy
            end
        end
    end

    if test $de = gnome
        if type -q flatpak
            # System-wide installs; sudo because there's no graphical password prompt in a TTY.
            sudo flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
            # From Flathub: Sticky Notes, GTasks (Google Tasks through GNOME Online Accounts)
            echo "  Installing Sticky Notes and GTasks from Flathub..."
            sudo flatpak install --system --noninteractive flathub \
                com.vixalien.sticky io.github.rafatosta.gtasks
            or echo "  Flathub install failed; try again later with: flatpak install flathub com.vixalien.sticky io.github.rafatosta.gtasks"
            # Hylki isn't on Flathub: from its developer's repo, runtime from Flathub
            echo "  Installing Hylki..."
            sudo flatpak install --system --noninteractive \
                --from https://hylki.hyprlab.co/flatpak/co.hyprlab.Hylki.flatpakref
            or echo "  Hylki install failed."
        else
            echo "  flatpak not found; can't install Sticky Notes, GTasks or Hylki."
        end
    end
end

# ─── 6. Display manager ─────────────────────────────────────────────────────

if step "Enable the login screen"
    set -l dm (switch $de; case gnome; echo gdm; case cosmic; echo cosmic-greeter; case plasma; echo plasmalogin; end)
    for other in gdm cosmic-greeter plasmalogin sddm greetd lightdm ly
        test $other = $dm; or sudo systemctl disable $other.service >/dev/null 2>&1
    end
    sudo systemctl enable $dm.service

    # COSMIC's greetd config starts the greeter under its own PAM service (greetd-greeter),
    # which no package ships; the CachyOS installer writes it, a no-desktop install doesn't.
    # Without it greetd can't start the greeter and boot stops at the splash screen.
    if test $de = cosmic
        set -l greeter_svc (cosmic_greeter_service default_session)
        test -n "$greeter_svc"; or set greeter_svc greetd-greeter  # greetd's default
        if not test -f /etc/pam.d/$greeter_svc; and not test -f /usr/lib/pam.d/$greeter_svc
            printf '%s\n' '#%PAM-1.0' \
                'auth       required     pam_permit.so' \
                'account    include      system-local-login' \
                'session    include      system-local-login' | sudo tee /etc/pam.d/$greeter_svc >/dev/null
            echo "  Created PAM service for the greeter: $greeter_svc"
        else
            echo "  Greeter PAM service $greeter_svc already exists"
        end
    end

    # Some cosmic-greeter packages create the greeter's system account already expired,
    # so greetd can't start it and crash-loops at boot. Make sure it never expires.
    if test $de = cosmic; and id cosmic-greeter >/dev/null 2>&1
        sudo chage -E -1 -M -1 -I -1 cosmic-greeter
        sudo faillock --user cosmic-greeter --reset 2>/dev/null
        echo "  cosmic-greeter account set to never expire"
    end
end

# ─── 7. Login: password, then fingerprint ───────────────────────────────────
# Password at login unlocks the keyring (KWallet on Plasma); fingerprint works for the
# lock screen, sudo and polkit. GDM and Plasma already behave this way at the login and
# lock screens; COSMIC needs the extra setup below.

if step "Password at login, fingerprint for lock screen, sudo and polkit"
    set -l fp 'auth       sufficient   pam_fprintd.so'

    # Nothing shared by every login path should ask for a fingerprint.
    for f in /etc/pam.d/system-auth /etc/pam.d/system-local-login
        grep -q pam_fprintd.so $f 2>/dev/null; and sudo sed -i '/pam_fprintd\.so/d' $f
    end

    if not test -f /etc/pam.d/polkit-1; and test -f /usr/lib/pam.d/polkit-1
        sudo cp /usr/lib/pam.d/polkit-1 /etc/pam.d/polkit-1
    end
    for f in /etc/pam.d/sudo /etc/pam.d/polkit-1
        test -f $f; or continue
        grep -q pam_fprintd.so $f; or sudo sed -i "2i $fp" $f
    end

    if test $de = cosmic
        # The PAM service greetd uses for logging in is [general] service in COSMIC's greetd
        # config (greetd's default "greetd" if unset). The [default_session] service only
        # starts the greeter itself and isn't touched here.
        set -l login_svc (cosmic_greeter_service general)
        test -n "$login_svc"; or set login_svc greetd
        echo "  Login screen uses PAM service: $login_svc; lock screen uses: cosmic-greeter"

        # Fingerprint only when the check runs as you (the lock screen), never as root (greeter login).
        printf '%s\n' '#!/bin/sh' \
            '# Succeeds only for unprivileged callers, e.g. the COSMIC lock screen.' \
            '[ "$(id -u)" -ne 0 ]' | sudo tee /usr/local/bin/pam-not-root >/dev/null
        sudo chmod 755 /usr/local/bin/pam-not-root

        for svc in (printf '%s\n' $login_svc cosmic-greeter | sort -u)
            set -l pam /etc/pam.d/$svc
            # Edit a copy in /etc of the packaged file; never invent one.
            if not test -f $pam
                if test -f /usr/lib/pam.d/$svc
                    sudo cp /usr/lib/pam.d/$svc $pam
                else
                    echo "  No PAM file for $svc; leaving it alone."
                    continue
                end
            end

            # Password login unlocks the GNOME keyring.
            if test $svc = $login_svc; and not grep -q pam_gnome_keyring.so $pam
                sudo sed -i '0,/^-\?account/s//-auth      optional     pam_gnome_keyring.so\n&/' $pam
                echo '-session   optional     pam_gnome_keyring.so auto_start' | sudo tee -a $pam >/dev/null
            end

            if not grep -q pam_fprintd.so $pam
                sudo sed -i "2i $fp" $pam
                sudo sed -i '2i auth       [success=ignore default=1]  pam_exec.so quiet /usr/local/bin/pam-not-root' $pam
            end
        end
    end
end

# ─── 8. Desktop-specific settings ───────────────────────────────────────────

if test $de = gnome; and step "Install icon themes (MoreWaita, Papirus optional)"
    set -l theme MoreWaita
    aur morewaita-icon-theme

    if ask "Also install Papirus with Adwaita folder colours?" n
        aur papirus-icon-theme papirus-folders
        and sudo papirus-folders -C adwaita --theme Papirus
        bash $shared_dir/install-papirus-annex.sh
        if ask "Use Papirus as the active theme instead of MoreWaita?" n
            set theme Papirus
            if ask "Also switch the cursor to Capitaine (installed, smaller than Adwaita's)?" n
                echo "org.gnome.desktop.interface cursor-theme 'capitaine-cursors'" | gset_batch
                echo "  Cursor: Capitaine"
            end
        end
    end

    echo "org.gnome.desktop.interface icon-theme '$theme'" | gset_batch
    echo "  Active icon theme: $theme"
end

if test $de = gnome; and step "Apply GNOME, Ptyxis, Nautilus and keyboard settings"
    rm -f $HOME/.config/gtk-{3,4}.0/{gtk.css,settings.ini}

    set -l wm org.gnome.desktop.wm.keybindings
    set -l mk org.gnome.settings-daemon.plugins.media-keys
    set -l kb /org/gnome/settings-daemon/plugins/media-keys/custom-keybindings

    printf '%s\n' \
        "org.gnome.desktop.interface color-scheme 'default'" \
        "org.gnome.desktop.interface gtk-theme 'adw-gtk3'" \
        "org.gnome.desktop.interface font-name 'Google Sans Flex 11'" \
        "org.gnome.desktop.interface document-font-name 'Google Sans Flex 11'" \
        "org.gnome.desktop.interface monospace-font-name 'GoogleSansCode Nerd Font 11'" \
        "org.gnome.desktop.interface clock-format '24h'" \
        "org.gnome.shell always-show-log-out true" \
        "org.gnome.settings-daemon.plugins.power ambient-enabled false" \
        "org.gnome.Ptyxis cursor-shape 'underline'" \
        "org.gnome.Ptyxis default-columns 131" \
        "org.gnome.Ptyxis default-rows 35" \
        "org.gnome.Ptyxis restore-window-size false" \
        "org.gnome.Ptyxis scrollbar-policy 'never'" \
        "org.gtk.Settings.FileChooser sort-directories-first true" \
        "org.gtk.gtk4.Settings.FileChooser sort-directories-first true" \
        "org.gnome.nautilus.list-view use-tree-view true" \
        "org.gnome.desktop.input-sources xkb-options ['compose:ralt']" \
        "$wm switch-applications ['<Super>Tab']" \
        "$wm switch-applications-backward ['<Shift><Super>Tab']" \
        "$wm switch-windows ['<Alt>Tab']" \
        "$wm switch-windows-backward ['<Shift><Alt>Tab']" \
        "$wm move-to-center ['<Super>c']" \
        "$mk custom-keybindings ['$kb/custom0/', '$kb/custom1/']" \
        "$mk.custom-keybinding:$kb/custom0/ name '1Password Quick Access'" \
        "$mk.custom-keybinding:$kb/custom0/ command '1password --quick-access'" \
        "$mk.custom-keybinding:$kb/custom0/ binding '<Control><Shift>space'" \
        "$mk.custom-keybinding:$kb/custom1/ name 'Ptyxis Terminal'" \
        "$mk.custom-keybinding:$kb/custom1/ command 'ptyxis'" \
        "$mk.custom-keybinding:$kb/custom1/ binding '<Control><Alt>t'" \
        "com.github.stunkymonkey.nautilus-open-any-terminal terminal 'ptyxis'" \
        "com.github.stunkymonkey.nautilus-open-any-terminal use-generic-terminal-name true" | gset_batch
end

if test $de = gnome; and step "Install GNOME extensions"
    install_gnome_extensions \
        "Better Tray Icons" \
        "Accent Icons" \
        "Alphabetical App Grid" \
        "Blur my Shell" \
        "DashCraft" \
        "Rounded Window Corners Native" \
        "Edit Desktop Files" \
        "Copyous" \
        "Just Perfection:3843" \
        "Static Workspace Background:8505" \
        "Gravatar:6922"
end

if test $de = gnome; and step "Custom launchers and icons (Ptyxis as \"Terminal\", symbolic app icons)"
    # Everything under gnome/applications and gnome/icons in the repo, copied in place:
    # Fedora's Ptyxis launcher (named "Terminal") and its icons, plus symbolic icons for
    # apps whose own are missing or don't match. Drop new files in the repo to add more.
    for sub in applications icons
        set -l src $shared_dir/gnome/$sub
        test -d $src; or continue
        mkdir -p $HOME/.local/share/$sub
        cp -r $src/. $HOME/.local/share/$sub/
    end
    set -l n (count $shared_dir/gnome/icons/**.svg)
    echo "  Installed custom launchers and $n icon(s)"

    # MoreWaita has a YouTube Music icon, but not under the name the desktop app asks for
    # (youtube-music-desktop-app). Link to MoreWaita's so it follows its updates; if that's
    # missing, use the copy kept in the repo.
    set -l mw_apps $HOME/.local/share/icons/MoreWaita/scalable/apps
    set -l ytm /usr/share/icons/MoreWaita/scalable/apps/youtube-music.svg
    mkdir -p $mw_apps
    if test -f $ytm
        ln -sfn $ytm $mw_apps/youtube-music-desktop-app.svg
        echo "  YouTube Music: linked to MoreWaita's icon"
    else if test -f $shared_dir/gnome/fallback-icons/youtube-music.svg
        rm -f $mw_apps/youtube-music-desktop-app.svg
        install -m644 $shared_dir/gnome/fallback-icons/youtube-music.svg $mw_apps/youtube-music-desktop-app.svg
        echo "  YouTube Music: MoreWaita's icon not found; installed the repo's copy"
    end
end

if test $de != cosmic; and step "Arch Update launcher: CachyOS icon"
    # Arch Update's launcher, copied from the installed package with the CachyOS logo as
    # its icon instead of cachy-update-blue. Rerun this step after the package changes it.
    set -l au /usr/share/applications/arch-update.desktop
    if test -f $au
        mkdir -p $HOME/.local/share/applications
        sed 's/^Icon=.*/Icon=cachyos/' $au >$HOME/.local/share/applications/arch-update.desktop
        echo "  Arch Update launcher: CachyOS icon"
    else
        echo "  $au not found; Arch Update launcher left alone"
    end
end

if test $de = gnome; and step "Open addresses (Calendar, Contacts) in Google Maps"
    install_maps_handler
end

if test $de = gnome; and step "Recolour MoreWaita folder icons for Accent Icons"
    set -l recolor $shared_dir/recolor-morewaita.sh
    if not test -f $recolor
        echo "  $recolor not found; skipped."
    else if not test -d /usr/share/icons/MoreWaita
        echo "  MoreWaita isn't installed; skipped."
    else
        bash $recolor --install
        echo "  If folders aren't recoloured after you first log in, run: bash $recolor --install"
    end
end

if test $de != cosmic; and step "Hide utility launchers"
    # COSMIC's launcher ignores these overrides, so this runs on GNOME and Plasma only.
    # vkcube also matches vkcubepp (both Vulkan test demos from vulkan-tools)
    for app in avahi-discover bssh bvnc lstopo scx-manager qv4l2 qvidcap protontricks winetricks vkcube
        set -l found 0
        for src in /usr/share/applications/*$app*.desktop
            set found 1
            hide_launcher $src
        end
        test $found -eq 1; or echo "  no launcher found for $app"
    end
    # Plasma reads launchers from a cache; rebuild it so the change shows at once.
    # AppGrid keeps its own list in memory, so restart it if it's running.
    if test $de = plasma
        type -q kbuildsycoca6; and kbuildsycoca6 >/dev/null 2>&1
        systemctl --user try-restart appgrid.service >/dev/null 2>&1
    end
end

if test $de = plasma; and step "Custom Breeze icons (overrides from breeze-plus)"
    # Most are links to /usr/share/icons/breeze-plus, installed with the AUR packages above.
    set -l res (path resolve (status dirname)/resources/icons)
    mkdir -p $HOME/.local/share/icons
    cp -a $res/. $HOME/.local/share/icons/
    test -d /usr/share/icons/breeze-plus; or echo "  breeze-plus isn't installed, so most of these links won't work yet."
    type -q kbuildsycoca6; and kbuildsycoca6 >/dev/null 2>&1
    echo "  Installed in ~/.local/share/icons/breeze and breeze-dark"
end

if test $de = plasma; and step "Colloid icons: local fixes and light tray icons"
    # Local additions to Colloid-Light: Kontact's view-pim-* icons (22 px; colloid-sync pads
    # them to 24), a text-colored Steam tray icon and a Projects folder icon. All three
    # variants get a Merkuro Calendar icon (Colloid's generic calendar; it has none of its
    # own). Then colloid-sync gives standard Colloid the same tray icons as Colloid-Light,
    # and breeze-arrows links Breeze's own arrows into all three (nothing else of Breeze).
    # Rerun this step after a Colloid update.
    if test -d /usr/share/icons/Colloid-Light
        for theme in Colloid-Light Colloid Colloid-Dark
            mkdir -p $HOME/.local/share/icons/$theme
            cp -a --remove-destination $shared_dir/plasma/colloid/$theme/. $HOME/.local/share/icons/$theme/
        end
        fish $shared_dir/plasma/colloid/colloid-sync.fish
        fish $shared_dir/plasma/breeze-arrows.fish Colloid
    else
        echo "  Colloid isn't installed (see the AUR step); skipped."
    end
end

if test $de = plasma; and step "Klassy window decorations with the Breeze II preset"
    # Breeze II: Breeze-like buttons, with the close button's hover background
    # matched to Breeze GTK's pink (as in Firefox). Klassy's own tool imports the
    # preset (replacing an older copy), applies it, and reloads KWin.
    if type -q klassy-settings
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.klassy
        kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Klassy
        # -f: accept a preset saved by a different Klassy version
        klassy-settings -f -i "$shared_dir/plasma/klassy/Breeze II.klpw"
        and klassy-settings -w "Breeze II"
        or echo "  Couldn't load the preset; import it in Window Decorations → Klassy → Presets."
    else
        echo "  Klassy isn't installed (see the AUR step); skipped."
    end
end

if test $de = plasma; and step "Plasma styles: less opaque Breeze, true-black Breeze Dark, Breeze Curved"
    # Partial overrides of the stock styles (files here win, the rest comes from
    # /usr/share): default/ is Breeze made less opaque, breeze-dark/ is Breeze Dark
    # with true-black backgrounds (its colors file, plus metadata.json and plasmarc),
    # breeze-curved/ is a variant with rounder corners (shared/plasma/wip/themes/make_curved.py).
    # (Development styles such as Breeze Testbed live in shared/plasma/wip and aren't installed.)
    set -l dest $HOME/.local/share/plasma/desktoptheme
    mkdir -p $dest
    # --remove-destination: replace old links instead of writing through them (tooltips and
    # dialogs used to be links to the panel background; now they are files)
    cp -a --remove-destination $shared_dir/plasma/desktoptheme/. $dest/
    # Point each override's metadata.json at the installed style's own, so it
    # follows Plasma updates (the copies in the repo are only a fallback)
    for theme in default breeze-dark
        set -l stock /usr/share/plasma/desktoptheme/$theme/metadata.json
        test -f $stock; and ln -sf $stock $dest/$theme/metadata.json
    end
    # Plasma caches theme graphics; clear it so the changes show
    # (set, unlike rm, accepts patterns that match nothing)
    set -l caches $HOME/.cache/plasma_theme_*.kcache $HOME/.cache/plasma-svgelements*
    test (count $caches) -gt 0; and rm -f $caches
    echo "  Installed in ~/.local/share/plasma/desktoptheme (takes effect at next login)"
end

if test $de = plasma; and step "Shortcut: Ctrl+Shift+Space opens 1Password Quick Access"
    # 1Password offers to add this itself, but that doesn't work on KDE. Set it up the way
    # System Settings → Shortcuts → Add New → Command does: a hidden launcher marked
    # as a command shortcut, and the shortcut stored against that launcher.
    set -l id net.local.1password-quick-access.desktop
    mkdir -p $HOME/.local/share/applications
    printf '%s\n' '[Desktop Entry]' 'Type=Application' 'Name=1Password Quick Access' \
        'Exec=1password --quick-access' 'NoDisplay=true' 'StartupNotify=false' \
        'X-KDE-GlobalAccel-CommandShortcut=true' > $HOME/.local/share/applications/$id
    kwriteconfig6 --file kglobalshortcutsrc --group services --group $id --key _launch Ctrl+Shift+Space
    type -q kbuildsycoca6; and kbuildsycoca6 >/dev/null 2>&1
    echo "  Ctrl+Shift+Space → 1password --quick-access (works after the next login)"
end

if test $de = plasma; and step "Task switchers: Aqua Medium Icons, Alt for Main, Meta for Alternative"
    # A KWin window switcher, not an icon theme. The repo isn't installable as it is:
    # KDE packages need the QML in contents/ (it's in code/), and the package folder
    # must be named after the Id in metadata.json (AquaMediumIcons, not aquamediumicons).
    set -l tmp (mktemp -d)
    if git clone -q --depth 1 https://github.com/adhec/aquamediumicons.git $tmp/src
        set -l id (string match -rg '"Id"\s*:\s*"([^"]+)"' < $tmp/src/metadata.json)
        test -n "$id"; or set id AquaMediumIcons
        set -l pkg $tmp/$id
        mv $tmp/src $pkg
        mv $pkg/code $pkg/contents
        rm -rf $pkg/.git
        # Upgrade if it's already installed, otherwise install
        kpackagetool6 --type KWin/WindowSwitcher --upgrade $pkg >/dev/null 2>&1
        or kpackagetool6 --type KWin/WindowSwitcher --install $pkg
        and begin
            # The same layout for both the Main and the Alternative switcher
            for group in TabBox TabBoxAlternative
                kwriteconfig6 --file kwinrc --group $group --key LayoutName $id
            end
            echo "  Installed as the Main and Alternative switcher layout."
        end
    else
        echo "  Couldn't download it from GitHub; layout not changed."
    end
    rm -rf $tmp

    # Main: current desktop only. Alternative: every desktop ("Filter windows by:
    # Virtual desktops" off). DesktopMode 1 = current desktop, 0 = all desktops.
    kwriteconfig6 --file kwinrc --group TabBox --key DesktopMode 1
    kwriteconfig6 --file kwinrc --group TabBoxAlternative --key DesktopMode 0
    # "Show selected window" off for both
    for group in TabBox TabBoxAlternative
        kwriteconfig6 --file kwinrc --group $group --key HighlightWindows false
    end

    # Shortcuts: Alt for the Main switcher only, Meta for the Alternative one.
    # KWin's defaults give Main both Alt and Meta, so Main is written out in full.
    # Entries are "active,default,name"; several keys in one field are tab-separated.
    set -l sc $HOME/.config/kglobalshortcutsrc
    set -l t (printf '\t')
    for entry in \
        "Walk Through Windows|Alt+Tab|Meta+Tab$t""Alt+Tab" \
        "Walk Through Windows (Reverse)|Alt+Shift+Tab|Meta+Shift+Tab$t""Alt+Shift+Tab" \
        "Walk Through Windows of Current Application|Alt+`|Meta+`$t""Alt+`" \
        "Walk Through Windows of Current Application (Reverse)|Alt+~|Meta+~$t""Alt+~" \
        "Walk Through Windows Alternative|Meta+Tab|" \
        "Walk Through Windows Alternative (Reverse)|Meta+Shift+Tab|" \
        "Walk Through Windows of Current Application Alternative|Meta+`|" \
        "Walk Through Windows of Current Application Alternative (Reverse)|Meta+~|"
        set -l f (string split '|' -- $entry)
        kwriteconfig6 --file $sc --group kwin --key "$f[1]" "$f[2],$f[3],$f[1]"
    end
    echo "  Main switcher: Alt+Tab, Alt+Shift+Tab, Alt+`, Alt+~"
    echo "  Alternative switcher: Meta+Tab, Meta+Shift+Tab, Meta+`, Meta+~"

    # Apply now if KWin is running; the shortcuts may need a fresh login
    type -q qdbus6; and qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1
end

if test $de = plasma; and step "Wallpaper Sync: one wallpaper for the desktop, lock and login screens"
    # luisbocanegra/plasma-wallpaper-sync, built from source: the KDE Store version is
    # the widget only, and the login screen needs the root helper and its permission
    # file that only a source build installs. It copies the current image into the
    # login screen's own folder, so wallpapers can live anywhere; but the login screen
    # only shows Plasma's own Image and Slideshow wallpaper types (not Blurred Wallpaper).
    set -l tmp (mktemp -d)
    if git clone -q --depth 1 https://github.com/luisbocanegra/plasma-wallpaper-sync.git $tmp/src
        pushd $tmp/src
        # its install.sh: cmake build, then sudo cmake --install to /usr
        if sh ./install.sh >$tmp/build.log 2>&1
            echo "  Installed. Add the \"Wallpaper Sync\" widget to the desktop once (it can be"
            echo "  hidden afterwards; right-click it). The login screen part needs Plasma Login Manager."
        else
            echo "  Build failed; the last lines of the log:"
            tail -n 15 $tmp/build.log | sed 's/^/    /'
        end
        popd
    else
        echo "  Couldn't download it from GitHub; skipped."
    end
    rm -rf $tmp
end

if test $de = plasma; and step "Show one text editor: KWrite or Kate"
    # Arch's kate package installs both editors; keep one launcher, like Fedora's KWrite-only setup.
    set -l keep kwrite
    set -l hide kate
    if ask "Use Kate (full editor) instead of KWrite (simple editor)?" n
        set keep kate
        set hide kwrite
    end
    set -l src /usr/share/applications/org.kde.$hide.desktop
    if test -f $src
        # Also out of "Open With", so only one editor is offered for text files
        hide_launcher $src no-open-with
        xdg-mime default org.kde.$keep.desktop text/plain
        type -q kbuildsycoca6; and kbuildsycoca6 >/dev/null 2>&1
        echo "  $keep opens text files; $hide is hidden and left out of Open With"
    else
        echo "  $src not found (is kate installed?)"
    end
end

if step "Qt: real bold for variable fonts (no synthesized bold)"
    # Qt adds a fake bold on top of a variable font's real Bold instance, because it
    # judges the weight from the font file's default (Regular) instance, so bold text in
    # Qt apps looks smeared with Adwaita Sans, Inter, Geist, Open Sans and the like.
    # Turning synthesized bold off fixes it; fonts without a real bold then show bold
    # text at regular weight. System-wide in /etc/environment.d, so the login screen
    # (Plasma Login Manager's greeter runs as its own user) gets it too, not only your
    # session. Drop this once Qt reads the named instance's weight (calculateActualWeight
    # in Qt's development branch already does).
    sudo mkdir -p /etc/environment.d
    echo QT_NO_SYNTHESIZED_BOLD=1 | sudo tee /etc/environment.d/qt-fonts.conf >/dev/null
    echo "  QT_NO_SYNTHESIZED_BOLD=1 in /etc/environment.d/qt-fonts.conf (takes effect after a reboot)"
end

if test $de = plasma; and step "Open Sans as the interface font (monospace unchanged)"
    # Plasma's sizes kept: 10 pt, and 8 pt for the smallest readable text.
    # Qt 6 font strings, as Plasma's Fonts settings page writes them.
    set -l f "Open Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    for key in font menuFont toolBarFont
        kwriteconfig6 --file kdeglobals --group General --key $key $f
    end
    kwriteconfig6 --file kdeglobals --group General --key smallestReadableFont \
        "Open Sans,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group WM --key activeFont $f
    # GTK apps read their own settings, which Plasma only updates when you change
    # fonts in System Settings, so set them too.
    for v in 3.0 4.0
        mkdir -p $HOME/.config/gtk-$v
        kwriteconfig6 --file $HOME/.config/gtk-$v/settings.ini --group Settings --key gtk-font-name "Open Sans,  10"
    end
    echo "  General, menu, toolbar and window-title fonts: Open Sans 10; small: Open Sans 8"
end

if test $de = plasma; and step "Better Blur DX: on, in place of Plasma's blur, with glass settings"
    # It replaces KWin's blur (off by default; Plasma's own Blur is on).
    kwriteconfig6 --file kwinrc --group Plugins --key blurEnabled false
    kwriteconfig6 --file kwinrc --group Plugins --key better_blur_dxEnabled true
    # Since 2.6.0 it caches the blur and refreshes it only every 33 ms by default
    # (about 30 times a second), so whatever moves behind a blurred panel or pop-up
    # looks jerky on a fast screen. 8 ms keeps up with a 120 Hz screen (0 = every frame).
    # The rest is a light frosted glass with a little refraction at the edges.
    for kv in BlurCacheRateLimit=8 BlurStrength=3 Brightness=110 Contrast=120 \
            Saturation=125 NoiseStrength=0 RefractionMode=1 RefractionStrength=21 \
            RefractionEdgeSize=12 RefractionCornerRadius=158 RefractionNormalPow=11 \
            RefractionRGBFringing=13
        set -l pair (string split -m1 = $kv)
        kwriteconfig6 --file kwinrc --group Effect-better-blur-dx --key $pair[1] $pair[2]
    end
    type -q qdbus6; and qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1
    echo "  Better Blur DX on (Plasma's Blur off), with glass settings (log out and back in to be sure they load)"
end

if test $de = plasma; and step "Window animations: Fade to open and close, Magic Lamp to minimize"
    # Each is one of a group where only one can be on, so the defaults (Scale,
    # Squash) and the other choices are switched off.
    for kv in fadeEnabled=true scaleEnabled=false glideEnabled=false \
            magiclampEnabled=true squashEnabled=false
        set -l pair (string split -m1 = $kv)
        kwriteconfig6 --file kwinrc --group Plugins --key $pair[1] $pair[2]
    end
    type -q qdbus6; and qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1
    echo "  Fade for opening and closing windows, Magic Lamp for minimizing"
end

if test $de = plasma; and step "Sessions: start with an empty session"
    # Plasma reopens the apps from the last session by default; start clean instead.
    kwriteconfig6 --file ksmserverrc --group General --key loginMode emptySession
    echo "  Logging in starts an empty session"
end

if test $de = plasma; and step "Task manager: small icon spacing"
    # Icons-only tasks are as wide as the panel is tall plus the theme's side margins times
    # this setting (Normal = 1). Small (0) keeps the task tiles close to square, with the same
    # 8 px between tiles as at the panel's ends.
    set -l js '
for (const p of panels()) {
    for (const w of p.widgets("org.kde.plasma.icontasks")) {
        w.currentConfigGroup = ["General"];
        w.writeConfig("iconSpacing", 0);
    }
}'
    if qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript $js >/dev/null 2>&1
        echo "  Icons-only task managers set to small icon spacing"
    else
        echo "  Plasma isn't running; set Spacing between icons to Small in the task manager's settings"
    end
end

if test $de = plasma; and step "Notifications: no countdown bar"
    # Plasma draws the popup's timeout bar itself (2 px, accent color, stretched over
    # the popup's border); the theme can't reach it, so it's switched off. Popups
    # still close after the same time.
    kwriteconfig6 --file plasmanotifyrc --group Notifications --key ShowPopupTimeout false
    echo "  Notification countdown bar off"
end

if test $de = plasma; and step "Centered KRunner and natural scrolling"
    kwriteconfig6 --file $HOME/.config/krunnerrc --group General --key FreeFloating true
    echo "  KRunner: free-floating, centered"

    set -l mice 0
    ask "Natural scrolling for mice too, not just touchpads?" n; and set mice 1

    # Plasma keeps scroll direction per device, as [Libinput][vendor][product][name]
    # in kcminputrc with decimal IDs, so set it for each pointing device present now.
    set -l vendor
    set -l product
    set -l name
    set -l handlers
    for line in (cat /proc/bus/input/devices) ""
        switch $line
            case 'I:*'
                set vendor (math 0x(string match -rg 'Vendor=([0-9a-fA-F]+)' -- $line))
                set product (math 0x(string match -rg 'Product=([0-9a-fA-F]+)' -- $line))
            case 'N:*'
                set name (string match -rg 'Name="(.*)"' -- $line)
            case 'H:*'
                set handlers $line
            case ''
                if string match -q '*mouse*' -- "$handlers"; and test -n "$name"
                    if string match -qi '*touchpad*' -- $name; or test $mice -eq 1
                        kwriteconfig6 --file $HOME/.config/kcminputrc \
                            --group Libinput --group $vendor --group $product --group $name \
                            --key NaturalScroll true
                        echo "  natural scrolling: $name"
                    end
                end
                set handlers ""
                set name ""
        end
    end
    echo "  Devices plugged in later: System Settings → Mouse & Touchpad."
end

if test $de = plasma; and step "Meta+C centres windows; right Alt is Compose"
    # KWin's built-in "Move Window to the Center" action, unbound by default
    kwriteconfig6 --file $HOME/.config/kglobalshortcutsrc --group kwin \
        --key "Window Move Center" "Meta+C,,Move Window to the Center"
    echo "  Meta+C: move window to the centre"

    # Right Alt (AltGr) becomes the Compose key
    kwriteconfig6 --file $HOME/.config/kxkbrc --group Layout --key ResetOldOptions true
    kwriteconfig6 --file $HOME/.config/kxkbrc --group Layout --key Options compose:ralt
    echo "  Right Alt: Compose"
end

if test $de = plasma; and step "Install the PagerDots applet"
    # Latest release's .plasmoid from GitHub; installs for your user, or upgrades it if present.
    set -l url (curl -s https://api.github.com/repos/Patruxs/pagerdots/releases/latest | grep -om1 'https[^"]*\.plasmoid')
    if test -z "$url"
        echo "  Couldn't find a .plasmoid in the latest PagerDots release; skipped."
    else if curl -fLo /tmp/pd.plasmoid $url
        kpackagetool6 -t Plasma/Applet -i /tmp/pd.plasmoid 2>/dev/null
        or kpackagetool6 -t Plasma/Applet -u /tmp/pd.plasmoid
        and echo "  PagerDots installed; add it to a panel via Add Widgets."
        rm -f /tmp/pd.plasmoid
    else
        echo "  Download failed; skipped."
    end
end

# ─── 9. Fastfetch ───────────────────────────────────────────────────────────

if step "Write Fastfetch boxed layout config"
    mkdir -p $HOME/.config/fastfetch
    printf '%s\n' '{
  "$schema": "https://github.com/fastfetch-cli/fastfetch/raw/dev/doc/json_schema.json",
  "logo": {
    "type": "auto"
  },
  "display": {
    "separator": " "
  },
  "modules": [
    {
      "type": "host",
      "key": "╭─󰌢 ",
      "keyColor": "green"
    },
    {
      "type": "cpu",
      "key": "├─󰻠 ",
      "keyColor": "green"
    },
    {
      "type": "gpu",
      "key": "├─󰍛 ",
      "keyColor": "green"
    },
    {
      "type": "disk",
      "key": "├─ ",
      "keyColor": "green"
    },
    {
      "type": "memory",
      "key": "├─󰑭 ",
      "keyColor": "green"
    },
    {
      "type": "swap",
      "key": "├─󰓡 ",
      "keyColor": "green"
    },
    {
      "type": "display",
      "key": "├─󰍹 ",
      "keyColor": "green"
    },
    {
      "type": "brightness",
      "key": "├─󰃞 ",
      "keyColor": "green"
    },
    {
      "type": "battery",
      "key": "├─ ",
      "keyColor": "green"
    },
    {
      "type": "poweradapter",
      "key": "├─ ",
      "keyColor": "green"
    },
    {
      "type": "gamepad",
      "key": "├─ ",
      "keyColor": "green"
    },
    {
      "type": "bluetooth",
      "key": "├─ ",
      "keyColor": "green"
    },
    {
      "type": "sound",
      "key": "╰─ ",
      "keyColor": "green"
    },
    "break",
    {
      "type": "shell",
      "key": "╭─ ",
      "keyColor": "cyan"
    },
    {
      "type": "terminal",
      "key": "├─ ",
      "keyColor": "cyan"
    },
    {
      "type": "terminalfont",
      "key": "├─ ",
      "keyColor": "cyan"
    },
    {
      "type": "lm",
      "key": "├─󰧨 ",
      "keyColor": "cyan"
    },
    {
      "type": "de",
      "key": "├─ ",
      "keyColor": "cyan"
    },
    {
      "type": "wm",
      "key": "├─ ",
      "keyColor": "cyan"
    },
    {
      "type": "theme",
      "key": "├─󰉼 ",
      "keyColor": "cyan"
    },
    {
      "type": "icons",
      "key": "├─󰀻 ",
      "keyColor": "cyan"
    },
    {
      "type": "wallpaper",
      "key": "╰─󰸉 ",
      "keyColor": "cyan"
    },
    "break",
    {
      "type": "title",
      "key": "╭─ ",
      "format": "{user-name}@{host-name}",
      "keyColor": "blue"
    },
    {
      "type": "os",
      "key": "├─{icon} ",
      "keyColor": "blue"
    },
    {
      "type": "kernel",
      "key": "├─ ",
      "keyColor": "blue"
    },
    {
      "type": "packages",
      "key": "├─󰏖 ",
      "keyColor": "blue"
    },
    {
      "type": "uptime",
      "key": "├─󰅐 ",
      "keyColor": "blue"
    },
    {
      "type": "media",
      "key": "├─󰝚 ",
      "keyColor": "blue"
    },
    {
      "type": "localip",
      "key": "├─󰩟 ",
      "compact": true,
      "keyColor": "blue"
    },
    {
      "type": "wifi",
      "key": "├─ ",
      "format": "{ssid}",
      "keyColor": "blue"
    },
    {
      "type": "locale",
      "key": "╰─ ",
      "keyColor": "blue"
    }
  ]
}' >$HOME/.config/fastfetch/config.jsonc
end

echo
switch $de
    case gnome
        echo "==> Done. Reboot to start GDM, then enrol a finger in Settings → System → Users."
    case cosmic
        echo "==> Done. Reboot to start cosmic-greeter, then enrol a finger with: fprintd-enroll"
    case plasma
        echo "==> Done. Reboot to start Plasma Login Manager, then enrol a finger in System Settings → Users."
end
