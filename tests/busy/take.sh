[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && "${WAYLAND_DISPLAY:-}" == wayland-1 ]] || exit 2
echo "capacity" "$(cat /limits/memory.max)"
cat /limits/memory.events
if [[ $1 == busy-film || $1 == busy-large ]]; then
    for i in {1..90};do
        hyprctl -j clients |jq -e 'any(.[];.title|contains("Hello, world."))' >/dev/null && break
        sleep .1
    done
    hyprctl -j clients |jq -e 'any(.[];.title|contains("Hello, world."))'
fi
timeout 3 grim -o WAYLAND-1 /out/start.png
echo "process PSS"
for pid in $(pgrep -x chromium);do awk '/^Pss:/{print $2}' /proc/$pid/smaps_rollup; done |awk '{sum+=$1}END{print sum}'
if [[ $1 == busy-film || $1 == busy-rough ]]; then
    source /app/tests/busy/record.sh
    exit 0
fi
hyprctl eval 'hl.config({animations={enabled=true}}) relayout(true)'
sleep .65
hyprctl clients -j|jq -c '.[]|{class,at,size}'
timeout 3 grim -o WAYLAND-1 /out/layout.png
