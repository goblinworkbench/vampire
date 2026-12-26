set -eu
[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && -z "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]] || exit 2
chmod 700 /run/v
ulimit -c 0
conf=/app/tests/seat.lua
if [[ ${1:-} == busy* ]]; then conf=/app/tests/busy/seat.lua; fi
WAYLAND_DISPLAY=/run/outer LD_PRELOAD=/app/build/nest.so Hyprland -c "$conf" >/out/nest.log 2>&1 &
compositor=$!
for i in {1..80}; do
  [[ -S /run/v/wayland-1 ]] && break
  kill -0 "$compositor" 2>/dev/null || break
  sleep .1
done
export WAYLAND_DISPLAY=wayland-1
export HYPRLAND_INSTANCE_SIGNATURE=$(ls /run/v/hypr/ |head -1)
if [[ ! -S /run/v/wayland-1 || -z "$HYPRLAND_INSTANCE_SIGNATURE" ]]; then
  ls -al /run/v
  tail -15 /out/nest.log /run/v/hypr/*/hyprland.log
  exit 1
fi
sleep .35
hyprctl configerrors
hyprctl output create headless
sleep .4
hyprctl -j monitors |jq '[.[]|{name,id,x,y,width,height,scale}]'
python /app/tests/wallpaper.py >/out/sky.log 2>&1 &
url=file:///support/chat.html
if [[ ${1:-} == prompt ]]; then url+=#unsaved; fi
if [[ ${1:-} == busy* ]]; then
    source /app/tests/busy/room.sh
    url=http://localhost:5173/#dress
    if [[ $1 == busy-film || $1 == busy-large ]]; then url=http://localhost:5173/; fi
fi
open_browser() {
/chromium/chromium --no-sandbox --test-type --disable-infobars --ozone-platform=wayland --disable-gpu --user-data-dir=/tmp/guest --no-first-run --no-default-browser-check --disable-background-networking --disable-component-update --disable-sync --disable-extensions --disable-features=Translate,OptimizationHints,MediaRouter --password-store=basic "$url" >>/out/browser.log 2>&1 &
}
open_browser
for i in {1..90}; do
    hyprctl clients -j | jq -e 'any(.[]; .class=="chromium-browser")' >/dev/null && break
    sleep .15
done
sleep 1.5
hyprctl clients -j | jq -c '.[]|{class,at,size,stableId,monitor}'
if [[ ${1:-} == busy* ]]; then
    hyprctl dismissnotify >/dev/null
    source /app/tests/busy/take.sh
    exit 0
fi
hyprctl dismissnotify >/dev/null
if [[ ${1:-} == prompt ]]; then source /app/tests/prompt.sh; exit 0; fi
if [[ ${1:-} == film ]]; then source /app/tests/film.sh; exit 0; fi
if [[ ${1:-} == dress ]]; then timeout 3 grim -o WAYLAND-1 /out/dress.png; exit 0; fi
if [[ ${1:-} == check ]]; then source /app/tests/check.sh; exit 0; fi
vampire --now >/out/flight.log 2>&1 &
vamp=$!
for i in {1..30};do grep -q 'Chromium' /out/flight.log && break; sleep .05; done
cat /out/flight.log
kill -0 $vamp || exit 1
sleep .8
timeout 3 grim -o WAYLAND-1 /out/zip.png
sleep 1.1
hyprctl -j activewindow |jq '.class'
hyprctl -j binds |jq '.[].key'
timeout 3 grim -o WAYLAND-1 /out/land.png
sleep 3.8
timeout 3 grim -o WAYLAND-1 /out/lean.png
sleep 1.9
timeout 3 grim -o WAYLAND-1 /out/card.png
wait "$vamp"
cat /out/flight.log
hyprctl -j binds |jq '.[].key'
cp Pictures/Vampire/*.png /out/posted.png
