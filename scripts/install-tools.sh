#!/usr/bin/env bash
# Install pinned Blood and, on Linux x86-64, APS into an empty, private directory.
set -euo pipefail

dest=${1:?supply an empty directory}
[[ -d $dest && -z $(ls -A "$dest") ]] || { echo "Expected an empty tool directory" >&2; exit 1; }
cd "$dest"

host="$(uname -s):$(uname -m)"
checksum=(sha256sum)
case "$host" in
  Linux:x86_64)
    platform=linux-x86_64
    digest=1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8
    ;;
  Linux:aarch64)
    platform=linux-arm64
    digest=248d179c4d42c238a05ab8508b5de2c9ee32782290532274e8056393e46d1e90
    ;;
  Darwin:arm64)
    platform=macos-arm64
    digest=7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128
    checksum=(shasum -a 256)
    ;;
  *)
    echo "No pinned Blood installer for $host" >&2
    exit 1
    ;;
esac

curl -fsSL --retry 3 -o blood.tgz \
  "https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-$platform.tar.gz"
echo "$digest  blood.tgz" | "${checksum[@]}" -c -
# Rebuild the standard archive to avoid a TLS relocation mismatch.
tar -xzf blood.tgz --exclude='*/std-archive/*'

if [[ $platform != linux-x86_64 ]]; then
  ./blood --version
  exit 0
fi

curl -fsSL --retry 3 -o aps.tgz \
  https://github.com/eddacraft/anvil-plan-spec/releases/download/v0.9.0/aps-x86_64-unknown-linux-gnu.tar.gz
echo '52b7620611eb51151b120938197ff905376cb0beda037b76d25f2790ec0ee2f5  aps.tgz' | sha256sum -c -
tar -xzf aps.tgz aps
./blood --version
./aps --version
