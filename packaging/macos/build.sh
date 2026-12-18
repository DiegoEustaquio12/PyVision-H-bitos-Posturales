#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
out="${1:-$(mktemp -d /tmp/pyvision-build.XXXXXX)}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
venv/bin/python packaging/macos/arte.py "$out"
venv/bin/python -m PyInstaller --noconfirm --clean --distpath "$out/dist" --workpath "$out/work" packaging/macos/PyVision.spec
app="$out/dist/PyVision.app"
xattr -cr "$app"
codesign --force --deep --sign - --timestamp=none "$app"
codesign --verify --deep --strict "$app"
venv/bin/python -m dmgbuild -s packaging/macos/dmg.py -D "app=$app" -D "background=$out/fondo.png" "Instalar PyVision" "$out/PyVision-0.1.2-macos-arm64.dmg"
hdiutil verify "$out/PyVision-0.1.2-macos-arm64.dmg"
