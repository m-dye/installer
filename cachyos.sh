#!/bin/bash

read -p "Purge settings from old install? (y/n): " purge
if [[ $purge == [yY] || $purge == [yY][eE][sS] ]]; then
  cd ~
  find . -name '.*' -type d -not -name '.' -not -name '..' -exec rm -rf {} +
  echo "Done."
else
  echo "Aborting."
fi
mkdir -p ~/.local/share
mkdir -p ~/.config
kwriteconfig6 --file krunnerrc --group General --key FreeFloating true
kwriteconfig6 --file kwinrc --group Plugins --key presentwindowsEnabled true
read -p "Install KDE apps? (y/n): " cachystuff
if [[ $cachystuff == [yY] || $cachystuff == [yY][eE][sS] ]]; then
  sudo pacman -S ffmpegthumbnailer libreoffice-fresh speech-dispatcher adwaita-fonts \
    hyphen-en fprintd vlc-plugins-all ffmpeg firefox-adblock-plus \
    kdepim-addons kontact kmail kaddressbook korganizer kaccounts-integration \
    kaccounts-providers tokodon marknote ktorrent ghostwriter kolourpaint steam \
    cachyos-gaming-meta libdbusmenu-gtk3 appmenu-gtk-module kwallet-pam okular krename # vlc
  export UBUNTU_MENUPROXY=libappmenu.so
  paru -S klassy
  paru -S 1password-beta
else
  echo "Aborting."
fi

read -p "Fix fingerprint? (y/n): " fingers
if [[ $fingers == [yY] || $fingers == [yY][eE][sS] ]]; then
#	sudo sed -i "2i auth sufficient pam_fprintd.so" /etc/pam.d/system-auth
  sudo cp /usr/lib/pam.d/polkit-1 /etc/pam.d/polkit-1
  sudo sed -i "2i auth sufficient pam_fprintd.so" /etc/pam.d/polkit-1
  sudo sed -i "2i auth sufficient pam_fprintd.so" /etc/pam.d/sudo
  kwriteconfig6 --file kwinrc --group Plugins --key presentwindowsEnabled true
else
  echo "Aborting."
fi
read -p "Correct bold font? (y/n): " fontism
if [[ $fontism == [yY] || $fontism == [yY][eE][sS] ]]; then
  sudo mkdir -p /etc/environment.d/
  echo 'QT_NO_SYNTHESIZED_BOLD=1' | sudo tee -a /etc/environment.d/QT_FLAGS.conf
  echo "Done"
else
  echo "Aborting."
fi
