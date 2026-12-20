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
    if board==1:
        buf=symbols.get('usb_enum_buf',0)
        require(buf%4==0 and symbols['__bss_start']<=buf and buf+256<=symbols['__bss_end'],
                "USB enumeration buffer outside aligned, cleared RAM")
    else:
        require('usb_enum_buf' not in symbols,"unexpected USB buffer")
    return symbols['__ram_end']-base

def check_map(lines,symbols):
    # LLD prints output sections at column five and input sections under them.
    sections=[]
    out_column=lines[0].index("Out")
    for line in lines:
        fields=line.split()
        if len(fields)!=5 or not line.startswith('.',out_column):
            continue
        addr,size=int(fields[0],16),int(fields[2],16)
        if not addr or not size:
            continue
        if fields[4] not in ('.text','.bss','.stacks') or not (0x1c30000<=addr<addr+size<=symbols['__ram_end']):
            raise ValueError("unaccounted output section: "+line)
        sections.append(fields[4])
    if sections!=['.text','.bss','.stacks']:
        raise ValueError('unexpected linker map format or section order')

if __name__=="__main__":
    nm,elf,image,board=sys.argv[1:]
    symbols={}
    for line in subprocess.check_output([nm,'--defined-only',elf],text=True).splitlines():
        parts=line.split()
        if len(parts)==3:
            symbols[parts[2]]=int(parts[0],16)
    data=Path(image).read_bytes()
    ram=validate(data,int(board),symbols)
    check_map(Path(elf).with_suffix('.map').read_text().splitlines(),symbols)
    print(f'{image}: {len(data)} bytes, {ram} bytes with BSS and stacks, {0x4f000-ram} bytes spare')
