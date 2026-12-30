#!/bin/bash
# Captures the app's screens for the site, at 9:41, into assets/screens/*.webp.
# Needs a Debug simulator build of ../training-ios (see its README) and cwebp.
# It works in a simulator of its own, deleted at the end.
set -euo pipefail
cd "$(dirname "$0")/.."
APP=${APP:-../training-ios/build/Build/Products/Debug-iphonesimulator/Trempe.app}
DEVICE=${DEVICE:-iPhone 18 Pro}
SCREENS=(${@:-builder tabata strength progress})
OUT=assets/screens
TMP=$(mktemp -d)
mkdir -p $OUT

SIM=$(xcrun simctl create "Trempe site" "$DEVICE")
trap 'xcrun simctl shutdown $SIM 2>/dev/null; xcrun simctl delete $SIM; rm -rf "$TMP"' EXIT
xcrun simctl bootstatus "$SIM" -b >/dev/null
xcrun simctl install "$SIM" "$APP"
xcrun simctl status_bar "$SIM" override --time 9:41 --batteryState charged --batteryLevel 100 --wifiBars 3 --cellularBars 4 --operatorName ""

for name in "${SCREENS[@]}"; do
  xcrun simctl launch --terminate-running-process "$SIM" ca.wibeset.Trempe -inMemoryStore -seedSampleData \
    -debugScreen "$name" -AppleLanguages "(fr-CA)" -AppleLocale fr_CA >/dev/null
  sleep 6
  xcrun simctl io "$SIM" screenshot "$TMP/$name.png" >/dev/null 2>&1
  cwebp -quiet -q 86 -resize 750 0 "$TMP/$name.png" -o "$OUT/$name.webp"
  echo "$name"
done
