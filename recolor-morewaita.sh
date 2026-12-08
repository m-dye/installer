#!/usr/bin/env bash
set -euo pipefail

# Usage: ./recolor-morewaita.sh [--install] [SOURCE_DIR] [OUTPUT_DIR]
# If SOURCE_DIR is not specified, checks /usr/share/icons/MoreWaita/scalable/places,
# falling back to the current directory if it does not exist.
# --install copies the results into the Accent Icons extension (so they survive it being
# switched off and on) and into any matching theme already in ~/.local/share/icons.
# Without OUTPUT_DIR, --install works in a temporary folder and leaves nothing behind.

EXT_ICONS="$HOME/.local/share/gnome-shell/extensions/accent-directories@taiwbi.com/icons"
LOCAL_ICONS="$HOME/.local/share/icons"

INSTALL=0
ARGS=()
for arg in "$@"; do
    case "$arg" in
        --install) INSTALL=1 ;;
        *) ARGS+=("$arg") ;;
    esac
done

SOURCE_DIR="${ARGS[0]:-}"
TEMP_OUTPUT=""
if [[ -n "${ARGS[1]:-}" ]]; then
    OUTPUT_BASE_DIR="${ARGS[1]}"
elif [[ $INSTALL -eq 1 ]]; then
    TEMP_OUTPUT="$(mktemp -d)"
    OUTPUT_BASE_DIR="$TEMP_OUTPUT"
    trap 'rm -rf "$TEMP_OUTPUT"' EXIT
else
    OUTPUT_BASE_DIR="./recolored_folders"
fi

python3 - "$SOURCE_DIR" "$OUTPUT_BASE_DIR" <<'EOF'
import os
import re
import sys

default_morewaita = "/usr/share/icons/MoreWaita/scalable/places"
input_arg = sys.argv[1].strip()

if input_arg:
    source_dir = os.path.abspath(input_arg)
elif os.path.isdir(default_morewaita):
    source_dir = default_morewaita
    print(f"No source directory passed. Using MoreWaita: {source_dir}")
else:
    source_dir = os.path.abspath(".")
    print(f"No source directory passed and MoreWaita not found. Using current dir: {source_dir}")

output_base = os.path.abspath(sys.argv[2])

# Palette maps for Adwaita Folder variants
# Source mapping:
#   #438de6 / #3f8ae5 -> Accent / backplate / stroke outline / glyphs
#   #a4caee           -> Front face fill
#   #62a0ea           -> Gradient base
#   #afd4ff           -> Gradient highlight 1
#   #c0d5ea           -> Gradient highlight 2
PALETTES = {
    "Adwaita-Blue-Default": {
        "#438de6": "#438de6",
        "#3f8ae5": "#438de6",
        "#a4caee": "#a4caee",
        "#62a0ea": "#62a0ea",
        "#afd4ff": "#afd4ff",
        "#c0d5ea": "#c0d5ea",
    },
    "Adwaita-Green": {
        "#438de6": "#3A944A",
        "#3f8ae5": "#3A944A",
        "#a4caee": "#9ac8a2",
        "#62a0ea": "#55a263",
        "#afd4ff": "#a8cfaf",
        "#c0d5ea": "#a8cfaf",
    },
    "Adwaita-Orange": {
        "#438de6": "#ED5B00",
        "#3f8ae5": "#ED5B00",
        "#a4caee": "#f5ab7c",
        "#62a0ea": "#ef7123",
        "#afd4ff": "#f7b68e",
        "#c0d5ea": "#f7b68e",
    },
    "Adwaita-Pink": {
        "#438de6": "#D56199",
        "#3f8ae5": "#D56199",
        "#a4caee": "#e9aeca",
        "#62a0ea": "#da77a7",
        "#afd4ff": "#ecb9d2",
        "#c0d5ea": "#ecb9d2",
    },
    "Adwaita-Purple": {
        "#438de6": "#9141AC",
        "#3f8ae5": "#9141AC",
        "#a4caee": "#c69ed4",
        "#62a0ea": "#a05bb7",
        "#afd4ff": "#ceabda",
        "#c0d5ea": "#ceabda",
    },
    "Adwaita-Red": {
        "#438de6": "#E62D42",
        "#3f8ae5": "#E62D42",
        "#a4caee": "#f2939e",
        "#62a0ea": "#e94a5c",
        "#afd4ff": "#f4a2ab",
        "#c0d5ea": "#f4a2ab",
    },
    "Adwaita-Slate": {
        "#438de6": "#6F8396",
        "#3f8ae5": "#6F8396",
        "#a4caee": "#b5bfc9",
        "#62a0ea": "#8394a4",
        "#afd4ff": "#bfc8d0",
        "#c0d5ea": "#bfc8d0",
    },
    "Adwaita-Teal": {
        "#438de6": "#2190A4",
        "#3f8ae5": "#2190A4",
        "#a4caee": "#8dc6d0",
        "#62a0ea": "#409fb0",
        "#afd4ff": "#9dced6",
        "#c0d5ea": "#9dced6",
    },
    "Adwaita-Yellow": {
        "#438de6": "#C88800",
        "#3f8ae5": "#C88800",
        "#a4caee": "#e2c27c",
        "#62a0ea": "#cf9823",
        "#afd4ff": "#e6ca8e",
        "#c0d5ea": "#e6ca8e",
    },
}

if not os.path.isdir(source_dir):
    print(f"Error: Source directory '{source_dir}' does not exist.")
    sys.exit(1)

# Scan for SVG files and filter out any with 'legacy' in their filename
raw_files = [f for f in os.listdir(source_dir) if f.lower().endswith(".svg")]
svg_files = [f for f in raw_files if "legacy" not in f.lower()]
ignored_count = len(raw_files) - len(svg_files)

if ignored_count > 0:
    print(f"Ignored {ignored_count} legacy file(s).")

if not svg_files:
    print(f"No non-legacy SVG files found in '{source_dir}'.")
    sys.exit(1)

print(f"Processing {len(svg_files)} SVG file(s) from {source_dir}.")

for folder_name, mapping in PALETTES.items():
    dest_dir = os.path.join(output_base, folder_name, "scalable", "places")
    os.makedirs(dest_dir, exist_ok=True)

    # Compile regex pattern to match all source colors case-insensitively
    pattern = re.compile("|".join(re.escape(k) for k in mapping.keys()), re.IGNORECASE)

    for fname in svg_files:
        src_path = os.path.join(source_dir, fname)
        dst_path = os.path.join(dest_dir, fname)

        with open(src_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        # Substitute matches preserving matching map key
        recolored = pattern.sub(lambda m: mapping[m.group(0).lower()], content)

        with open(dst_path, "w", encoding="utf-8") as f:
            f.write(recolored)

    print(f" -> Generated {len(svg_files)} icons in: {dest_dir}")

print("\nAll palettes successfully processed.")
EOF

[[ $INSTALL -eq 1 ]] || exit 0

echo
if [[ -d "$EXT_ICONS" ]]; then
    cp -r "$OUTPUT_BASE_DIR"/. "$EXT_ICONS"/
    echo "Installed into the Accent Icons extension: $EXT_ICONS"
else
    echo "Accent Icons extension not found at $EXT_ICONS; skipped."
fi

# Update themes the extension has already copied out, so the change shows without
# switching it off and on. Themes it hasn't copied yet are left for it to create.
for theme in "$OUTPUT_BASE_DIR"/*/; do
    name="$(basename "$theme")"
    if [[ -d "$LOCAL_ICONS/$name" ]]; then
        cp -r "$theme". "$LOCAL_ICONS/$name"/
        [[ -f "$LOCAL_ICONS/$name/icon-theme.cache" ]] && gtk-update-icon-cache -qf "$LOCAL_ICONS/$name"
        echo "Updated $LOCAL_ICONS/$name"
    fi
done
