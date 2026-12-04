#!/usr/bin/env bash
# Rebuild the Capacitor www/ from the web app (run before every cap sync / gradle build).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p www/fonts
cp index.html www/index.html
cp chonck.svg www/chonck.svg
cp notepad.svg www/notepad.svg
cp fonts/*.woff2 www/fonts/
echo "www/ synced"
