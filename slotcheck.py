"""Offline Slots v1 compatibility test. No device access, no restore operation."""
import hashlib
import json
from pathlib import Path
import struct
import sys
from zlib import crc32

SECTOR = 4096
BLANK = b'\xff' * SECTOR
SIZE = 256 * SECTOR

def require(ok, message):
    if not ok:
        raise ValueError(message)

def scope(board):
    require(board in (1, 2), 'unknown board')
    return [i for i in range(4, 255) if board == 1 or i not in (192, 193)]

def make_slot(raw, board, chip):
    require(len(raw) == SIZE, 'need 1 MiB raw backup')
    require(chip in (0x856014, 0xb36014), 'unknown flash')
    header = bytearray(512)
    parts = []
    for i in scope(board):
        block = raw[i*SECTOR:(i+1)*SECTOR]
        if i == 4 or block != BLANK:
            header[16+i//8] |= 1 << (i%8)
            parts.append(block)
    payload = b''.join(parts)
    struct.pack_into('<4sBBHII', header, 0, b'SLOT', 1, board, 512, len(parts), chip)
    header[48:54] = b'Switch'
    struct.pack_into('<I', header, 112, crc32(payload))
    struct.pack_into('<I', header, 508, crc32(header[:508]))
    return bytes(header) + payload

def verify(slot, raw, board, chip):
    require(len(raw) == SIZE and len(slot) >= 512, 'wrong length')
    head, payload = slot[:512], slot[512:]
    require(crc32(head[:508]) == int.from_bytes(head[508:], 'little'), 'header CRC')
    magic, v, tag, size, count, jedec = struct.unpack_from('<4sBBHII', head)
    require((magic,v,tag,size,jedec) == (b'SLOT',1,board,512,chip), 'wrong slot metadata')
    bits = int.from_bytes(head[16:48], 'little')
    ids = [i for i in range(256) if bits & (1 << i)]
    allowed = set(scope(board))
    require(4 in ids and set(ids) <= allowed, 'sector outside scope or missing first')
    require(len(ids) == count and len(payload) == count * SECTOR, 'sector count')
    require(crc32(payload) == int.from_bytes(head[112:116], 'little'), 'payload CRC')
    # Compare every included sector and every implied blank with the source.
    offset = 0
    for i in sorted(allowed):
        block = BLANK
        if i in ids:
            block = payload[offset:offset+SECTOR]
            offset += SECTOR
        require(block == raw[i*SECTOR:(i+1)*SECTOR], 'round trip mismatch')
    return count, crc32(payload)

def check(path):
    meta = json.loads(path.with_suffix('.json').read_text())
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == meta['sha256'].lower(), 'backup SHA-256')
    require(meta['app'] == 'OK', 'source firmware not verified by M-Flasher')
    board = {'FM-1':1, 'SMK-37 Pro / Elite':2, 'SMK-37 Pro / Elite (probably)':2}.get(meta['model'])
    require(board and (board == 2) == (raw[0xc1224:0xc122c] == b'trimdat\0' or
            raw[0xff000:0xff008] == b'TRIMCOPY'), 'board and calibration markers disagree')
    chip = int(meta['flash'], 0)
    slot = make_slot(raw,board,chip)
    count, crc = verify(slot,raw,board,chip)
    print(f'{meta["model"]}  {count} sectors  {len(slot)} bytes  SLOT CRC {crc:08X}  round trip OK')

def test():
    for board in (1,2):
        raw = bytearray(BLANK * 256)
        for i in (0,3,5,191,192,193,194,254,255):
            raw[i*SECTOR] = i % 255
        chip = 0x856014
        slot = make_slot(raw,board,chip)
        assert verify(slot,raw,board,chip)[0] == (7 if board == 1 else 5)
        for bit in [0,3,255,4]+([192,193] if board == 2 else []):
            bad = bytearray(slot)
            bad[16+bit//8] ^= 1 << (bit%8)
            struct.pack_into('<I',bad,508,crc32(bad[:508]))
            try: verify(bad,raw,board,chip)
            except ValueError as e: assert 'scope' in str(e)
            else: raise AssertionError('accepted invalid sector map')
        for bad in (slot[:-1],slot+b'x',b'X'+slot[1:],slot[:-1]+bytes([slot[-1]^1])):
            try: verify(bad,raw,board,chip)
            except ValueError: pass
            else: raise AssertionError('accepted invalid slot')
    print('PASS slot v1 round trips, reserved sectors, blank first sector, damage and truncation')

if __name__ == '__main__':
    if len(sys.argv)==1: test()
    for arg in sys.argv[1:]: check(Path(arg))
