set -eu
[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && "${WAYLAND_DISPLAY:-}" == wayland-1 ]] || exit 2
python /app/tests/finger.py 982,734,0 .1 click .25
hyprctl -j clients |jq -e 'any(.[]; .title|contains("Connected"))'
vampire --now --armed >/out/prompt.log 2>&1 &
v=$!
sleep 6.68
timeout 3 grim -o WAYLAND-1 /out/before-prompt.png
wait "$v"
sleep .4
timeout 4 grim -o WAYLAND-1 /out/prompt.png
hyprctl -j clients|jq -e 'any(.[]; .class=="chromium-browser")'
test "$(find Pictures/Vampire -name '*.png' 2>/dev/null|wc -l)" -eq 0
wtype -k Escape
sleep .5
hyprctl -j clients|jq -e 'any(.[]; .class=="chromium-browser")'
echo "PASS disposable tab stayed open after cancelling the prompt"
