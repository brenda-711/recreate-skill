#!/usr/bin/env bash
# new_kit.sh <slug>  -> creates ~/fc-social-posts/YYYY-MM-DD-NN-<slug>/ with ref/ clips/src/ fonts/ scripts/ specs/
set -euo pipefail
slug="${1:?slug}"; d=$(date +%F); root=~/fc-social-posts
nn=$(ls -d "$root/$d-"* 2>/dev/null | sed -E "s#.*/$d-([0-9]+)-.*#\1#" | sort -n | tail -1); nn=$(( ${nn:-0} + 1 ))
k="$root/$d-$(printf %02d $nn)-$slug"; mkdir -p "$k"/{ref,clips/src,fonts,scripts,specs}
printf '# %s exact recreates (%s)\n\n| V | Source | Len | Audio | Status |\n|---|---|---|---|---|\n' "$slug" "$d" > "$k/EXTRACTION.md"
echo "$k"
