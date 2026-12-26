#!/bin/bash
# One continuous take. The recorder reports full range for limited-range YUV.
set -euo pipefail
cd "$(dirname "$0")/.."
studio=${VAMPIRE_STUDIO:?Choose the private seat scratch directory}
src="$studio/work/shift.mkv"
mkdir -p proof/shift
encode() {
    nice -n 15 ffmpeg -loglevel error -y -threads 2 -i "$src" -map 0:v:0 -an -map_metadata -1 -filter_threads 2 \
      -vf "setparams=range=limited,$2:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos,setsar=1" \
      -c:v libx264 -preset fast -threads 2 -crf "$3" -pix_fmt yuv420p -movflags +faststart \
      -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -t 14 "proof/shift/$1.mp4"
}
if [[ ${1:-} != portrait ]]; then encode vampire "scale=1920:1080" 14; fi
track='528*(1-(0.5-0.5*cos(PI*clip((t-1.42)/0.47,0,1)))+(0.5-0.5*cos(PI*clip((t-2.23)/0.72,0,1))))'
encode portrait "crop=864:1080:'$track':0,scale=1080:1350" 15
install -m 644 "$studio/work/certificate.png" proof/shift/certificate.png
