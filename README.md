# installer

Setup scripts and resources for fresh Linux installs, one folder per distro. Some are in
active use, some are kept for reference.

| Folder | What's there |
|---|---|
| [`cachyos/`](cachyos/) | `setup-cachyos.fish`: CachyOS installed **without a desktop**, then GNOME, COSMIC or KDE Plasma on top. In active use. |
| [`mint/`](mint/) | `setup-mint.sh`: Papirus from its PPA, plus the customised Mint-Y folder icons and `xsi-*` links over Papirus. Kept for reference. |
| [`ubuntu/`](ubuntu/) | Launchers and Yaru icon additions from `~/.local/share`. No script yet. Kept for reference. |
| [`shared/`](shared/) | Files several setups reuse: `gnome/` (launchers, icons, extension patcher), `recolor-morewaita.sh`, `maps-to-google.sh`, the Papirus annex, and `plasma/` (Plasma style tweaks, Klassy preset, Colloid icon fixes). |

Planned: `fedora-gnome/`, `fedora-kde/`.

## Every new setup

Things to carry into every distro and desktop's setup script, not just the one that has them now:

- **Addresses open in Google Maps** (`shared/maps-to-google.sh`, below). Calendar is synced from Google Calendar, so addresses should go to Google Maps, not the desktop's maps app. Done in `cachyos/` for GNOME; still to do for COSMIC, Plasma and any future setup.

Each distro folder holds its scripts, a `resources/` folder for config files, icons and the
like, and a README saying what's there and whether it's still current.

```fish
git clone https://github.com/m-dye/installer
```

The repo is private, so `git clone` will ask you to sign in to GitHub (use a personal access
token as the password). Never commit passwords, keys, tokens, VPN or Wi-Fi configs.

## shared/install-papirus-annex.sh

Adds `shared/papirus-annex/Papirus` to `~/.local/share/icons/Papirus`: icons Papirus is missing, mostly ones Hylki asks for (calendar, reminder, mail and tag symbolics, its own app icon), plus a few others (Speedtest, cachy-update, `image-loading`, `mail-unread`). Many are links to Papirus's own icons under another name, pointing at `/usr/share/icons/Papirus`, so it works on any distro once Papirus is installed there.

```bash
bash shared/install-papirus-annex.sh
```

It only adds and replaces files. `Papirus/index.theme` is a copy of Papirus's own; if a Papirus update adds new folders, refresh it from `/usr/share/icons/Papirus/index.theme`. `papirus-annex/drafts/` holds unfinished work and isn't installed. `cachyos/setup-cachyos.fish` runs this when Papirus is chosen on GNOME.

## shared/plasma/desktoptheme

Plasma style tweaks, copied into `~/.local/share/plasma/desktoptheme` (the CachyOS script does this on Plasma):

- **`default/`**: a partial override of the stock Breeze Plasma style, which is called `default` internally, to make it less opaque. Files here replace Breeze's own; everything else still comes from `/usr/share/plasma/desktoptheme/default`. Its `metadata.json` is a copy of Breeze's (version 6.26.0); the CachyOS script replaces it with a link to the installed Breeze's own, so it follows Plasma updates (likewise for `breeze-dark/`). Separators (`widgets/line.svgz`, and the heading and footer lines in `widgets/plasmoidheading.svgz`) are the text color at 20% opacity, so they suit translucent and solid backgrounds in light and dark schemes. `widgets/tasks.svgz` (the task manager) follows Breeze's own tool button rules ("Breeze Stock", `wip/tasks/make_tasks_outline_stock.py`), so it matches the buttons in the popups around it: rounded tiles inset from the panel's edges, with no line or dot. Open windows are a faint text-color tile (slightly darker than the panel on light themes, lighter on dark ones); hover adds a 1 px accent border with no fill; the active window is the checked look, the accent at 33% inside a 1 px accent border. Attention is orange and progress a green tint. Other designs (halo, focus ring, plain outline, Breeze at 80%) are kept in `wip/tasks/` as development ideas. In `widgets/button.svgz` a normal button matches the separators and the heading: its border is the text color at 20%, like the lines, and its fill the background color at 33%, like the heading bar. Breeze draws a normal button's fill as one piece stretched under the whole button and trimmed to shape by its `mask-normal-` pieces, then draws the edges on top; so the edge pieces here keep their size but no fill of their own, or a translucent fill would come out darker around the rim. `widgets/lineedit.svgz` (text fields) has its fill at 85%, solid enough to type on, and the same text-color border at 20% as the buttons; hover and focus keep Breeze's outlines. `widgets/slider.svgz` and `widgets/switch.svgz` are Breeze's own with one change: the outline of the slider's groove and of a switch that's off is the text color at 20%, like the buttons, instead of the solid frame color; the filled "on" parts, the handles and the focus rings are stock. `widgets/radiobutton.svgz` matches checkboxes (which are drawn from `button.svgz` and `checkmarks.svgz`): its circle has the background color at 33% and a text-color outline at 20%, and when checked keeps Breeze's accent tint and outline over that 33% base; the dot, hover and focus are stock. In `widgets/plasmoidheading.svgz` (popup headers and footers) the tinted band stops 1 px short of the popup's outer edges, so the popup's border shows along it, and its corners follow the popup's own fill curve. `solid/widgets/panel-background.svgz` is the same panel background with a fully opaque fill, for where Plasma uses solid backgrounds: an Adaptive panel while a window is maximized, every tooltip, context menu and dropdown list, and popups that ask for a solid background (`solid/widgets/tooltip.svgz` and `solid/dialogs/background.svgz` are copies of it with side margins, as in `translucent/` below). `widgets/bar_meter_horizontal.svgz`, `widgets/bar_meter_vertical.svgz` (progress bars) and `widgets/frame.svgz` (frames and group boxes) have their outlines in the text color at 20%, like the slider groove; their fills and shading are stock. `widgets/pager.svgz` (Plasma's own Pager widget) draws each desktop with the task manager's own tile pieces, from the same generator, so the gaps to the panel's edges, the corners and the colors match the task tiles exactly: a faint text-color tile, an accent border on hover, and the current desktop in the accent at 33% inside an accent border. `widgets/scrollbar.svgz` has no `private-hint-show-separator` element, so Plasma draws no line beside scrollbars, as in Klassy's style. In `translucent/`, `widgets/panel-background.svgz` is 66% opaque, with a 14 px shadow that fades along a smooth bell-shaped curve, like a real blur, and floating panels keep 12 px from the bottom of the screen (8 px on the other edges, Plasma's default),, with a 44% inner highlight along the edge and a fine border in the text color at 20% (dark on light, light on dark) to match the Klassy window outlines. The panel's own copy has no left and right content margins: Plasma adds 4 px of spacing at the panel's ends anyway, so this brings the last task tile 8 px from the end instead of 12, closer to the 6 px above and below. `tooltip.svgz` and `dialogs/background.svgz` are otherwise identical copies that keep 4 px side margins, so text in tooltips and popups doesn't touch their sides; edit all three together. `translucent/widgets/background.svgz` (the background of widgets on the desktop) is Breeze's own with its fill at the same 50%, with and without blur; it keeps Breeze's shape and light rim, so it isn't a link. Earlier versions of these files are kept in `shared/plasma/wip/default-history/`.
- **`breeze-dark/`**: a partial override of the stock Breeze Dark Plasma style: its `colors` file, plus copies of its `metadata.json` (version 6.30.0) and `plasmarc`, which Plasma needs to find the override. In `colors`, backgrounds are true black (`0,0,0`) instead of Breeze's blue-grey, for dark wallpapers. Where a second shade is needed (alternate rows, tooltips) it's a neutral `14,14,14`, and buttons are `28,28,28` so they still stand out. Text, accent and link colors are Breeze Dark's own. `translucent/widgets/panel-background.svgz` is the less opaque panel from `default/` with a contrasting edge: it uses the text color at 25%, so it goes lighter instead of darker; tooltips and dialogs link to it. It applies when Breeze Dark is the Plasma style.
- **Blur masks** (all panel, popup and tooltip backgrounds above, and the Clear themes): the masks' rounded corners bulge about 0.4 px toward the border, while their ends stay level with the straight edges' mask. KWin's blur area is made of whole pixels, so a mask that follows the fill's curve exactly leaves a few edge pixels unblurred, which show as dark dots on high-contrast backgrounds (worse with Better Blur's refraction); moving the whole corner out instead puts a row of blurred pixels past the border at fractional scaling. Applied by `shared/plasma/wip/themes/widen_mask.py` (run once per file); Breeze Curved's generator does the same.
- **`widgets/frame.svgz`** in `default/`: Breeze's plain frame (the Application Menu's sidebar, and Plasma's frames and group boxes in widgets) gets 3 px rounded corners, concentric with the popups (7 px less their 4 px margin), instead of square ones. Raised and sunken frames are unchanged. Built by `shared/plasma/wip/themes/make_plain_frame.py`, which takes the radius.
- **`breeze-curved/`** (**Breeze Curved** in System Settings): a variant of the Breeze tweaks above with rounder corners: task tiles (and the pager's desktops) at 7 px instead of 5, and the panel, popups and tooltips at 13 px, so the tiles, 6 px in from the panel's edge, sit concentric with it. Like the testbed it holds only what changes, plus its own `metadata.json` and `plasmarc`; Plasma takes everything else from `default`. It has `translucent/` and `solid/` versions of `widgets/panel-background.svgz` (no side margins, as in `default/`) and of the tooltip and dialog backgrounds, a `widgets/plasmoidheading.svgz` whose corners follow the rounder popups, `widgets/tasks.svgz` and `widgets/pager.svgz` with the rounder tiles, a `widgets/frame.svgz` whose plain frame is rounded to 9 px to match the popups, a `widgets/viewitem.svgz` with 7 px hover and selected highlights, and `widgets/button.svgz` and `widgets/lineedit.svgz` with 6 px buttons and text fields and 11 px tool buttons (Plasma puts the notification close button flush in the popup's corner, so tool buttons keep Breeze's 2 px less than the popup; their keyboard-focus ring is 7 px instead, because the calendar draws its focused day, which is today when the popup opens, with that ring around a 7 px view-item highlight, and the two need to be concentric). Everything else about those matches `default/`. Colors, opacities, margins, the 14 px shadow and the floating gaps match `default/`. All of it is generated by `shared/plasma/wip/themes/make_curved.py`, which takes another tile radius as an argument (the panel gets 6 px more and everything else follows); it uses `make_plain_frame.py`, `make_viewitem.py` and `make_controls.py` alongside it, each of which can also be run on its own. After switching to or from it, restart plasmashell (`systemctl --user restart plasma-plasmashell`), since the panel's blur area is only worked out when the panel is set up.
- **`breeze-clear-light/`** and **`breeze-clear-dark/`** (**Breeze Clear Light** and **Breeze Clear Dark** in System Settings): a proof of concept, not for daily use: the same theme with a fully clear panel and popups, for light wallpapers (dark text and icons) or dark ones (light text and icons). Both use Breeze Light's colors; Clear Dark only swaps the text for Breeze Dark's light text. Each holds its `colors`, `metadata.json`, `plasmarc` and `translucent/widgets/panel-background.svgz`, with links so popups, tooltips, menus and dropdowns use it too: the fill is 0%, the inner highlight muted to 15% and the border down to 12%; corners, blur mask, shadow and floating gap are unchanged. The panel under a maximized window still turns solid, from `default`, as does everything else.

Each of `default/`, `breeze-curved/` and the Clear styles also has top-level copies of `widgets/panel-background.svgz`, `widgets/tooltip.svgz` and `dialogs/background.svgz` (the solid versions; for the Clear styles, the clear panel), as stock Breeze has. Plasma only looks in `translucent/` while it sees a blur effect, and some lookups, such as the docked panel's shadow, go to the top level; without these they fell back to stock Breeze, whose 7 px shadow corners didn't match Breeze Curved's 13 px panel. `breeze-dark/` doesn't need them, since stock Breeze Dark's own have the same corners.

`shared/plasma/wip/` holds development ideas, which a new desktop doesn't need: the task manager generators and the designs not chosen (`tasks/`, see its README), earlier versions of the `default/` files (`default-history/`), and **Breeze Testbed** (`themes/breeze-testbed/`), a separate Plasma style for trying changes without touching the everyday one. To use the testbed, copy it into `~/.local/share/plasma/desktoptheme/` and pick it in System Settings. It holds only the files under test plus its own `metadata.json` and `plasmarc`; Plasma takes everything else from `default`, including the local tweaks, and a file in it always wins, even over `default`'s `translucent/` versions. **Breeze Glass** (`themes/breeze-glass/`) is an experiment built the same way: it hides the separator lines and the shaded popup headers and footers, so popups are plain sheets of glass. `themes/make_curved.py` builds Breeze Curved (see above). `themes/breeze-dark-trial/` is a lighter-touch Breeze Dark panel waiting for a verdict. `icons/` holds **Breeze Next** (an icon theme with candidate Breeze folder and app icons, inheriting Breeze), the scripts that fixed its colors, and `pad-svg.py`; see its README.

## shared/plasma/breeze-arrows.fish

Uses Breeze's own arrows in another icon theme, and nothing else of Breeze, so the arrows match the ones the Plasma style draws. `fish shared/plasma/breeze-arrows.fish Colloid WhiteSur` covers every installed theme whose name starts with one of those words (Colloid, Colloid-Light, Colloid-Dark, the color variants; WhiteSur, WhiteSur-light, WhiteSur-dark...). For each arrow icon the theme has (`arrow-*`, `go-up/down/next/previous/first/last/top/bottom` and variants, `pan-*`, `draw-arrow*`) in `actions/16`, `22`, `24`, `32` and `symbolic`, it links Breeze's icon of the same name and size into `~/.local/share/icons/<theme>/actions/<size>` (`symbolic` maps to Breeze's `actions/16`), plus the theme's alias names that point at those arrows and the `actions@2x`/`@3x` links. Dark variants get breeze-dark's files. Real local fixes are left alone, and `--remove` takes out only links into Breeze. It works for themes laid out as `<theme>/actions/<size>`; Fluent has its own script in `wip/icons/fluent/`. The CachyOS script runs it for Colloid; rerun it after a Breeze or theme update.

## shared/plasma/colloid

Local fixes for the [Colloid icon theme](https://github.com/vinceliuice/Colloid-icon-theme), installed by the CachyOS script on Plasma (step "Colloid icons"). Nothing in `/usr/share/icons` is changed.

- **`Colloid-Light/`** is copied into `~/.local/share/icons/Colloid-Light`, where it takes priority over the installed theme: Kontact's sidebar icons (`actions/22/view-pim-*` and `view-calendar-agenda`, Colloid's own glyphs under the names Kontact asks for), the Steam tray icon in the text color so it matches the other tray icons (`status/16` and `status/symbolic`), and a Projects folder icon built from Colloid's parts (`places/16`, `22`, `24` and `symbolic`). **`Colloid/`, `Colloid-Light/` and `Colloid-Dark/`** each have `apps/scalable/org.kde.merkuro.calendar.svg`, a link to Colloid's generic calendar icon, `calendar.svg` (Colloid has no icon under Merkuro Calendar's name, though it covers Merkuro Mail and Contacts; its Kalendar link points at the Google Calendar icon).
- **`colloid-sync.fish`** then fixes things the files alone can't. Standard Colloid takes its tray icons from Colloid-Dark, which suits a dark top bar but not a light Plasma panel, so it builds `~/.local/share/icons/Colloid/status` as links to Colloid-Light's tray icons, with the local fixes on top. It also adds `@2x` links (at 2x display scaling KDE looks there first, so without them the system's icons win), uses Colloid's 22 px battery design where the battery popup asks for 32 px, and pads the 22 px Kontact icons to 24 px the way Breeze does. Rerun it after a Colloid update or after adding a fix:

```fish
fish shared/plasma/colloid/colloid-sync.fish
```

## shared/plasma/klassy

`Breeze II.klpw`: a Klassy window decoration preset. Breeze-like small circular buttons; backgrounds show only on hover, and colors match Breeze GTK as Firefox shows it: the close button's hover background is pink (`255,152,162` active, `249,187,194` inactive) instead of Klassy's saturated red, and pressed buttons are dark (close `109,34,41`; minimize and maximize `128,131,133` with a white glyph) instead of bright. To apply it by hand: `klassy-settings -f -i "Breeze II.klpw"` then `klassy-settings -w "Breeze II"`. To update it, export from Window Decorations → Klassy → Presets and replace the file.

## shared/recolor-morewaita.sh

The Accent Icons GNOME extension colours folder icons to match the system accent colour, but its icon set lags behind MoreWaita (no `~/Projects` folder, for example). This script takes MoreWaita's folder icons, swaps their blues for each accent colour's palette, and writes them out in the folder layout the extension uses.

```bash
shared/recolor-morewaita.sh --install                  # generate and install in one go
shared/recolor-morewaita.sh [SOURCE_DIR] [OUTPUT_DIR]  # just generate, to look at or copy by hand
```

- `SOURCE_DIR` defaults to `/usr/share/icons/MoreWaita/scalable/places` (falling back to the current folder if MoreWaita isn't installed).
- `OUTPUT_DIR` defaults to `./recolored_folders` (with `--install` and no `OUTPUT_DIR`, a temporary folder that's removed afterwards).
- Output: one folder per accent colour (`Adwaita-Blue-Default`, `Adwaita-Green`, … `Adwaita-Yellow`), each with `scalable/places/*.svg`. Icons with *legacy* in their name are skipped.

`--install` copies the icons into the extension's own folder (`~/.local/share/gnome-shell/extensions/accent-directories@taiwbi.com/icons`), which it copies into `~/.local/share/icons` every time it's switched on, so that's the copy that has to be right. It also updates any of those themes already in `~/.local/share/icons`, so the change shows without switching the extension off and on.

An update to the extension replaces its folder, so run `shared/recolor-morewaita.sh --install` again after updating it. `cachyos/setup-cachyos.fish` runs it automatically on GNOME installs.

## shared/maps-to-google.sh

Opens map links in Google Maps in the default browser. Apps like GNOME Calendar and Contacts open an address as a `maps:` link (or a `geo:` link for coordinates) and hand it to whatever app is registered for that kind of link, which is normally GNOME Maps. This script turns the link into a Google Maps search and opens it in the browser.

To use it anywhere, install it with a hidden launcher and make that launcher the default for both kinds of link. `install_maps_handler` in `cachyos/setup-cachyos.fish` does all of this; by hand:

```bash
install -Dm755 shared/maps-to-google.sh ~/.local/bin/maps-to-google
mkdir -p ~/.local/share/applications
printf '%s\n' '[Desktop Entry]' 'Type=Application' 'Name=Google Maps (browser)' \
    "Exec=$HOME/.local/bin/maps-to-google %u" \
    'MimeType=x-scheme-handler/maps;x-scheme-handler/geo;' 'NoDisplay=true' \
    > ~/.local/share/applications/maps-to-google.desktop
gio mime x-scheme-handler/maps maps-to-google.desktop   # or: xdg-mime default maps-to-google.desktop x-scheme-handler/maps
gio mime x-scheme-handler/geo maps-to-google.desktop
gio open 'maps:q=Willis%20Tower%20Chicago'              # test: should open Google Maps
```

These commands work in fish and bash. The launcher's `Exec=` line needs the script's full path: GNOME silently ignores a launcher whose program it can't find. To go back to the maps app: `gio mime x-scheme-handler/maps org.gnome.Maps.desktop` (and the same for `geo`).
