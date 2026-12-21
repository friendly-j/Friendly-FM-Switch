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
for app in friendlyfm friendlysmk friendlystart friendlydetect friendlyfat friendlytrial; do
  mkdir -p "apps/$app"
  cp "$root/ram/main.rs" "apps/$app/main.rs"
done
cc=("$TOOLCHAIN/bin/clang" -target pi32v2 -mcpu=r3 -std=c11 -Oz -ffreestanding -I"$root" -I"$fw/hal" -I"$fw/boot")
"${cc[@]}" -DRAM_BROWSER -c "$root/ram/session.c" -o build/bridge/fm.o
"${cc[@]}" -DSMK_PREVIEW -c "$root/ram/session.c" -o build/bridge/smk.o
"${cc[@]}" -c "$root/ram/startup.c" -o build/bridge/startup.o
"${cc[@]}" -c "$root/ram/detect.c" -o build/bridge/detect.o
"${cc[@]}" -I"$fw" -DCAPACITY_ONLY -c "$root/fm1_host.c" -o build/bridge/capacity.o
"${cc[@]}" -DFAT_TRIAL -c "$root/ram/detect.c" -o build/bridge/fat_session.o
"${cc[@]}" -I"$fw" -DFAT_TRIAL -c "$root/fm1_host.c" -o build/bridge/fat_host.o
"${cc[@]}" -c "$root/probe.c" -o build/bridge/fat_probe.o
"${cc[@]}" -DUSB_TRIAL -c "$root/ram/detect.c" -o build/bridge/trial_session.o
"${cc[@]}" -I"$fw" -DUSB_TRIAL -c "$root/fm1_host.c" -o build/bridge/trial_host.o
"${cc[@]}" -c "$root/ram/trial_target.c" -o build/bridge/trial_target.o
# All objects sharing struct probe in the RAM browser use the larger catalog.
"${cc[@]}" -DRAM_BROWSER -I"$fw" -c "$root/fm1_host.c" -o build/bridge/host.o
"${cc[@]}" -DRAM_BROWSER -DSWITCH_LIBRARY -c "$root/probe.c" -o build/bridge/probe.o
"${cc[@]}" -DRAM_BROWSER -c "$root/library.c" -o build/bridge/library.o
# Adapt only the generated linker script in the disposable build.
make -f Makefile -f "$root/ram/extra.mk" build/any/friendlyfm/app.ld build/any/friendlydetect/app.ld build/any/friendlyfat/app.ld build/any/friendlytrial/app.ld
for a in friendlyfm friendlydetect friendlyfat friendlytrial; do python3 "$root/ram/layout.py" "build/any/$a/app.ld"; done
make -f Makefile -f "$root/ram/extra.mk" build/any/friendlyfm.elf build/any/friendlysmk.elf build/any/friendlystart.elf build/any/friendlydetect.elf build/any/friendlyfat.elf build/any/friendlytrial.elf
for target in fm1 smk37 startup detect fat trial; do
  model="$target"; profile=normal

  app=build/any/friendlyfm; board=1
  if [[ "$model" == smk37 ]]; then app=build/any/friendlysmk; board=2; fi
  if [[ "$target" == startup ]]; then app=build/any/friendlystart; model=fm1; profile=startup; fi
  if [[ "$target" == detect ]]; then app=build/any/friendlydetect; model=fm1; profile=detect; fi
  if [[ "$target" == trial ]]; then app=build/any/friendlytrial; model=fm1; profile=trial; fi
  if [[ "$target" == fat ]]; then app=build/any/friendlyfat; model=fm1; profile=fat; fi
  "$TOOLCHAIN/bin/llvm-objcopy" -O binary -j .text "$app.elf" "$app.raw"
  python3 m-bootloader/tools/stage2.py --app "$model" "$app.raw" "$app.app"
  python3 "$root/ram/verify.py" "$TOOLCHAIN/bin/llvm-nm" "$app.elf" "$app.app" "$board" "$profile"
done
