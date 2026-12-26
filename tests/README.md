# Projection booth

## Run it

In a fresh checkout, `./install.sh` builds in an ephemeral Arch container under Podman. It streams the sources and executable over pipes so no checkout relabeling is required. The upstream compiler requires x86-64-v3. On older x86-64 CPUs the container uses QEMU for the compiler and targets baseline x86-64 for the program. Set `CONTAINER_ENGINE=docker` for Docker. It puts just the program in `$HOME/.local/bin` or `$PREFIX/bin`. It installs no hotkey or service. The desktop needs Hyprland with Lua IPC, GTK4, gtk4-layer-shell, json-c and a readable process table. On Arch, GTK4 links the Vulkan loader. The overlay selects Cairo and works without a Vulkan device. On Hyprland 0.57 a manual shortcut looks like this.

```lua
hl.bind("SUPER + SHIFT + F12", hl.dsp.exec_cmd("vampire --now"))
```

`vampire --sheets` draws the original three designs and `vampire --auditions` draws the three night-shift candidates. Run in the checkout with the art directory present. The first night-shift design retained the flyaway curl and the wide ears at 40 pixels.

## Build offline

The verified [Blood v0.0.19 Linux release](https://github.com/anomalyco/blood/releases/expanded_assets/v0.0.19) and Clang can also run inside Bubblewrap. Set `BLOOD_BOX` to an extracted toolchain tree with Blood and its archive digest in `root/.blood/toolchains/v0.0.19` and Clang in `sys/usr/bin`. The checks in [build.sh](../build.sh) and [compile.sh](../compile.sh) pin both archive and compiler. The offline setup mounts system headers and libraries read-only. Set `BLOOD_CACHE` to use a separate disk for the cache. Run `./build.sh && ./build.sh test`. Both builders use nice, two CPU cores or less and a 6 GiB cap without swap.

Blood owns the command, app policy, ranking, drawing and both endings. The C adapter implements the compositor, Cairo primitives and process reads. Blood’s [Wayland backend](https://github.com/anomalyco/blood/blob/dev/pkg/ui/linux/wayland_linux.c) demonstrates an empty input region. Here it follows the opaque pixels of the character. GTK never requests keyboard focus. A non-consuming Hyprland Escape binding expires even after a crash. [Linux PSI](https://docs.kernel.org/accounting/psi.html) wakes a one-shot watcher at 200 ms of memory stalls in two seconds.

Only recognized app IDs paired with matching executables qualify. Terminals, desktops, credential stores, dictation tools, T3 Code and unknown clients are excluded. The app sums readable PSS once per PID across window process trees. Restricted processes can make it an underestimate. If several visible windows share an app, the most recently focused wins. This is the app’s bill, even when closing one window would free less.

During the wind-up, grim with `-T` can supply one window texture by its verified stable ID. The pixels stay in memory and are discarded after the fold. A plain paper fold substitutes if unavailable. There is no whole-screen fallback. Certificates use only a fixed app label, a number and a randomly chosen line. Moving or replacing the target cancels the close. An armed visit rechecks identity and geometry, then requests the usual close. If the window stays open for a prompt, the visitor leaves without a card. Esc cannot undo a close already sent.

## Hidden desktop

The test harness needs oma-use bg, a Sway seat, Hyprland, wtype, grim, wf-recorder, PyGObject, foot, btop, mpv, FFmpeg and JetBrains Mono Nerd Font. The supplied render-device bindings reflect the test rig. Set `VAMPIRE_STUDIO` to an empty scratch directory. Extract Chromium into `browser/usr/lib/chromium` under it. The filmed package was Chromium 159.0.8154.112-1 with SHA-256 `51d038b3034f99aee5a087b42ea00696b6d20ca5a767f2ebdd9e9113e1ea34fd`.

Run fixtures only through [hidden.sh](hidden.sh). It mounts one isolated Sway socket into a private network, PID namespace and disposable home. Chromium’s internal sandbox is off only inside this offline seat. Nested Hyprland drives 1920 × 1080 at 1× and 1600 × 1000 at 1.25×. A test shim negotiates the outer compositor’s xdg-shell version.

- `./tests/hidden.sh check` checks sleep, focus, Escape, click-through, PSS, dust, a full pretend visit, the second monitor and a normal armed close.
- `./tests/hidden.sh prompt` exercises Chromium’s unsaved-work dialog and cancels it.
- `./tests/hidden.sh busy-rough` rehearses with a small allocation. `./tests/hidden.sh busy-film` records the full take. The larger seat requires 18 GiB available, a quiet pressure reading and a private 6 GiB cgroup.
- `./film/raw.sh` makes the silent 14-second recording and tracked 4:5 crop. The opening click, visitor, fold, close, meter recovery, certificate and page reopening all occur in the same take.

The support session is a scripted OpenCode parody in a real terminal. The left editor and bottom bar use invented content. The agent log scrolls in a second terminal. The corner movie is an original silent loop from [road.py](busy/road.py). Hyprland positions and resizes the windows for the scene. Those cues belong to the set. The program itself never arranges other windows or launches a browser.

One localhost page displays “Hello, world.” and touches 75 chunks of 61 MiB in three workers. Before recording, an independent read of Chromium PSS gave **4,998,988 KiB**. The program showed **5.1 GB**. Real btop and the large meter use a private view of the seat’s memory counters. Its working set, current usage minus inactive file cache, fell from 5,324,248 to 537,588 KiB. The peak stayed below the cap with zero OOM events. The card and the meter measure different things.

## The short film

[Bloodshot v0.1.1](https://github.com/anomalyco/bloodshot/releases/expanded_assets/v0.1.1) for Linux x64 came from the archive with SHA-256 `81e318b5fcd81b150e132d4a982801979933cabb27cb2b17d537fe5045decb1f`. Put its binary under `kit/bloodshot` in the scratch directory. It needs FFmpeg 8 libraries in `kit/lib` if the system ABI is newer. The [shared LGPL build](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases) used here had SHA-256 `5e5f9c3df662dab4d5de733e7a12551d8cc5c0a31441a5b2ddc36d5b6b8c6d24`.

Run `./film/art.sh && ./film/render.sh` with the offline build environment. The intro uses Cairo. The credits compile a separate Blood entry point using the same character rig. The [edit](../film/cut.py) uses the finished raw take, including close-ups of the real meter and a replay of its drop. All [sound effects](../film/foley.py) are synthesized. Bloodshot cuts, frames, syncs and renders 729 frames at 30 fps with its software FFmpeg engine. A final stream copy moves the MP4 index to the front.
