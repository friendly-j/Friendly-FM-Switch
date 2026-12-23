# SPDX-License-Identifier: GPL-3.0-only
"""Friendly Groovebox E4.1 saved-song export. No device writes."""
import argparse
from pathlib import Path
import struct
import time
import zlib
from backup import BOARDS, SIZE, fnv, require, sectors, validate

HEADER = bytes([125,70,76])
BANK = [*range(16,32), *range(35,55)]
SONGS = [2,3,4]


def number(data):
    return sum(b << (7*i) for i,b in enumerate(data))


def manifest(reply, board):
    require(len(reply)>=3 and reply[0]==2+BOARDS.index(board), "wrong model or protocol")
    require(reply[1]==0, "stop playback, save, wait for flash, and retry")
    require(len(reply)==3+47*11 and reply[2]==47, "incomplete directory")
    table = {reply[i]:(number(reply[i+1:i+6]), number(reply[i+6:i+11]))
             for i in range(3,len(reply),11)}
    require(len(table)==47 and all(k in table for k in SONGS+BANK), "missing block")
    return {k:table[k] for k in BANK+SONGS}


def read_songs(ask, board):
    directory = manifest(ask(65,b""),board)
    image = bytearray(b"\xff"*SIZE)
    for k,(size,crc) in directory.items():
        require(size in (0, 3840 if k in BANK else 3584), "unsupported record layout")
        body = bytearray()
        for off in range(0,size,256):
            args = bytes([k,off&127,off>>7,0,0,0,0,2])
            reply = ask(66,args)
            require(len(reply)==302 and reply[:9]==bytes([k,0])+args[1:], "bad block or offset")
            for j in range(9,len(reply),8):
                body.extend(b | (((reply[j]>>i)&1)<<7) for i,b in enumerate(reply[j+1:j+8]))
        require(len(body)==size and zlib.crc32(body)==crc, "transfer checksum mismatch")
        if not size:
            continue
        if k in BANK:
            i = BANK.index(k)
            at = sectors(board)[i]*4096
            head = struct.pack("<7I",0x37424746,i,i+1,size,fnv(body),0xffffffff,0xffffffff)
            head += struct.pack("<I",fnv(head))
        else:
            i = k-2
            at = (0x97000 if board=="fm1" else 0x9d000)+i*8192
            head = struct.pack("<IHH5I",0x554c4546,i+1,0,1,size,crc,0xffffffff,0xffffffff)
            head += struct.pack("<I",zlib.crc32(head))
        image[at:at+32]=head
        image[at+256:at+256+size]=body
    require(directory==manifest(ask(65,b""),board),"music changed during export")
    validate(board,image)
    return image


def export(board, rx, tx, output):
    import mido
    with mido.open_input(rx) as inp, mido.open_output(tx,autoreset=False) as out:
        def ask(cmd,args):
            header = HEADER+bytes([cmd])
            out.send(mido.Message("sysex",data=header+args))
            deadline=time.monotonic()+5
            while time.monotonic()<deadline:
                msg=inp.poll()
                if msg is None:
                    time.sleep(.002)
                elif msg.type=="sysex" and bytes(msg.data[:4])==header:
                    return bytes(msg.data[4:])
            raise ValueError("no reply from E4.1")
        image=read_songs(ask,board)
    with Path(output).open("xb") as f:
        f.write(image)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("board",choices=BOARDS)
    p.add_argument("rx",help="MIDI input port name")
    p.add_argument("tx",help="MIDI output port name")
    p.add_argument("output",help="new data-only emulator file, never flash it")
    try:
        export(**vars(p.parse_args()))
    except (ValueError,OSError,ImportError) as exc:
        p.error(str(exc))
