#!/usr/bin/env bash
# Install the two pinned Linux x86-64 tools into an empty, private directory.
set -euo pipefail

dest=${1:?supply an empty directory}
[[ -d $dest && -z $(ls -A "$dest") ]] || { echo "Expected an empty tool directory" >&2; exit 1; }
cd "$dest"

curl -fsSL --retry 3 -o blood.tgz \
  https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-linux-x86_64.tar.gz
echo '1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8  blood.tgz' | sha256sum -c -
# Rebuild the standard archive to avoid a TLS relocation mismatch.
tar -xzf blood.tgz --exclude='*/std-archive/*'

curl -fsSL --retry 3 -o aps.tgz \
  https://github.com/eddacraft/anvil-plan-spec/releases/download/v0.9.0/aps-x86_64-unknown-linux-gnu.tar.gz
echo '52b7620611eb51151b120938197ff905376cb0beda037b76d25f2790ec0ee2f5  aps.tgz' | sha256sum -c -
tar -xzf aps.tgz aps
./blood --version
./aps --version
