# Only inside the sealed seat with a disposable Chromium profile.
[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && "${WAYLAND_DISPLAY:-}" == wayland-1 && -e /limits/memory.max ]] || exit 2
chrome(){ hyprctl -j clients | jq -e 'any(.[]; .class=="chromium-browser")' >/dev/null; }
meter(){ awk '/^MemTotal:/{t=$2} /^MemAvailable:/{print "seat working set (KiB)", t-$2}' /proc/meminfo; }
meter
python /app/tests/finger.py 1260,472,0 .12
wf-recorder --no-dmabuf -D -r 60 -o WAYLAND-1 -c libx264 -p preset=ultrafast -p crf=12 -p threads=3 -x yuv420p -y -f /out/shift.mkv >/out/recorder.log 2>&1 &
cam=$!
sleep .47
kill -0 "$cam"
python /app/tests/finger.py 1260,472,0 865,451,.44 .1 click
sleep .15
test -s /tmp/joined
meter
vampire --now --armed >/out/shot.log 2>&1 &
v=$!
python /app/tests/finger.py 865,451,0 .18 1181,475,.42 1.65 1263,735,.62 846,605,.67 .41 822,575,.21 .42 1199,725,.6 1260,472,.66 &
hand=$!
sleep 6.97
cat /out/shot.log
wait "$hand"
chrome
for i in {1..33};do
    chrome || break
    sleep .035
done
if chrome; then echo "Chrome still open"; kill -INT "$cam"; wait "$cam"; exit 3; fi
touch /tmp/resolved
hyprctl eval 'hl.config({animations={enabled=true}}) relayout(true)'
sleep .65
meter
sleep 1.89
# Loop by opening a fresh copy of the same page while the paperwork falls.
open_browser
for i in {1..60}; do chrome && break; sleep .04; done
chrome
hyprctl eval 'relayout(false)'
sleep .5
touch /tmp/again
wait "$v"
sleep .68
kill -INT "$cam"
wait "$cam"
meter
hyprctl -j clients | jq -e 'any(.[];.title|contains("Hello, world."))'
cp Pictures/Vampire/*.png /out/certificate.png
hyprctl -j binds |jq -e 'all(.[]; .key!="Escape")'
cat /limits/memory.events
echo "peak" "$(cat /limits/memory.peak)"
cat /out/shot.log
