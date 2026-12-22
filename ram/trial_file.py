"""Create a new disposable file or verify it after remount. Never open an existing file for writing."""
from pathlib import Path
import os
import sys

def sector(j):
    return j.to_bytes(2,'little')+bytes((22+73*i+31*j+(j>>8)*(i|1))&255 for i in range(2,512))

SEED=b''.join(sector(j) for j in range(2048))
RESULT=bytes(x^255 for x in SEED)

def trial(root, action):
    root=Path(root).resolve(strict=True)
    if not root.is_mount() or root.parent!=Path('/Volumes'):
        raise ValueError('Expected a mounted drive in /Volumes')
    folder=root/'MBOOT'
    probe=folder/'PROBE.BIN'
    original=Path(__file__).resolve().parents[1]/'drive/MBOOT/PROBE.BIN'
    if folder.is_symlink() or probe.is_symlink() or probe.stat().st_size!=32768 or probe.read_bytes()!=original.read_bytes():
        raise ValueError('Wrong or missing PROBE.BIN')
    target=folder/'WRITE22.BIN'
    if action=='prepare':
        with target.open('xb') as f:
            f.write(SEED)
            f.flush()
            os.fsync(f.fileno())
    if target.is_symlink() or target.stat().st_size!=len(SEED):
        raise ValueError('Expected a 1 MiB file')
    data=target.read_bytes()
    if action=='verify' and data==SEED:
        raise ValueError('File still has the original pattern')
    if data!=(SEED if action=='prepare' else RESULT):
        raise ValueError('Unexpected contents')
    print(action, target, '1048576 bytes checked')

if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1] not in ('prepare','verify'):
        raise SystemExit('Usage: python3 ram/trial_file.py prepare|verify /Volumes/NAME')
    trial(sys.argv[2],sys.argv[1])
