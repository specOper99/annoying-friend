#!/usr/bin/env bash
# Builds the browser version into build/web. Needs Godot 4.6 as `godot` (or in
# $GODOT) with its web export templates installed.
set -euo pipefail
cd "$(dirname "$0")/.."
out=build/web
mkdir -p "$out"
touch build/.gdignore
"${GODOT:-godot}" --headless --path . --export-release Web "$out/index.html"
gzip -9 -n -c "$out/index.wasm" > "$out/engine.bin"
rm "$out/index.wasm"
sed -i.bak "s/ENGINE_BYTES = 1e7/ENGINE_BYTES = $(wc -c < "$out/engine.bin" | tr -d ' ')/" "$out/index.html"
rm "$out/index.html.bak"
echo "Built $out. Serve it over http, for example: python3 -m http.server -d $out"
