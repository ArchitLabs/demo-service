#!/bin/bash
# Build ShippingCheck.app from ShippingCheck/main.swift with the Swift compiler (Xcode's command line tools are
# enough). If the app is running, it is quit, so the next `open ShippingCheck.app` starts the new build.
set -euo pipefail
cd "$(dirname "$0")"
APP=ShippingCheck.app
NEW=$(mktemp -d)/$APP
mkdir -p "$NEW/Contents/MacOS"
swiftc -O -o "$NEW/Contents/MacOS/ShippingCheck" ShippingCheck/main.swift
cp ShippingCheck/Info.plist "$NEW/Contents/Info.plist"
codesign --force --sign - "$NEW" >/dev/null 2>&1
if pkill -x ShippingCheck; then
  echo "quit the running ShippingCheck"
fi
rm -rf "$APP"
mv "$NEW" "$APP"
echo "built $APP (open it with: open $APP)"
