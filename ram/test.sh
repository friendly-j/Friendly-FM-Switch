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
cc "${flags[@]}" -DRAM_BROWSER -DSWITCH_LIBRARY ram/compare_test.c probe.c library.c -o build/compare-test
python3 - <<'PY' | build/compare-test
from slotcheck import *
raw=bytearray(BLANK*256)
raw[4*4096]=7
raw[255*4096-1]=9
sys.stdout.buffer.write(make_slot(raw,1,0x856014))
PY
cc "${flags[@]}" ram/trial_test.c ram/trial_target.c -o build/trial-test
python3 -B - <<'PY'
import subprocess
from ram.trial_file import SEED,RESULT
written=subprocess.run(['build/trial-test','--pipe'],input=SEED,stdout=subprocess.PIPE,check=True).stdout
assert len(written)==1048576 and written==RESULT
print('PASS Mac and simulated FM-1 patterns match across 2048 sectors')
PY
