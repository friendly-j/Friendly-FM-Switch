#!/usr/bin/env bash
# Build the pinned m-apps reader for the FM-1 only. No device access in CI.
set -euo pipefail
cd "${1:?m-apps checkout}"
make build/fm1/logread.bin
out=build/fm1
"$TOOLCHAIN/bin/llvm-nm" --defined-only "$out/logread.elf" > "$out/logread.symbols"
python3 - <<'PY'
from pathlib import Path
import hashlib
p=Path('build/fm1/logread.bin')
symbols={parts[2]:int(parts[0],16) for line in p.with_suffix('.symbols').read_text().splitlines()
         if len(parts:=line.split())==3}
data=p.read_bytes()
base=0x01c28000
if not (symbols['logread_entry']==base and len(data)>0 and
        base+len(data)==symbols['__payload_end']<=symbols['__ram_end']<=0x01c30000):
    raise ValueError('unexpected RAM reader layout')
print('FM-1 RAM reader',len(data),hashlib.sha256(data).hexdigest())
PY
python3 tests/applog_test.py
