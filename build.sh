#!/usr/bin/env bash
# Build dist/recorder_<version>_all.deb from pkg/. Prints the .deb path.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
version="$(sed -n 's/^Version: //p' pkg/DEBIAN/control)"
for f in pkg/usr/bin/*; do python3 -m py_compile "$f"; done
find pkg -name __pycache__ -prune -exec rm -rf {} +
find pkg -type d -exec chmod 755 {} +
find pkg -type f -exec chmod 644 {} +
chmod 755 pkg/usr/bin/*
mkdir -p dist
deb="dist/recorder_${version}_all.deb"
dpkg-deb --root-owner-group --build pkg "$deb" >/dev/null
echo "$HERE/$deb"
