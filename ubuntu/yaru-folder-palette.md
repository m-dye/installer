# Yaru folder colours

For drawing extra Yaru folder icons (such as `folder-projects`) in every accent colour.

## How Yaru does it

All folder icons are drawn once, in `icons/src/fullcolor/accented-full/places/folders.svg` in the [Yaru source](https://github.com/ubuntu/yaru), using two placeholder colours:

| Placeholder | Used for | Yaru's name |
|---|---|---|
| `#00ff03` (slime green) | folder body | `accent-color` |
| `#008502` | emblem on the folder | `accent-color-on-accent-color` |

Everything else is black and white shading layered on top, the same in every colour. `common/colorize-dummy-svg.py` only does a find-and-replace of those placeholders. The real colours come from Sass (`common/accent-colors.scss.in`): each accent's base colour, adjusted for contrast against a light or dark background. That's why the colours are hard to find written down anywhere.

## The colours

Worked out with Yaru's own Sass (December 2026 source), and checked against Ubuntu 26.04's built icons (`yaru-theme-icon` 26.04.5.1ubuntu): each body colour, plus Yaru's 15% white highlight, matches the shipped `folder-documents.png` within rounding in all 20 versions.

| Accent | Theme | Body | Emblem | Dark theme | Body | Emblem |
|---|---|---|---|---|---|---|
| default (orange) | `Yaru` | `#d33e05` | `#470105` | `Yaru-dark` | `#ff6825` | `#890203` |
| blue | `Yaru-blue` | `#0071e2` | `#000078` | `Yaru-blue-dark` | `#3c9aff` | `#063a99` |
| magenta | `Yaru-magenta` | `#b04ab1` | `#3c0141` | `Yaru-magenta-dark` | `#d970d8` | `#770478` |
| olive | `Yaru-olive` | `#4b8101` | `#022501` | `Yaru-olive-dark` | `#6aa831` | `#174c08` |
| prussiangreen | `Yaru-prussiangreen` | `#2f7f7e` | `#032327` | `Yaru-prussiangreen-dark` | `#53a5a1` | `#014a48` |
| purple | `Yaru-purple` | `#7661d6` | `#240067` | `Yaru-purple-dark` | `#9788fe` | `#462b9a` |
| red | `Yaru-red` | `#d7324f` | `#470103` | `Yaru-red-dark` | `#ff6276` | `#88021e` |
| sage | `Yaru-sage` | `#657869` | `#132217` | `Yaru-sage-dark` | `#869e88` | `#344635` |
| wartybrown | `Yaru-wartybrown` | `#8f6d4c` | `#351700` | `Yaru-wartybrown-dark` | `#b4926a` | `#5a3b19` |
| yellow | `Yaru-yellow` | `#a36600` | `#420900` | `Yaru-yellow-dark` | `#cc8b00` | `#6d3000` |

The emblem colours come from the same Sass run but couldn't be checked pixel by pixel, since the emblem is mostly covered by shading.

## Making a new folder icon

1. In `folders.svg`, copy an existing folder group (such as `folder-documents`), rename it `folder-projects` and replace its pictogram. Keep the placeholders `#00ff03` and `#008502`.
2. For each theme above, replace `#00ff03` with the body colour and `#008502` with the emblem colour, then export each size (16, 24, 32, 48, 256, and the @2x versions).
3. Put them in `~/.local/share/icons/<theme>/<size>/places/folder-projects.png`. That folder takes priority over the system Yaru, which has no `folder-projects` of its own.
