# Ubuntu

Kept for reference. No setup script yet; these are the files to restore by hand:

```bash
mkdir -p ~/.local/share/applications ~/.local/share/icons
cp -a ubuntu/resources/applications/. ~/.local/share/applications/
cp -a ubuntu/resources/icons/. ~/.local/share/icons/
```

## resources/applications

Launchers that replace or hide the system ones:

- `firefox_firefox.desktop`, `pinta_pinta.desktop`, `betternotes_betternotes.desktop` — Snap apps (`/snap/bin/…`)
- `org.mozilla.firefox-alt.desktop` — Firefox with the `Alt` profile (`firefox -p "Alt"`)
- `box.desktop`
- `display-im7.q16.desktop`, `info.desktop` — `Hidden=true`, to hide ImageMagick and TeXInfo

`mimeinfo.cache` is left out; it's generated.

## resources/icons/Yaru

Extra app icons over Ubuntu's Yaru theme, at each size (Inkscape, with links for `org.inkscape.Inkscape` and `inkscape-logo`, among others). The five SVGs loose in `Yaru/` itself (`firefox`, `org.gnome.Geary`, `passwords-app`, `zen`…) aren't in a size folder, so the theme doesn't use them; they're kept as they were.
