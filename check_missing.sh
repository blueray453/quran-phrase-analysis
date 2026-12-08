#!/usr/bin/env bash
# compare_by_name.sh – for each of .csv and .json, compare distinct filenames
# between the main tree (excluding _merge) and ./_merge (and its subfolders).
# Filename-only comparison; no duplicate-name reporting.
set -euo pipefail

MAIN_LIST=$(mktemp)
MERGE_LIST=$(mktemp)
trap 'rm -f "$MAIN_LIST" "$MERGE_LIST"' EXIT

EXTENSIONS=("csv" "json")

if [ ! -d ./_merge ]; then
  echo "WARNING: ./_merge not found — merge lists will be empty." >&2
fi

for ext in "${EXTENSIONS[@]}"; do
  # 1) Distinct basenames outside _merge
  find . \
    -type d -name '_merge' -prune -o \
    -type f -iname "*.${ext}" -print0 \
    | xargs -0 -r -n1 basename \
    | sort -u > "$MAIN_LIST"

  # 2) Distinct basenames inside ./_merge and its subfolders
  if [ -d ./_merge ]; then
    find ./_merge -type f -iname "*.${ext}" -print0 \
      | xargs -0 -r -n1 basename \
      | sort -u > "$MERGE_LIST"
  else
    : > "$MERGE_LIST"
  fi

  printf '##################################################\n'
  printf '# %s files\n' "${ext^^}"
  printf '##################################################\n'
  printf 'Main tree: %d   |   _merge: %d\n\n' \
    "$(wc -l < "$MAIN_LIST")" "$(wc -l < "$MERGE_LIST")"

  echo "=== In _merge but MISSING from main tree (.${ext}) ==="
  comm -13 "$MAIN_LIST" "$MERGE_LIST"
  echo
  echo "=== In main tree but MISSING from _merge (.${ext}) ==="
  comm -23 "$MAIN_LIST" "$MERGE_LIST"
  echo
done