#!/bin/bash
# Compile the credits separately. The installed program has no filmmaking code.
set -euo pipefail
cd "$(dirname "$0")/.."
studio=${VAMPIRE_STUDIO:?}
dest=$studio/credits
mkdir -p "$dest/native" "$studio/room"
cp *.blood build.sh compile.sh "$dest/"
cp native/*.c native/NOTICE "$dest/native/"
cp film/end.blood.in "$dest/main.blood"
cp film/end.c.in "$dest/native/end.c"
(cd "$dest"; BLOOD_CACHE=$studio/cache/credits ./build.sh)
nice -n 15 bwrap --unshare-all --die-with-parent --clearenv --ro-bind /usr /usr \
  --symlink usr/lib /lib64 --symlink usr/lib /lib --symlink usr/bin /bin \
  --ro-bind /etc/fonts /etc/fonts --ro-bind /var/cache/fontconfig /var/cache/fontconfig \
  --dev /dev --proc /proc --tmpfs /tmp --ro-bind "$dest" /art --ro-bind "$PWD" /src \
  --bind "$studio/room" /cut --setenv HOME /tmp --setenv PATH /usr/bin --setenv LANG C.UTF-8 \
  --chdir /cut bash -euc '
  set -o pipefail
  encode() {
      ffmpeg -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 30 -i - \
        -vf scale=out_color_matrix=bt709 -pix_fmt yuv420p -c:v libx264 -threads 2 -crf 10 -preset veryfast -colorspace bt709 "$1.mp4"
  }
  /art/vampire | encode end
  python /src/film/start.py | encode start
'
