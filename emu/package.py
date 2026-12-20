"""Build an FM1-EMU test fixture from our own XIP app. No OTA or boot code."""
from binascii import crc_hqx
from pathlib import Path
from struct import pack, pack_into
import sys

# Layout follows the synthetic packages in fm1-soc/src/fwsc.rs.
def encode(data, state=0xffff):
    out = bytearray()
    for b in data:
        out.append(b ^ (state & 255))
        state = ((state << 1) ^ (0x1021 if state & 0x8000 else 0)) & 0xffff
    return out

def head(name, offset, size, flags, last=False):
    return pack('<4xIIBxH16s', offset, size, flags, last, name)

def fixture(app):
    if not 0 < len(app) <= 65536 or len(app) % 4 or app[-4:] != bytes(4):
        raise ValueError('expected aligned preview with zero end marker')
    area = bytearray(0x120 + len(app))
    area[:32] = head(b'app_dir_head', 0, len(area), 0x81)
    area[32:64] = head(b'app.bin', 0x120, len(app), 0x82, True)
    area[0x120:] = app
    image = bytearray(0x4000)
    image[32:64] = encode(head(b'isd_config.ini', 128, 34, 0))
    image[64:96] = encode(head(b'app_dir_head', len(image), len(area), 0x81, True))
    # Synthetic all-zero configuration and its zero CRC, fixture seed 0xffff.
    for i in range(0, len(area), 32):
        image.extend(encode(area[i:i+32], 0xffff ^ (i >> 2)))
    header = bytearray(64)
    header[8] = 1
    pack_into('<H', header, 0, crc_hqx(header[2:], 0))
    entry = pack('<8xII64x', 1024, len(image))
    stream = (encode(header) + encode(entry)).ljust(1024, b'\0')
    out = bytearray()
    label = b'EMU-ONLY'
    for i in range(20):
        out.extend(stream[i*47:i*47+47])
        out.append(label[i]+i+1 if i < len(label) else 0x7d)
    return out + stream[940:] + image

if __name__ == '__main__':
    Path(sys.argv[2]).write_bytes(fixture(Path(sys.argv[1]).read_bytes()))
