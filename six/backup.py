# SPDX-License-Identifier: GPL-3.0-only
"""Friendly Groovebox E4. Offline, full emulator snapshots only."""
import argparse
import hashlib
from pathlib import Path
import struct
import zlib

SIZE = 1 << 20
TAG = b"FGBOX-E4"
BOARDS = ("fm1", "smk37")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fnv(data):
    value = 0x811C9DC5
    for b in data:
        value = ((value ^ b) * 16777619) & 0xffffffff
    return value


def sectors(board):
    require(board in BOARDS, "unknown model")
    if board == "fm1":
        return [0xe7, 0xe8, *range(0xea, 0xfc), *range(0xc8, 0xdc)]
    return [*range(0xb0, 0xbb), *range(0xcd, 0xea)]


def newest(table, key, seq, body):
    if key not in table or 0 < (seq - table[key][0]) % (1 << 32) < (1 << 31):
        table[key] = (seq, body)


def validate(board, image):
    require(len(image) == SIZE, "expected a 1 MiB emulator flash export")
    chunks, songs = {}, {}
    for sector in sectors(board):
        off = sector * 4096
        block = image[off:off+4096]
        if block == b"\xff"*4096:
            continue
        magic, index, seq, size, check, _, _, head = struct.unpack_from("<8I", block)
        require(magic == 0x37424746 and index < 36 and size == 3840 and
                fnv(block[:28]) == head and fnv(block[256:]) == check,
                f"unrecognised or damaged bank sector {sector:#x}")
        newest(chunks, index, seq, block[256:])
    base = 0x97000 if board == "fm1" else 0x9d000
    for i in range(6):
        off = base + i*4096
        block = image[off:off+4096]
        if block == b"\xff"*4096:
            continue
        magic, obj, copy, seq, size, crc, _, _, head = struct.unpack_from("<IHH6I", block)
        body = block[256:256+size]
        require(magic == 0x554c4546 and obj == i//2+1 and copy == i%2 and
                size in (0, 3584) and zlib.crc32(block[:28]) == head and
                zlib.crc32(body) == crc, f"invalid project copy {i}")
        if size:
            require(struct.unpack_from("<II", body) == (0x534b4635, size) and
                    fnv(body[:-4]) == int.from_bytes(body[-4:], "little"), "bad song")
        newest(songs, obj, seq, body)
    require(chunks and any(body for _, body in songs.values()), "no saved song and bank")
    for _, body in songs.values():
        for ref in body[10:10+8*16*4:4]:
            if ref in (0, 217):
                continue
            c, j = divmod(ref-1, 6)
            require(c in chunks and chunks[c][1][640*j] in (1,2,3) and
                    chunks[c][1][640*j+7] & 127 <= 2, "missing or invalid pattern")


def convert(action, board, source, output):
    prefix = TAG + bytes([BOARDS.index(board)])
    with Path(source).open("rb") as f:
        raw = f.read(SIZE+len(prefix)+33)
    if action == "backup":
        validate(board, raw)
        data = prefix + raw
        data += hashlib.sha256(data).digest()
    else:
        require(action == "restore" and raw.startswith(prefix) and
                hashlib.sha256(raw[:-32]).digest() == raw[-32:], "wrong model or damaged backup")
        data = raw[len(prefix):-32]
        validate(board, data)
    with Path(output).open("xb") as f:
        f.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["backup","restore"])
    parser.add_argument("board", choices=BOARDS)
    parser.add_argument("source")
    parser.add_argument("output")
    args = parser.parse_args()
    try:
        convert(**vars(args))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
