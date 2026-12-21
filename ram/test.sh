#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
flags=(-std=c11 -Wall -Wextra -Werror -I. -fsanitize=address,undefined)
python3 slotcheck.py
cc "${flags[@]}" -DRAM_BROWSER ram/test.c library.c -o build/session-test
cc "${flags[@]}" -DSMK_PREVIEW ram/test.c -o build/smk-test
build/session-test
build/smk-test
cc "${flags[@]}" ram/startup_test.c -o build/startup-test
build/startup-test
cc "${flags[@]}" ram/detect_test.c -o build/detect-test
build/detect-test
cc "${flags[@]}" -DFAT_TRIAL ram/detect_test.c probe.c -o build/fat-test
build/fat-test
cc "${flags[@]}" -DSWITCH_LIBRARY ram/vfat_test.c library.c -o build/vfat-test
build/vfat-test
