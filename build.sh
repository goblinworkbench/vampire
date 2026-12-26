#!/bin/bash
# Run the pinned Blood toolchain in a networkless, unprivileged Bubblewrap container.
set -euo pipefail
cd "$(dirname "$0")"
B=${BLOOD_BOX:?Set BLOOD_BOX to the extracted toolchain directory}
cache=${BLOOD_CACHE:-"$PWD/.blood"}
R=$B/root/.blood/toolchains/v0.0.19
test "$(cat "$R/.archive-sha256")" = 1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8
echo "64eca06fd298496edcc7b99600f6f7dbee20939b64cfa46b2c255155e76c573d  $R/blood" | sha256sum -c --quiet
mkdir -p build .blood "$cache"
exec systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=190% \
  nice -n 15 bwrap --unshare-all --die-with-parent --ro-bind /usr /usr \
  --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib /lib64 \
  --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$B" /box --bind "$PWD" /src --bind "$cache" /src/.blood --chdir /src \
  --clearenv --setenv PATH /box/root/.blood/toolchains/v0.0.19:/box/sys/usr/bin:/usr/bin \
  --setenv LANG C.UTF-8 --setenv HOME /tmp --setenv LD_LIBRARY_PATH /box/sys/usr/lib \
  --setenv BLOOD_CC /box/sys/usr/bin/clang --setenv MAKEFLAGS -j2 \
  /bin/bash compile.sh "$@"
