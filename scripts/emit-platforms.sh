#!/usr/bin/env bash
# Prepare applications for native Clang where the pin has no compiler archive.
set -euo pipefail

out=${1:?supply a new output directory}
mkdir "$out"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
blood pkg fetch
blood check
blood --frozen check
for target in windows-x64 windows-arm64; do
  mkdir "$out/$target"
  for app in label session_probe windows_probe; do
    blood --frozen build "$app.main" --target "$target" --emit ir -o "$out/$target/$app"
  done
done

# Intel Mach-O cannot resolve the relative symbol references across shards.
# Combine the IR first and leave compilation and linking to the target host.
blood --frozen build label.main --target macos-x64 --emit ir -o "$scratch/mac"
"${LLVM_LINK:-llvm-link-18}" -S "$scratch"/mac/*.ll -o "$out/label.ll"
git diff --exit-code -- package.lock
