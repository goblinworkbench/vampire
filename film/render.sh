#!/bin/bash
# Run the standalone Bloodshot editor and its software renderer, without access to the desktop.
set -euo pipefail
cd "$(dirname "$0")/.."
s=${VAMPIRE_STUDIO:?}
echo "bf886265e9b30ecf06be595255aa6683e18d55e8ca657ff958ae44ed60d9cf23  $s/kit/bloodshot" | sha256sum --check --quiet
mkdir -p "$s/room"
cp proof/shift/vampire.mp4 "$s/room/"
systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=190% \
  nice -n 15 bwrap --unshare-all --die-with-parent --new-session --clearenv \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib /lib64 \
  --ro-bind /etc/fonts /etc/fonts --ro-bind /var/cache/fontconfig /var/cache/fontconfig \
  --dev /dev --proc /proc --tmpfs /tmp --ro-bind "$s/kit" /kit --bind "$s/room" /work \
  --ro-bind "$PWD/film" /film --setenv LD_LIBRARY_PATH /kit/lib --setenv LANG C.UTF-8 \
  --setenv HOME /tmp --setenv PATH /kit:/usr/bin --chdir /work bash -euc '
    python /film/foley.py
    python /film/cut.py >cut.json
    bloodshot project inspect cut.json >inspect.log
    bloodshot project render cut.json -o short.mp4
  '
nice -n 15 ffmpeg -v error -y -i "$s/room/short.mp4" -map_metadata -1 -c copy -movflags +faststart proof/shift/specialist.mp4
