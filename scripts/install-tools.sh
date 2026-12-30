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
    digest=6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b
    ;;
  Linux:aarch64)
    platform=linux-arm64
    digest=657610f36a2c0b04148a651f2f1308f58ef304e11f2991a4b7e0ad2207db1bce
    ;;
  Darwin:arm64)
    platform=macos-arm64
    digest=67037f4b13d6e8eacfd9f320dac2a02f9f6fe393263bed06d02ba281db2d9ee1
    checksum=(shasum -a 256)
    ;;
  *)
    echo "No pinned Blood installer for $host" >&2
    exit 1
    ;;
esac

curl -fsSL --retry 3 -o blood.tgz \
  "https://github.com/anomalyco/blood/releases/download/v0.0.28/blood-0.0.28-$platform.tar.gz"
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
