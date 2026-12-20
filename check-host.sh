#!/usr/bin/env bash
set -euo pipefail
fw="$(cd "${1:?Supply MODD checkout}/firmware" && pwd)"
cd "$(dirname "$0")"
flags=(-ffreestanding -std=c11 -Oz -Werror -Wno-comment -I"$fw" -I"$fw/hal" -I"$fw/boot")
mkdir -p build/FM1
if [[ -n "${TOOLCHAIN:-}" ]]; then
  compiler="$TOOLCHAIN/bin/clang"
  arch=(-target pi32v2 -mcpu=r3)
else
  compiler=clang
  arch=(-target i386-none-elf)
fi
ir=build/FM1/host.ll
"$compiler" "${arch[@]}" "${flags[@]}" -S -emit-llvm fm1_host.c -o "$ir"
screen=build/FM1/screen.ll
"$compiler" "${arch[@]}" "${flags[@]}" -S -emit-llvm fm1_screen.c -o "$screen"
grep -q '@friendly_fm1_screen(' "$screen"
grep -q '@friendly_fm1_usb(' "$ir"
if grep -E '@(msc_write_sectors|usb_host_write_sectors|fl_erase|fl_prog|boot_disk_main)' "$ir" "$screen"; then
  echo 'Unexpected write or updater symbol in diagnostic' >&2
  exit 1
fi
echo "Host and screen IR checked for ${arch[1]}"
if [[ -n "${TOOLCHAIN:-}" ]]; then
  "$compiler" "${arch[@]}" "${flags[@]}" -c fm1_host.c -o build/FM1/host.o
  "$compiler" "${arch[@]}" "${flags[@]}" -c fm1_screen.c -o build/FM1/screen.o
  "$TOOLCHAIN/bin/llvm-size" build/FM1/{host,screen,probe,library}.o
  "$TOOLCHAIN/bin/llvm-size" build/FM1/{host,screen,probe,library}.o |
    awk 'NR>1 { total += $4 } END {
      if (NR!=5 || total<=0) exit 1
      print "Object subtotal:",total,"bytes. MODD boot region: 81920 bytes."
      if (total>81920) exit 1
    }'
fi
