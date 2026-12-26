#!/bin/bash
# Only the private Sway socket is mounted. No host home, outside PIDs or network.
set -euo pipefail
cd "$(dirname "$0")/.."
room=${VAMPIRE_STUDIO:?Choose a scratch directory for the private seat}
out="$room/qa"
limit=5G
extra=()
if [[ ${1:-} == busy* ]]; then
  limit=6G
  out="$room/work"
  mkdir -p "$out"
  awk '/^MemAvailable:/ {exit !($2>18874368)}' /proc/meminfo || { echo "Not enough RAM to film safely"; exit 1; }
  awk '/^full/ {split($2,a,"="); exit !(a[2]<2)}' /proc/pressure/memory || { echo "Memory stalls are high. Pausing."; exit 1; }
  head -c 512 /dev/zero > "$out/meminfo"
  extra=(--ro-bind "$out/meminfo" /proc/meminfo --ro-bind "$PWD/tests/meal.html" /support/index.html)
fi
browser="$room/browser/usr/lib/chromium"
mkdir -p "$out"
printf "studio:x:%s:%s::/home/studio:/bin/bash\n" "$(id -u)" "$(id -g)" > "$out/users"
export OMA_USE_NO_LIVE_LAUNCH=1
name="crumb$$"
oma-use bg --session "$name" start --size 1920x1080 >/dev/null
trap 'oma-use bg --session "$name" stop >/dev/null' EXIT
socket=$(eval "$(oma-use bg --session "$name" env)" && echo "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY")
[[ "$socket" == */oma-use-bg-"$name"/wayland-* && -S "$socket" ]] || { echo "No hidden seat"; exit 1; }
systemd-run --user --scope -q -p MemoryMax="$limit" -p MemorySwapMax=0 nice -n 8 /bin/bash -ec '
  group="/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)"
  exec bwrap --unshare-all --die-with-parent --new-session --clearenv --ro-bind "$group" /limits "$@"
 ' -- \
 --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib /lib64 \
 --ro-bind "$out/users" /etc/passwd --ro-bind /etc/fonts /etc/fonts --ro-bind /etc/ld.so.cache /etc/ld.so.cache --ro-bind-try /var/cache/fontconfig /var/cache/fontconfig \
 --ro-bind /etc/mime.types /etc/mime.types --ro-bind /sys /sys --proc /proc --dev /dev --tmpfs /dev/shm \
 "${extra[@]}" --dev-bind /dev/dri/renderD128 /dev/dri/renderD128 --dev-bind /dev/nvidia0 /dev/nvidia0 \
 --dev-bind /dev/nvidiactl /dev/nvidiactl --dev-bind /dev/nvidia-modeset /dev/nvidia-modeset \
 --dev-bind /dev/nvidia-uvm /dev/nvidia-uvm --tmpfs /tmp --tmpfs /run --tmpfs /home \
 --dir /home/studio --dir /run/v --ro-bind "$socket" /run/outer --ro-bind "$browser" /chromium \
 --ro-bind "$PWD/tests/meal.html" /support/chat.html --ro-bind "$PWD" /app --ro-bind "$HOME/.local/lib/oma-use/oma-use-bg-pointer.py" /pointer.py --bind "$out" /out \
 --setenv HOME /home/studio --setenv USER studio --setenv XDG_RUNTIME_DIR /run/v --setenv LANG C.UTF-8 \
 --setenv PATH /app:/usr/bin --setenv GDK_BACKEND wayland --setenv GTK_A11Y none --setenv GSK_RENDERER cairo \
 --setenv HYPRLAND_NO_SD_VARS 1 --setenv HYPRLAND_NO_SD_NOTIFY 1 --setenv XDG_CURRENT_DESKTOP Hyprland \
 --chdir /home/studio timeout 65 dbus-run-session -- bash /app/tests/stage.sh "$@" 2>"$out/seat.log"
