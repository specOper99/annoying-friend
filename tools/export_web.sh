#!/usr/bin/env bash
# Builds the browser version into build/web. Needs Godot 4.6 as `godot` (or in
# $GODOT) with its web export templates installed, and xz.
set -euo pipefail
cd "$(dirname "$0")/.."
out=build/web
mkdir -p "$out"
touch build/.gdignore
"${GODOT:-godot}" --headless --path . --export-release Web "$out/index.html"
"${GODOT:-godot}" --headless --path . --script res://tools/pack.gd -- "$PWD/$out"
cp web/xz.js "$out"
# Everything large in one tight piece each; web/shell.html unpacks them. Four at
# a time, the engine first because it takes longest.
mv "$out/index.wasm" "$out/engine.bin"
squeeze() { xz -c --check=crc32 --lzma2=preset=9e,dict=32MiB,"$1" "$2" > "$2.tmp" && mv "$2.tmp" "$2"; }
export -f squeeze
{ echo "lc=4,lp=0,pb=0 $out/engine.bin"; printf 'lc=0,lp=2,pb=2 %s\n' "$out"/*.pck; } | xargs -P 4 -L 1 bash -c 'squeeze "$0" "$1"'
python3 - "$out/index.html" <<'END' # too long for sed's command line
import base64, sys
page = open(sys.argv[1]).read()
logo = base64.b64encode(open("assets/menus/logo.webp", "rb").read()).decode()
open(sys.argv[1], "w").write(page.replace("LOADING_LOGO", logo))
END
sed -i.bak "s|LOADING_PICTURE|$(base64 < web/loading.webp | tr -d '\n')|" "$out/index.html"
sizes=""
for file in "$out"/*.pck "$out/engine.bin"; do
	sizes="$sizes'$(basename "$file")': $(wc -c < "$file" | tr -d ' '), "
done
sed -i.bak "s/SIZES = {}/SIZES = { ${sizes%, } }/" "$out/index.html"
rm "$out/index.html.bak"
ls -l "$out" | awk '$5 > 500000 { printf "%6.2f MB  %s\n", $5 / 1e6, $9 }'
echo "Built $out. Serve it over http, for example: python3 -m http.server -d $out"
