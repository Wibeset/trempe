#!/bin/bash
# Renders src/og.html into assets/og.png and, in English, assets/og-en.png (1200 by 630). Needs Chrome.
# One language only: scripts/og.sh en
cd "$(dirname "$0")/.."
PROFILE=$(mktemp -d); trap 'rm -rf "$PROFILE"' EXIT
for one in ${@:-fr en}; do
  OUT=og.png; [ "$one" = en ] && OUT=og-en.png
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --allow-file-access-from-files --user-data-dir="$PROFILE" --window-size=1200,630 --screenshot="$PWD/assets/$OUT" "file://$PWD/src/og.html#$one" 2>/dev/null
done
