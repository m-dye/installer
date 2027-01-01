# Ideas for later

- **Rounder corners, as a separate theme.** About 8 px instead of the current
  6 px fill / 7 px border (stock Breeze is smaller); a gentle step, not GNOME's
  big curves. The stock-like `default/` override stays as it is. The radius has
  to agree everywhere: the panel background's fill, border, highlight, blur mask
  and shadow cutout; buttons, text fields and radio buttons; the task manager
  (its generator takes `R`); and Klassy's window corners. Build the panel
  background, mask and shadow from one radius with a script rather than by hand.
  Wait until the current theme has been lived with, so fixes land in one place.
  A good target radius: the Claude app's own window corners, so its window can use
  Klassy's decorations without the corners looking mismatched. Measure them from a
  screenshot at 2x before picking the number.
- **Dark tuning, for completeness.** The light setup already works in dark mode,
  but the 20% text-color borders and outlines (panel, buttons, fields, sliders,
  progress bars, frames) probably read too bright on dark. A Breeze Dark copy of
  the affected files with dimmer border opacities, including the solid panel.
- **Notification countdown bar.** Plasma draws it in code (2 px, accent color, stretched
  over the popup's border), so the theme can't style it; the setup script turns it off
  (`ShowPopupTimeout=false`). Revisit if Plasma ever makes it themeable or thinner.
- **Circular corners to match Klassy.** Breeze Curved's panel uses Breeze's corner shape
  (control points 1/3 of the radius from the corner), a little squarer than a circle: it cuts
  in 0.25 x radius, a circle 0.293 x radius. So Klassy's circles match it best at about 85% of
  the radius (13 px -> about 11 in Klassy). To match exactly, make `arc()` in
  `themes/make_curved.py` circular (control points 0.4477 x radius from the corner instead of
  1/3). The task tiles already use circular arcs.
- **Merkuro icons in Colloid's shape.** Colloid has no icons of its own for the Merkuro
  apps: Calendar links to the generic `calendar.svg` (our local link), Mail to
  `internet-mail`, Contacts to `addressbook`. Merkuro's own icons are nice but the wrong
  shape. Take their artwork (`/usr/share/icons/hicolor/*/apps/*merkuro*`) and put it on
  Colloid's app tile (its rounded square, size, shadow and gradient), as Colloid does for
  other apps, for all three so they match each other. Goes in `colloid/` for all three variants.
