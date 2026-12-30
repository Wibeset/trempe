#!/bin/bash
# Renders src/og.html into assets/og.png (1200 by 630). Needs Chrome.
cd "$(dirname "$0")/.."
PROFILE=$(mktemp -d); trap 'rm -rf "$PROFILE"' EXIT
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --allow-file-access-from-files --user-data-dir="$PROFILE" --window-size=1200,630 --screenshot="$PWD/assets/og.png" "file://$PWD/src/og.html" 2>/dev/null
