#!/usr/bin/env bash
# Installs the toolchain into $POCKETMMD_HOME (default ~/.pocketmmd). Official npm / PyPI only.
set -e
export H="${POCKETMMD_HOME:-$HOME/.pocketmmd}"; mkdir -p "$H"; cd "$H"
[ -f package.json ] || echo '{"name":"pocketmmd-tools","private":true}' > package.json
npm i --silent three@0.160.0 puppeteer-core@23 node-unrar-js
python3 -c "import numpy,scipy,librosa,soundfile,PIL" 2>/dev/null || pip install -q numpy scipy librosa soundfile pillow --break-system-packages || pip install -q numpy scipy librosa soundfile pillow
command -v ffmpeg >/dev/null || { echo "MISSING ffmpeg"; exit 1; }
C="${CHROME:-$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)}"
[ -n "$C" ] && echo "chrome: $C" || { echo "MISSING Chrome. Try: npx @puppeteer/browsers install chrome@stable, then export CHROME=<path>. On Node 18 or 20 use @puppeteer/browsers@2.5.0"; exit 1; }
echo "ok: three $(grep -m1 '"version"' node_modules/three/package.json | tr -dc 0-9.), $(ffmpeg -version | head -1 | cut -c1-30)"
