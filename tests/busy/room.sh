[[ "${XDG_RUNTIME_DIR:-}" == /run/v && -S /run/outer && "${WAYLAND_DISPLAY:-}" == wayland-1 ]] || exit 2
python -m http.server --directory /support --bind 127.0.0.1 5173 >/out/server.log 2>&1 &
python /app/tests/busy/metrics.py >/out/metrics.log 2>&1 &
for pane in ram editor bar; do python /app/tests/busy/studio.py "$pane" >"/out/$pane.log" 2>&1 & done
sleep .25
foot -c /app/tests/busy/foot.ini -o font="JetBrainsMono Nerd Font:size=9.2" -o pad=4x6 -a shift-vitals btop --force-utf -c /app/tests/busy/btop.conf > /out/btop.log 2>&1 &
foot -c /app/tests/busy/foot.ini -o font="JetBrainsMono Nerd Font:size=26" -o pad=16x4 -o line-height=28 -o colors-dark.background=101011 -a shift-support python -u /app/tests/busy/support.py >/out/support.log 2>&1 &
foot -c /app/tests/busy/foot.ini -a shift-agents python -u /app/tests/busy/scroll.py > /out/foot.log 2>&1 &
mpv --no-config --no-input-default-bindings --no-audio --vo=wlshm --loop-file=inf --wayland-app-id=shift-film --no-osc --no-border --no-keepaspect-window /app/tests/busy/drive.mp4 > /out/movie.log 2>&1 &
sleep .5
