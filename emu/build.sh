#!/usr/bin/env bash
set -euo pipefail
out=build/emu
mkdir -p "$out" work
tools="${TOOLCHAIN:?}/bin"
fw=external/modd/firmware
emu=external/fm1-emu
cc -std=c11 -Wall -Wextra -Werror emu/test.c -o "$out/test"
"$out/test"
cc32=("$tools/clang" -target pi32v2 -mcpu=r3 -c)
"${cc32[@]}" emu/start.S -o "$out/start.o"
"${cc32[@]}" -std=c11 -Oz -ffreestanding -ffunction-sections -fdata-sections \
    -I"$fw/hal" -I"$fw/boot" emu/main.c -o "$out/main.o"
"$tools/ld.lld" --relax --gc-sections -T emu/preview.ld -Map "$out/preview.map" \
    -o "$out/preview.elf" "$out/start.o" "$out/main.o"
"$tools/llvm-objcopy" -O binary -j .text "$out/preview.elf" "$out/app.bin"
pkg="$out/Friendly-FM-Switch-0.8-EMU-ONLY.fwsc"
python3 emu/package.py "$out/app.bin" "$pkg"
cp "$emu/web/persistence.js" "$out/persistence.mjs"
sed 's/persistence\.js/persistence.mjs/' "$emu/web/fwsc.js" > "$out/fwsc.mjs"
node emu/check.mjs "$pkg" "$out/app.bin"
# The browser and native runner share fm1-soc's package loader.
CARGO_PROFILE_RELEASE_LTO=false cargo build --release --locked --manifest-path "$emu/Cargo.toml" -p fm1-emu
"$emu/target/release/fm1-emu" --fwsc "$pkg" --ms 1750 --keys '800-950:PLAY,1300-1450:REC' --snap 700,1200,1700
python3 - <<'PY'
from pathlib import Path
def pixels(t):
    bmp = Path(f'work/lcd_{t}.bmp').read_bytes()
    assert bmp[:2] == b'BM'
    p = bmp[int.from_bytes(bmp[10:14], 'little'):]
    assert len(p) >= 240*240*2 and len(set(p)) > 4, 'blank LCD'
    return p
menu, details, back = map(pixels, (700,1200,1700))
assert menu != details and menu == back, 'expected menu, details, menu'
print('FM1-EMU boot, PLAY and REC passed')
PY
cp work/lcd_{700,1200,1700}.bmp emu/README.md "$out/"
sha256sum "$pkg"
