set -eu
[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && "${WAYLAND_DISPLAY:-}" == wayland-1 ]] || exit 2
# Screen capture entirely inside the isolated compositor. A browser click is just a staging cue.
python /app/tests/finger.py 1157,776,0 .15
wf-recorder --no-dmabuf -D -r 60 -o WAYLAND-1 -c libx264 -p preset=ultrafast -p crf=12 -p threads=3 -x yuv420p -y -f /out/take.mkv >/out/take.log 2>&1 &
cam=$!
sleep .52
kill -0 "$cam"
python /app/tests/finger.py 1157,776,0 980,734,.48 .11 click
sleep .18
hyprctl cursorpos
hyprctl -j clients | jq ".[0].title"
timeout 3 grim -o WAYLAND-1 /out/beat.png
hyprctl -j clients | jq -e 'any(.[]; .title|contains("Connected"))' >/dev/null
vampire --now >/out/shot.log 2>&1 &
v=$!
python /app/tests/finger.py 980,734,0 .18 1167,770,.38 1.55 1276,348,.72 851,176,.65 .46 818,140,.18 .44 1172,318,.45 1222,776,.59 .25 1157,776,.28 &
hand=$!
wait "$v"
wait "$hand"
sleep .34
kill -INT "$cam"
wait "$cam"
cp Pictures/Vampire/*.png /out/certificate.png
hyprctl -j clients |jq -e 'any(.[]; .class=="chromium-browser")'
hyprctl -j binds |jq -e 'all(.[]; .key!="Escape")'
cat /out/shot.log
