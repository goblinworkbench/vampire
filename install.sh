#!/bin/bash
# Only the executable leaves the build environment.
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n ${BLOOD_BOX:-} ]]; then
    ./build.sh
else
    engine=${CONTAINER_ENGINE:-podman}
    command -v "$engine" >/dev/null || { echo 'Install Podman or set CONTAINER_ENGINE=docker.' >&2; exit 1; }
    mkdir -p build
    nice -n 15 "$engine" run --rm --memory=6g --memory-swap=6g --cpus=2 \
      --volume "$PWD:/source:ro" --volume "$PWD/build:/output:rw" \
      --env MAKEFLAGS=-j2 --env BLOOD_CC=/usr/bin/clang \
      docker.io/library/archlinux:base-devel /bin/bash -euc '
        nice -n 15 pacman -Syu --noconfirm --needed clang gtk4-layer-shell json-c curl
        mkdir -p /compiler /src
        cd /compiler
        curl --fail --location --silent --show-error --proto "=https" \
          https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-linux-x86_64.tar.gz -o release.tar.gz
        echo "1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8  release.tar.gz" | sha256sum --check --quiet
        tar xzf release.tar.gz
        export PATH=/compiler:$PATH
        cd /src
        cp -R /source/{native,*.blood,compile.sh} .
        nice -n 15 bash compile.sh
        install -m 755 vampire /output/vampire
      '
    install -m 755 build/vampire vampire
fi
dest=${PREFIX:-"$HOME/.local"}/bin/vampire
install -Dm755 vampire "$dest"
printf 'Installed %s\n' "$dest"
