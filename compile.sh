#!/bin/bash
# Runs inside the build container.
set -euo pipefail
echo "64eca06fd298496edcc7b99600f6f7dbee20939b64cfa46b2c255155e76c573d  $(command -v blood)" | sha256sum --check --quiet
if [[ ${1:-} == format-native ]]; then
    exec clang-format -i -style="{BasedOnStyle: LLVM, IndentWidth: 4, ColumnLimit: 110, SortIncludes: Never}" native/*.c
fi
mkdir -p build
if [[ -e tests/nest.c ]]; then
    clang -fPIC -shared tests/nest.c -lwayland-client -ldl -o build/nest.so
fi
flags=$(pkg-config --cflags gtk4-layer-shell-0 gtk4 json-c)
objects=()
for unit in native/*.c; do
    obj="build/$(basename "${unit%.c}").o"
    clang -std=gnu23 -O2 -Wall -Wextra -Wno-unused-parameter $flags -c "$unit" -o "$obj"
    objects+=("$obj")
done
ar rcs build/libnight.a "${objects[@]}"
# The compiler targets v3 by default, even when its own executable runs under QEMU.
export BLOOD_CPU=x86-64
compiler=(blood)
if [[ ${BLOOD_EMULATE:-0} == 1 ]]; then
    compiler=(qemu-x86_64 -cpu max "$(command -v blood)")
fi
if [[ $# == 0 ]]; then set -- build -o vampire; fi
"${compiler[@]}" "$@"
