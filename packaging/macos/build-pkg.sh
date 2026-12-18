#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
app="$(cd "$(dirname "${1:?Indica la ruta de PyVision.app}")" && pwd)/$(basename "$1")"
out="${2:-$(mktemp -d /tmp/pyvision-pkg.XXXXXX)}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
codesign --verify --deep --strict "$app"
pkgbuild --component "$app" --install-location /Applications --identifier org.pyvision.solutions.pkg --version 0.1.0 "$out/PyVision-component.pkg"
productbuild --synthesize --package "$out/PyVision-component.pkg" "$out/Distribution.xml"
venv/bin/python packaging/macos/pkg.py "$out"
productbuild --distribution "$out/Distribution.xml" --resources "$out/resources" --package-path "$out" "$out/PyVision-0.1.0-macos-arm64.pkg"
pkgutil --check-signature "$out/PyVision-0.1.0-macos-arm64.pkg" || true
