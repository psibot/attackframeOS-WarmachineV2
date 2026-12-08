#!/usr/bin/env bash
# Run from the repo root (attackframeOS-WarmachineV2/) AFTER extracting this bundle there.
# Adds the 20 wallpaper names to names.tsv (idempotent). SVGs + icon themes are already
# placed by the extraction into assets/wallpapers/ and assets/icon-themes/.
set -euo pipefail
cd "$(dirname "$0")/.."
tsv=assets/wallpapers/names.tsv
[ -f "$tsv" ] || { echo "ERROR: $tsv not found — run this from the repo root after extracting at the repo root" >&2; exit 1; }
added=0
while IFS= read -r line; do
  [ -z "$line" ] && continue
  slug=${line%%$'\t'*}
  if ! grep -qE "^${slug}([[:space:]]|$)" "$tsv"; then printf '%s\n' "$line" >> "$tsv"; added=$((added+1)); fi
done < _warmachine-assets/names.add.tsv
echo "names.tsv: $added new wallpaper line(s) added ($(wc -l < "$tsv") total)"
echo "wallpapers present: $(ls assets/wallpapers/*.svg | wc -l) svg"
echo "icon themes: $(ls -d assets/icon-themes/AttackFrame-* | wc -l) found"
echo "Done. Rebuild with ./build.sh"
