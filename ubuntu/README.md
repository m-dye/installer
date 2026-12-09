# Ubuntu

Kept for reference. No setup script yet; these are the files to restore by hand:

```bash
mkdir -p ~/.local/share/applications ~/.local/share/icons
cp -a ubuntu/resources/applications/. ~/.local/share/applications/
cp -a ubuntu/resources/icons/. ~/.local/share/icons/
```

See [`yaru-folder-palette.md`](yaru-folder-palette.md) for Yaru's folder colours in every accent, for making a `~/Projects` folder icon.

## resources/applications

Launchers that replace or hide the system ones:

- `firefox_firefox.desktop`, `pinta_pinta.desktop`, `betternotes_betternotes.desktop` — Snap apps (`/snap/bin/…`)
- `org.mozilla.firefox-alt.desktop` — Firefox with the `Alt` profile (`firefox -p "Alt"`)
- `box.desktop`
- `display-im7.q16.desktop`, `info.desktop` — `Hidden=true`, to hide ImageMagick and TeXInfo

`mimeinfo.cache` is left out; it's generated.

## resources/icons/Yaru

Extra app icons over Ubuntu's Yaru theme, at each size (Inkscape, with links for `org.inkscape.Inkscape` and `inkscape-logo`, among others).

## resources/icon-drafts

Icons still being worked on (`firefox`, `org.gnome.Geary`, `org.gnome.Geary-symbolic`, `passwords-app`, `zen`). Not ready to use, so they're kept outside `icons/` and aren't copied by the commands above.
