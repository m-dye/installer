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
- **A dark copy of the panel background** once its shapes are final: the same
  file with dimmer opacities, for the Breeze Dark Plasma style.
