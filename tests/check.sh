set -eu
[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && "${WAYLAND_DISPLAY:-}" == wayland-1 ]] || exit 2
check_card_count(){ test "$(find Pictures/Vampire/ -name '*.png' 2>/dev/null | wc -l)" -eq "$1"; }
check_app(){ hyprctl clients -j|jq -e 'any(.[]; .class=="chromium-browser")' >/dev/null; }
start(){
    vampire --now "$@" > /out/current.log 2>&1 &
    v=$!
    for i in {1..35}; do grep -q Chromium /out/current.log && break; sleep .05; done
    grep Chromium /out/current.log
    kill -0 $v
}
check_clear(){
    check_app
    check_card_count 0
    hyprctl binds -j |jq -e 'all(.[];.key!="Escape")' >/dev/null
}
# Verify the one-shot PSI wait blocks without forcing any system-wide pressure.
vampire >/out/idle.log 2>&1 &
sleeper=$!
sleep .32
test "$(ps -o stat= -p "$sleeper"|cut -c1)" = S
grep -E '^(VmRSS|State)' /proc/"$sleeper"/status
grep "^Pss:" /proc/"$sleeper"/smaps_rollup
kill "$sleeper"
wait "$sleeper" || true
echo "PASS sleeping on PSI"
start --armed
sleep .3
wtype -k Escape
sleep .4
! kill -0 "$v" 2>/dev/null || exit 12
wait "$v"
check_clear
echo "PASS escape, binding cleanup, no certificate"
start
sleep 1.9
# Compare the displayed value with smaps_rollup across the real browser PIDs.
python - <<'PYTH'
import glob,re
pss=0
for file in glob.glob('/proc/[0-9]*/comm'):
    try:
        if open(file).read().strip()=='chromium':
            pss+=int(re.search(r'^Pss:\s+(\d+)',open(file[:-4]+'smaps_rollup').read(),re.M)[1])
    except FileNotFoundError:pass
shown=float(re.search(r'Chromium +(\d+\.\d+) GB',open('/out/current.log').read())[1])
assert abs(shown-pss*1024/1e9)<.09, (shown,pss)
print('PASS Chrome PSS',pss,'KiB vs',shown,'GB')
PYTH
hyprctl activewindow -j |jq -e '.class=="chromium-browser"'
python /app/tests/finger.py 950,650,0 .12 click
hyprctl cursorpos
sleep .2
hyprctl clients -j |jq -e 'any(.[]; .title|contains("Connected"))'
echo "PASS outside click reached the tab"
kill -0 "$v"
python /app/tests/finger.py 840,182,0 .2
timeout 3 grim -c -o WAYLAND-1 /out/stake.png
python /app/tests/finger.py 840,182,0 .08 click
sleep .14
timeout 3 grim -o WAYLAND-1 /out/dust.png
sleep 1
! kill -0 "$v" 2>/dev/null || exit 14
wait "$v"
check_clear
echo "PASS staked and Chromium open"
hyprctl eval 'hl.dispatch(hl.dsp.window.move({workspace="2",follow=false}))'
sleep .4
hyprctl clients -j |jq '.[0]|{at,size,monitor}'
start
sleep 2.3
timeout 3 grim -o HEADLESS-1 /out/second.png
wtype -k Escape
wait "$v"
check_clear
echo "PASS escape on second display"
start
wait "$v"
check_app
check_card_count 1
hyprctl binds -j |jq -e 'all(.[];.key!="Escape")' >/dev/null
echo "PASS full pretend visit left Chromium open, one saved card"
start --armed
sleep 6.7
check_app
echo "PASS still open during fold"
sleep 1.7
! check_app || exit 17
wait "$v"
cat /out/current.log
! check_app || exit 17
check_card_count 2
echo "PASS armed closed only the disposable browser"
