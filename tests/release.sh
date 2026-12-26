#!/usr/bin/env bash
# Signed-out smoke test. Never execute the downloaded program.
set -euo pipefail
cd "$(dirname "$0")/.."
base=https://github.com/goblinworkbench/vampire
asset=$(grep -oE 'https://[^ ]+/vampire-linux-x86_64 ' README.md | cut -d' ' -f1)
[[ $asset == "$base"/releases/download/v*/vampire-linux-x86_64 ]]
tag=${asset%/*}
tag=${tag##*/}
digest=$(grep -oE '[0-9a-f]{64}  \$p' README.md | cut -d' ' -f1)
curl -qfsSL "$asset" | sha256sum | grep -Fx "$digest  -"
for film in specialist vampire portrait; do
    url="$base/raw/refs/tags/$tag/proof/shift/$film.mp4"
    grep -Fq "($url)" README.md
    curl -qfsSL "$url" | cmp - "proof/shift/$film.mp4"
    ffmpeg -v error -xerror -i "proof/shift/$film.mp4" -f null -
done
echo 'PASS release checksum and signed-out films'
