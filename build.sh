#!/usr/bin/env bash
# Build dist/recorder_<version>_all.deb from pkg/. Prints the .deb path.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
version="$(sed -n 's/^Version: //p' pkg/DEBIAN/control)"
# Stray bytecode (e.g. from tests importing the app) must never break the build or ship.
find pkg -name __pycache__ -prune -exec rm -rf {} +
# Syntax check without writing bytecode.
for f in pkg/usr/bin/*; do
  python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$f"
done
find pkg -type d -exec chmod 755 {} +
find pkg -type f -exec chmod 644 {} +
chmod 755 pkg/usr/bin/*
mkdir -p dist
deb="dist/recorder_${version}_all.deb"
dpkg-deb --root-owner-group --build pkg "$deb" >/dev/null
echo "$HERE/$deb"
