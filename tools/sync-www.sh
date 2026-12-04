#!/usr/bin/env bash
# Rebuild the Capacitor www/ from the web app (run before every cap sync / gradle build).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p www
cp index.html www/index.html
cp chonck.svg www/chonck.svg
echo "www/ synced"
