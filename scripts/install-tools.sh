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
    digest=0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84
    ;;
  Linux:aarch64)
    platform=linux-arm64
    digest=68a0dd09f4386ee8a39c4120857e015fc94afa1830ca98341bb7a0fb294b2249
    ;;
  Darwin:arm64)
    platform=macos-arm64
    digest=d480f13c805a11a829297fd5dcc9cb0cef71fbcbbacae87725dd3edaabdbe566
    checksum=(shasum -a 256)
    ;;
  *)
    echo "No pinned Blood installer for $host" >&2
    exit 1
    ;;
esac

curl -fsSL --retry 3 -o blood.tgz \
  "https://github.com/anomalyco/blood/releases/download/v0.0.25/blood-0.0.25-$platform.tar.gz"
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
