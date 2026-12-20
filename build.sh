#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tools="${TOOLCHAIN:?Set TOOLCHAIN to the extracted pi32v2 LLVM directory}/bin"
mkdir -p build
for board in FM1 SMK37; do
  out="build/$board"
  mkdir -p "$out"
  for part in target library probe; do
    "$tools/clang" -target pi32v2 -mcpu=r3 -std=c11 -Oz -ffreestanding -Wall -Wextra -Werror -DSWITCH_LIBRARY -DTARGET_BOARD="$board" -c "$part.c" -o "$out/$part.o"
  done
  "$tools/llvm-ar" rcsD "$out/switch.a" "$out"/{target,library,probe}.o
  "$tools/llvm-size" "$out/switch.a"
  "$tools/llvm-nm" "$out/switch.a" | grep ' T switch_check$'
done
