"""Check final APP1, board tag, checksum and RAM layout before any device run."""
import binascii
import struct
import subprocess
import sys
from pathlib import Path

def validate(data,board,symbols,profile="normal"):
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
    require(profile in ("normal","startup","detect","fat","trial"),"unknown profile")
    require(("friendly_usb_trial" in symbols)==(profile=="trial"),"unexpected USB trial linkage")
    if profile=="trial":
        require(board==1 and b"FM-1 USB WRITE TEST" in data and b"WRITE20.BIN ONLY" in data
                and b"SYNC PRECHECK FAILED" in data and b"WRITE 4096 BYTES?" in data
                and b"NO SYNC - TEST ONLY" in data and b"VERIFY ON MAC" in data
                and b"HOLD OCT- 2 SEC" in data,"wrong USB trial")
        for key in ("trial_target","trial_read","probe_run"):
            require(key in symbols,"missing USB trial check: "+key)
        for name in symbols:
            require(not any(x in name for x in ("write_sectors","flash_erase","flash_program",
                "flash_write","fl_erase","fl_prog","boot_disk_main","fm1_catalog","friendly_slot_sector",
                "package_scan","inspect_stream")), "unexpected trial driver: "+name)
        scratch=symbols.get("trial_scratch",0)
        require(scratch%4==0 and symbols["__bss_start"]<=scratch and scratch+32768<=symbols["__bss_end"],
                "trial buffer outside RAM")
    if profile=="startup":
        require(board==1 and b"FM-1 STARTUP TEST" in data,"wrong startup image")
        for name in symbols:
            require(not any(x in name for x in ("usb_host_", "usb_hub_", "msc_", "fm1_catalog",
                    "probe_run", "flash_erase", "flash_program", "flash_write")), "unexpected driver: "+name)
    host=board==1 and profile=="normal"
    require(('friendly_fm1_usb' in symbols)==host,"unexpected host linkage")
    require(('friendly_capacity' in symbols)==(profile in ("detect","fat","trial")),"unexpected capacity linkage")
    if host:
        require(b"FM-1 FILE BROWSER" in data and b"THEN PRESS OCT+" in data,"wrong browser")
        require(b"NO BACKUP WRITTEN" in data and b"OCT- SLOT PREVIEW" in data,"missing slot preview")
        for key in ("compare_slot","friendly_slot_sector","fm1_catalog","probe_run","inspect_stream"):
            require(key in symbols,"missing browser function: "+key)
        for name in symbols:
            require(not any(x in name for x in ("write_sectors","flash_erase","flash_program",
                    "flash_write","fl_erase","fl_prog","boot_disk_main")),"unexpected writer: "+name)
        scratch=symbols.get("scratch",0)
        require(scratch%4==0 and symbols["__bss_start"]<=scratch and scratch+32768<=symbols["__bss_end"],
                "browser buffer outside RAM")
    if profile=="detect":
        require(board==1 and b"CAPACITY ONLY" in data,"wrong detector")
        for name in symbols:
            require(not any(x in name for x in ("read_sectors","write_sectors","probe_run","fm1_catalog",
                    "package_scan","inspect_stream","flash_erase","flash_program","flash_write")), "storage driver: "+name)
    if profile=="fat":
        require(board==1 and b"FM-1 FAT32 TEST" in data and b"32 KIB VERIFIED" in data,"wrong FAT test")
        require("probe_run" in symbols and "fat_read_one" in symbols,"missing probe reader")
        for name in symbols:
            require(not any(x in name for x in ("write_sectors","fm1_catalog","package_","inspect_stream",
                    "flash_erase","flash_program","flash_write")),"unexpected FAT test symbol: "+name)
        scratch=symbols.get("fat_scratch",0)
        require(scratch%4==0 and symbols["__bss_start"]<=scratch and scratch+32768<=symbols["__bss_end"],
                "probe buffer outside RAM")
    if host or profile in ("detect","fat","trial"):
        buf=symbols.get('usb_enum_buf',0)
        require(buf%4==0 and symbols['__bss_start']<=buf and buf+256<=symbols['__bss_end'],
                "USB enumeration buffer outside aligned, cleared RAM")
        if host or profile in ("fat","trial"):
            require(buf+256<=scratch or scratch+32768<=buf,"USB buffer overlaps probe")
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
    nm,elf,image,board,*profile=sys.argv[1:]
    symbols={}
    for line in subprocess.check_output([nm,'--defined-only',elf],text=True).splitlines():
        parts=line.split()
        if len(parts)==3:
            symbols[parts[2]]=int(parts[0],16)
    data=Path(image).read_bytes()
    ram=validate(data,int(board),symbols,*profile)
    check_map(Path(elf).with_suffix('.map').read_text().splitlines(),symbols)
    print(f'{image}: {len(data)} bytes, {ram} bytes with BSS and stacks, {0x4f000-ram} bytes spare')
