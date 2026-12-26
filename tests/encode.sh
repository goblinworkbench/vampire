#!/bin/bash
# wf-recorder on this seat delivers TV-range YUV tagged full range.
set -euo pipefail
cd "$(dirname "$0")/.."
src=${1:-"$VAMPIRE_STUDIO/qa/take.mkv"}
mkdir -p proof
encode() {
    nice -n 12 ffmpeg -loglevel error -y -threads 3 -i "$src" -map 0:v:0 -an -filter_threads 2 \
      -vf "setparams=range=limited,$2:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv:flags=lanczos,setsar=1" \
      -c:v libx264 -preset fast -threads 3 -crf "$3" -pix_fmt yuv420p -movflags +faststart \
      -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -t 13 "proof/$1.mp4"
}
encode vampire "scale=1920:1080" 15
# Follow the actual flight for the portrait crop. End on precisely the starting frame.
track='656*(1-(0.5-0.5*cos(PI*clip((t-1.31)/0.53,0,1)))+(0.5-0.5*cos(PI*clip((t-2.42)/0.92,0,1))))'
encode vertical "crop=608:1080:'$track':0,scale=720:1280" 17
encode phone "fps=30,scale=1280:720" 19
