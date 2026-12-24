#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
clang -std=c11 -I firmware/hal -DFG_RAM_TRIAL=1 "$here/bounds.c" -o "$tmp/bounds"
"$tmp/bounds"
sed 's/^int main(void)/int upstream_main(void)/' tests/ui_test.c > "$tmp/host.inc"
(
 sed -n '/^#define ED_HDR0/,/^static void ed_bs/{ /^static void ed_bs/!p; }' firmware/src/editor.c
 sed -n '/^static uint32_t st_crc32/,/^}/p' firmware/src/storage.c
 cat firmware/src/editor_backup.c
) > "$tmp/wire.inc"
clang -O1 -std=gnu11 -w -g -fsanitize=address,undefined -fno-sanitize-recover=all -DFELUCCA_CDC=0 -I"$tmp" -Itests -Igenerated -Ifirmware/src -Ifirmware/hal -DGROOVE_HOST=1 trial/demo.c -lm -o "$tmp/panel"
"$tmp/panel" fm1 dense
"$tmp/panel" fm1 live
"$tmp/panel" fm1 volatile
"$tmp/panel" fm1 arrange
"$tmp/panel" fm1 sweep
"$tmp/panel" fm1 override
"$tmp/panel" fm1 stress
