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
    digest=634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab
    ;;
  Linux:aarch64)
    platform=linux-arm64
    digest=db755c912a1de54152ba1cb7bebcc0cf7266356416df4f29e650df3bae96a387
    ;;
  Darwin:arm64)
    platform=macos-arm64
    digest=302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed
    checksum=(shasum -a 256)
    ;;
  *)
    echo "No pinned Blood installer for $host" >&2
    exit 1
    ;;
esac

curl -fsSL --retry 3 -o blood.tgz \
  "https://github.com/anomalyco/blood/releases/download/v0.0.30/blood-0.0.30-$platform.tar.gz"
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
