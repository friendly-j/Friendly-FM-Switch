#!/bin/bash
set -eu
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for board in fm1 smk37; do
    flags=(-DGROOVE_HOST=1)
    src=tests/ui_test.c
    if [ "$board" = smk37 ]; then flags=(-DGROOVE_HOST=1 -DBOARD_SMK37=1); src=tests/smk_ui_test.c; fi
    sed 's/^int main(void)/int upstream_main(void)/' "$src" > "$tmp/host.inc"
    (
      sed -n '/^#define ED_HDR0/,/^static void ed_bs/{ /^static void ed_bs/!p; }' firmware/src/editor.c
      sed -n '/^static uint32_t st_crc32/,/^}/p' firmware/src/storage.c
      cat firmware/src/editor_backup.c
    ) > "$tmp/wire.inc"
    "${CC:-cc}" -DFG_PERSIST_TEST=1 -O1 -std=gnu11 -w -g -fsanitize=address,undefined -fno-sanitize-recover=all -DFELUCCA_CDC=0 \
        -I"$tmp" -Itests -Igenerated -Ifirmware/src -Ifirmware/hal "${flags[@]}" "$here/demo.c" -lm -o "$tmp/$board"
    "$tmp/$board" "$board" blanklive
    "$tmp/$board" "$board" arrange
    "$tmp/$board" "$board" sweep
    "$tmp/$board" "$board" fx
    "$tmp/$board" "$board" volatile
    "$tmp/$board" "$board" user
    "$tmp/$board" "$board" ufail
    "$tmp/$board" "$board" ucopy "$tmp/$board.bank" "$tmp/$board.bank.wire"
    python3 -B "$here/check_backup.py" "$board" "$tmp/$board.bank"
    "$tmp/$board" "$board" restore "$tmp/$board.bank"
    "$tmp/$board" "$board" restore "$tmp/$board.bank.midi"
    "$tmp/$board" "$board" fresh
    "$tmp/$board" "$board"
    "$tmp/$board" "$board" allfx
done
