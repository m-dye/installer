#!/usr/bin/env python3
"""Grow an SVG icon's canvas by a margin on every side, leaving the drawing as it is.

    pad-svg.py [-p PIXELS] [-o DIR] [--in-place] FILE...

By default it adds 1 px to each side (a 22 px icon becomes 24 px) and writes the
results to ./padded/, keeping the file names. --in-place overwrites the originals.
Handles .svg and .svgz. Only the root <svg> tag changes: width, height and viewBox.
"""
import argparse
import gzip
import os
import re
import sys

NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"


def fmt(x):
    return ("%.6f" % x).rstrip("0").rstrip(".")


def attr(tag, name):
    m = re.search(r'(?<![-\w:])%s\s*=\s*(["\'])(.*?)\1' % name, tag, re.S)
    return m.group(2) if m else None


def set_attr(tag, name, value):
    pat = r'((?<![-\w:])%s\s*=\s*)(["\'])(.*?)\2' % name
    if re.search(pat, tag, re.S):
        return re.sub(pat, lambda m: '%s%s%s%s' % (m.group(1), m.group(2), value, m.group(2)), tag, count=1, flags=re.S)
    return re.sub(r"^<svg\b", '<svg %s="%s"' % (name, value), tag, count=1)


def length(value):
    """A width/height in px, or None if it's missing or in other units (%, em, mm...)."""
    if value is None:
        return None
    m = re.fullmatch(r"\s*(%s)\s*(px)?\s*" % NUM, value)
    return float(m.group(1)) if m else None


def pad(text, px):
    m = re.search(r"<svg\b[^>]*>", text, re.S)
    if not m:
        raise ValueError("no <svg> tag")
    tag = m.group(0)
    w, h = length(attr(tag, "width")), length(attr(tag, "height"))
    vb = attr(tag, "viewBox")
    if vb:
        x, y, vw, vh = (float(v) for v in re.findall(NUM, vb)[:4])
    elif w is not None and h is not None:
        x, y, vw, vh = 0.0, 0.0, w, h
    else:
        raise ValueError("no viewBox and no width/height in px to work from")
    if w is None or h is None:  # no usable size: treat viewBox units as px
        w, h = vw, vh
    # The margin in viewBox units, so it's exactly `px` pixels on screen
    mx, my = px * vw / w, px * vh / h
    tag2 = set_attr(tag, "width", fmt(w + 2 * px))
    tag2 = set_attr(tag2, "height", fmt(h + 2 * px))
    tag2 = set_attr(tag2, "viewBox", " ".join(fmt(v) for v in (x - mx, y - my, vw + 2 * mx, vh + 2 * my)))
    return text[: m.start()] + tag2 + text[m.end():], (w, h)


def main():
    ap = argparse.ArgumentParser(description="Add a margin around SVG icons (default 1 px per side).")
    ap.add_argument("files", nargs="+")
    ap.add_argument("-p", "--pixels", type=float, default=1, help="margin per side in px (default 1)")
    ap.add_argument("-o", "--out", default="padded", help="output folder (default ./padded)")
    ap.add_argument("--in-place", action="store_true", help="overwrite the original files")
    a = ap.parse_args()

    failed = 0
    for path in a.files:
        try:
            zipped = path.endswith(".svgz")
            raw = gzip.open(path).read() if zipped else open(path, "rb").read()
            text, (w, h) = pad(raw.decode("utf-8"), a.pixels)
            dest = path if a.in_place else os.path.join(a.out, os.path.basename(path))
            os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
            data = text.encode("utf-8")
            with (gzip.open(dest, "wb") if zipped else open(dest, "wb")) as f:
                f.write(data)
            print("%s: %sx%s -> %sx%s  %s" % (path, fmt(w), fmt(h), fmt(w + 2 * a.pixels), fmt(h + 2 * a.pixels), dest))
        except Exception as e:  # keep going with the other files
            failed += 1
            print("%s: skipped (%s)" % (path, e), file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
