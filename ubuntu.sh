#!/bin/bash
read -p "Purge settings from old install? (y/n): " purge
if [[ $purge == [yY] || $purge == [yY][eE][sS] ]]; then
	cd ~
	find . -name '.*' -type d -not -name '.' -not -name '..' -exec rm -rf {} +
	echo "Done."
else
	echo "Aborting."
fi
read -p "Install 1Password? (y/n): " onepass
if [[ $onepass == [yY] || $onepass == [yY][eE][sS] ]]; then
  sudo apt install -y curl systemd-container
  curl -sS https://downloads.1password.com/linux/keys/1password.asc | sudo gpg --dearmor --output /usr/share/keyrings/1password-archive-keyring.gpg
  echo 'deb [arch=amd64 signed-by=/usr/share/keyrings/1password-archive-keyring.gpg] https://downloads.1password.com/linux/debian/amd64 beta main' | sudo tee /etc/apt/sources.list.d/1password.list
  sudo mkdir -p /etc/debsig/policies/AC2D62742012EA22/
  curl -sS https://downloads.1password.com/linux/debian/debsig/1password.pol | sudo tee /etc/debsig/policies/AC2D62742012EA22/1password.pol
  sudo mkdir -p /usr/share/debsig/keyrings/AC2D62742012EA22
  curl -sS https://downloads.1password.com/linux/keys/1password.asc | sudo gpg --dearmor --output /usr/share/debsig/keyrings/AC2D62742012EA22/debsig.gpg
  sudo apt update
  sudo apt install -y 1password 1password-cli
else
  echo "Aborting."
fi
sudo apt -y install libreoffice-writer libreoffice-gtk* gnome-browser-connector \
	libreoffice-style-yaru libreoffice-gnome hyphen-en-us file-roller \
	gnome-contacts gnome-calendar gnome-weather gnome-shell-extension-manager \
	gnome-tweaks snapshot gnome-sushi showtime framework-tool endeavour fish \
	gir1.2-goa-1.0 gir1.2-xmlb-2.0 gnome-shell-extension-alphabetical-grid \
	ffmpegthumbnailer gstreamer1.0-libav git curl iio-sensor-proxy python3-nautilus \
  fastfetch deja-dup make gir1.2-gda-5.0 gir1.2-gsound-1.0
sudo chsh -s /usr/bin/fish
sudo snap install pinta eyedropper
gsettings set org.gnome.shell.extensions.ding add-volumes-opposite false
gsettings set org.gnome.shell.extensions.ding keep-arranged true
gsettings set org.gnome.shell.extensions.ding keep-stacked true
gsettings set org.gnome.shell.extensions.ding show-home false
gsettings set org.gnome.shell.extensions.ding start-corner 'bottom-right'
gsettings set org.gnome.shell.extensions.tiling-assistant center-window "['<Super>c']"
gsettings set org.gnome.settings-daemon.plugins.power ambient-enabled 'false'
echo snap >> ~/.hidden
gsettings set org.gnome.Ptyxis cursor-shape 'underline'
gsettings set org.gnome.Ptyxis default-columns 131
gsettings set org.gnome.Ptyxis default-rows 35
gsettings set org.gnome.Ptyxis restore-window-size false
gsettings set org.gnome.Ptyxis scrollbar-policy 'never'

# 1. Reset and Configure XKB Options
# 'lv3:ralt_alt' - Force Right Alt to be a normal Alt (disables Alternate Characters)
# 'compose:ralt' - Set Right Alt as the Compose Key
gsettings set org.gnome.desktop.input-sources xkb-options "['lv3:ralt_alt', 'compose:ralt']"

# 2. Define Custom Shortcut Paths
PATH_TOGGLE="/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/"
PATH_QUICK="/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom1/"

# 3. Create 1Password Toggle Shortcut (Ctrl+Alt+Space)
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$PATH_TOGGLE name '1Password Toggle'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$PATH_TOGGLE command '1password --toggle'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$PATH_TOGGLE binding '<Control><Alt>space'

# 4. Create 1Password Quick Access Shortcut (Ctrl+Shift+Space)
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$PATH_QUICK name '1Password Quick Access'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$PATH_QUICK command '1password --quick-access'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$PATH_QUICK binding '<Control><Shift>space'

# 5. Register the custom shortcuts
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['$PATH_TOGGLE', '$PATH_QUICK']"

echo "Configuration complete. Right Alt is now Compose, and Level 3 Shift is disabled."
