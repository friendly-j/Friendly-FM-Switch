# SPDX-License-Identifier: GPL-3.0-only
import sys
from backup import *

board, path = sys.argv[1:]
source = Path(path).read_bytes()
pitch = (len(source)-40*4096)//4
image = bytearray(b"\xff"*SIZE)
for i, sector in enumerate(sectors(board)):
    off = sector*4096
    block = source[4*pitch+i*4096:4*pitch+(i+1)*4096]
    if any(block):
        image[off:off+4096] = block
for i in range(3):
    body = source[i*pitch:i*pitch+3584]
    off = (0x97000 if board=="fm1" else 0x9d000)+i*8192
    head = struct.pack("<IHH5I",0x554c4546,i+1,0,1,len(body),zlib.crc32(body),0xffffffff,0xffffffff)
    image[off:off+32] = head+struct.pack("<I",zlib.crc32(head))
    image[off+256:off+256+len(body)] = body
src, archive, dest = [Path(path+s) for s in (".bin",".fgb",".restored")]
src.write_bytes(image)
convert("backup",board,src,archive)
convert("restore",board,archive,dest)
assert dest.read_bytes()==image
def reject(model,target):
    try:
        convert("restore",model,archive,target)
    except (ValueError,FileExistsError):
        return
    raise AssertionError("unsafe restore")
reject(board,dest)
reject(BOARDS[1-BOARDS.index(board)],path+".wrong")
archive.write_bytes(archive.read_bytes()[:-1])
reject(board,path+".short")
assert dest.read_bytes()==image
print("PASS full flash round trip, wrong model, no overwrite, truncation")
from songs import read_songs, HEADER
def decode(raw):
    messages=raw.split(b"\xf7")
    assert messages.pop()==b""
    first=messages[0]
    def ask(cmd,args):
        packet=messages.pop(0) if messages else first
        assert packet[:5]==b"\xf0"+HEADER+bytes([cmd])
        return packet[5:]
    return read_songs(ask,board)
wire=Path(path+".wire").read_bytes()
data=decode(wire)
base=0x97000 if board=="fm1" else 0x9d000
assert data[base:base+6*4096]==image[base:base+6*4096]
for c in range(36):
    copies=[image[s*4096:(s+1)*4096] for s in sectors(board)]
    newest_copy=max((b for b in copies if struct.unpack_from("<II",b)==(0x37424746,c)),
                    key=lambda b:struct.unpack_from("<I",b,8)[0])
    off=sectors(board)[c]*4096
    assert data[off+256:off+4096]==newest_copy[256:]
damaged=bytearray(wire)
damaged[-10]^=1
try:
    decode(damaged)
except ValueError:
    pass
else:
    raise AssertionError("bad MIDI payload accepted")
# Rebuild the host RAM state from the exported image only.
base=0x97000 if board=="fm1" else 0x9d000
slots=bytearray(4*pitch)
for i in range(3):
    off=base+i*8192+256
    slots[i*pitch:i*pitch+3584]=data[off:off+3584]
Path(path+".midi").write_bytes(slots+b"".join(data[s*4096:s*4096+4096] for s in sectors(board)))
print("PASS USB song reconstruction and damaged transfer rejection")
