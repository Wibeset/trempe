#!/bin/bash
# Renders src/og.html into assets/og.png and, in French, assets/og-fr.png (1200 by 630). Needs Chrome.
# One language only: scripts/og.sh fr
cd "$(dirname "$0")/.."
PROFILE=$(mktemp -d); trap 'rm -rf "$PROFILE"' EXIT
for one in ${@:-en fr}; do
  OUT=og.png; [ "$one" = fr ] && OUT=og-fr.png
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --allow-file-access-from-files --user-data-dir="$PROFILE" --window-size=1200,630 --screenshot="$PWD/assets/$OUT" "file://$PWD/src/og.html#$one" 2>/dev/null
done
