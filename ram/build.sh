#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
apps="$(cd "$1" && pwd)"
fw="$(cd "$2/firmware" && pwd)"
cd "$apps"
mkdir -p build/bridge
# Expose the existing sticky SPI timeout flag in the disposable checkout.
panel=m-bootloader/rust/src/display.rs
if ! grep -q 'pub fn friendly_panel_active' "$panel"; then
  printf '\npub fn friendly_panel_active() -> bool { display().active }\n' >> "$panel"
fi
for app in friendlyfm friendlysmk friendlystart; do
  mkdir -p "apps/$app"
  cp "$root/ram/main.rs" "apps/$app/main.rs"
done
cc=("$TOOLCHAIN/bin/clang" -target pi32v2 -mcpu=r3 -std=c11 -Oz -ffreestanding -I"$root" -I"$fw/hal" -I"$fw/boot")
"${cc[@]}" -c "$root/ram/session.c" -o build/bridge/fm.o
"${cc[@]}" -DSMK_PREVIEW -c "$root/ram/session.c" -o build/bridge/smk.o
"${cc[@]}" -c "$root/ram/startup.c" -o build/bridge/startup.o
cp "$root"/build/FM1/{host,probe,library}.o build/bridge/
# Adapt only the generated linker script in the disposable build.
make -f Makefile -f "$root/ram/extra.mk" build/any/friendlyfm/app.ld
python3 "$root/ram/layout.py" build/any/friendlyfm/app.ld
make -f Makefile -f "$root/ram/extra.mk" build/any/friendlyfm.elf build/any/friendlysmk.elf build/any/friendlystart.elf
for target in fm1 smk37 startup; do
  model="$target"; profile=normal

  app=build/any/friendlyfm; board=1
  if [[ "$model" == smk37 ]]; then app=build/any/friendlysmk; board=2; fi
  if [[ "$target" == startup ]]; then app=build/any/friendlystart; model=fm1; profile=startup; fi
  "$TOOLCHAIN/bin/llvm-objcopy" -O binary -j .text "$app.elf" "$app.raw"
  python3 m-bootloader/tools/stage2.py --app "$model" "$app.raw" "$app.app"
  python3 "$root/ram/verify.py" "$TOOLCHAIN/bin/llvm-nm" "$app.elf" "$app.app" "$board" "$profile"
done
