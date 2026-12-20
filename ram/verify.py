"""Check final APP1, board tag, checksum and RAM layout before any device run."""
import binascii
import struct
import subprocess
import sys
from pathlib import Path

def validate(data,board,symbols):
    def require(ok,msg):
        if not ok:
            raise ValueError(msg)
    base=0x1c30000
    require(16<=len(data)<=0x4f000,"invalid length")
    magic,crc,tag,version=struct.unpack("<4sHBB",data[-8:])
    require((magic,tag,version)==(b"APP1",board,1),"wrong target or format")
    require(binascii.crc_hqx(data[:-8],0)==crc,"invalid CRC")
    require(data[4:8]==b"MAPP" and symbols['app_entry']==base,"bad entry")
    end=symbols['__payload_end']
    require(end==base+len(data)-8,"binary length mismatch")
    require(end<=symbols['__bss_start']<=symbols['__bss_end']<=symbols['__exception_stack_bottom']
            <symbols['__exception_stack_top']<=symbols['__main_stack_bottom']
            <symbols['__main_stack_top']<=symbols['__ram_end']<=0x1c7f000,"RAM overlap")
    require(symbols['__main_stack_top']-symbols['__main_stack_bottom']>=16384,"stack size")
    require(('friendly_fm1_usb' in symbols)==(board==1),"unexpected host linkage")
    return symbols['__ram_end']-base

if __name__=="__main__":
    nm,elf,image,board=sys.argv[1:]
    symbols={}
    for line in subprocess.check_output([nm,'--defined-only',elf],text=True).splitlines():
        parts=line.split()
        if len(parts)==3:
            symbols[parts[2]]=int(parts[0],16)
    data=Path(image).read_bytes()
    ram=validate(data,int(board),symbols)
    print(f'{image}: {len(data)} bytes, {ram} bytes with BSS and stacks, {0x4f000-ram} bytes spare')
