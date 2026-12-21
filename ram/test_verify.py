from verify import validate,check_map
from layout import place_pool
import sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'tools'))
from stage2 import wrap_app

start=0x1c30000
raw=bytes(4)+b'MAPP'+bytes(120)
addresses=dict(app_entry=start,__payload_end=start+128,__bss_start=start+128,
    __bss_end=start+512,__exception_stack_bottom=start+512,__exception_stack_top=start+1536,
    __main_stack_bottom=start+1536,__main_stack_top=start+17920,__ram_end=start+17920)
for model,tag in [('fm1',1),('smk37',2)]:
    symbols=addresses.copy()
    if tag==1:
        symbols['friendly_fm1_usb']=start+32
        symbols['usb_enum_buf']=start+128
        symbols.update(compare_slot=start+44,friendly_slot_sector=start+48,fm1_catalog=start+32,probe_run=start+36,inspect_stream=start+40,scratch=start+512)
        for k in ('__bss_end','__exception_stack_bottom','__exception_stack_top','__main_stack_bottom','__main_stack_top','__ram_end'):
            symbols[k]+=32768
    browser=(raw[:8]+b'FM-1 FILE BROWSER\0THEN PRESS OCT+\0NO BACKUP WRITTEN\0OCT- SLOT PREVIEW').ljust(128,b'\0')
    data=wrap_app(browser if tag==1 else raw,model)
    if tag==1:
        browser_symbols=symbols.copy()
        browser_data=data
    assert validate(data,tag,symbols)==17920+(32768 if tag==1 else 0)
    for image,board,change in [(data,3-tag,{}),(data[:-1],tag,{}),
        (b'x'+data[1:],tag,{}),(data,tag,dict(__ram_end=0x1c7f001)),
        (data,tag,dict(__bss_end=start+513)),(data,tag,dict(app_entry=start+4))]:
        try:
            validate(image,board,{**symbols,**change})
        except ValueError:
            continue
        raise AssertionError("invalid image accepted")
print("PASS: both APP1 tags, 12 invalid image/layout cases")

def reject(f,*args):
    try:
        f(*args)
    except ValueError:
        return
    raise AssertionError('invalid RAM placement accepted')

fm=wrap_app(raw,'fm1')
for offset in (129,260,17920):
    reject(validate,browser_data,1,dict(browser_symbols,usb_enum_buf=start+offset))
for key in ('flash_write','msc_write_sectors','fl_erase','boot_disk_main'):
    reject(validate,browser_data,1,dict(browser_symbols,**{key:start+20}))
reject(validate,browser_data,1,dict(browser_symbols,scratch=start+128))
reject(validate,fm,1,browser_symbols)
lines=['VMA     LMA     Size A Out','1c30000 1c30000   80 4 .text','1c30008 1c30008   10 1         .Lconstant',
       '1c30080 1c30080  180 4 .bss','1c30200 1c30200 4400 1 .stacks']
check_map(lines,addresses)
reject(check_map,lines+['1c34600 1c34600  100 4 .pool'],addresses)
source='__bss_start = .; *(.bss) __bss_end = .;'
fixed=place_pool(source)
assert fixed.index('__bss_start')<fixed.index('*(.pool')<fixed.index('__bss_end')
assert place_pool(fixed)==fixed
reject(place_pool,'unrecognised layout')
print('PASS: aligned USB pool, bounds, orphan detection and script checks')
startup=wrap_app(raw[:8]+b'FM-1 STARTUP TEST'+raw[25:],'fm1')
assert validate(startup,1,addresses,"startup")==17920
reject(validate,fm,1,addresses,"startup")
reject(validate,startup,1,addresses)
for name in ("friendly_fm1_usb","usb_enum_buf","usb_host_init","msc_read_sectors",
             "fm1_catalog","probe_run","flash_erase","flash_write","flash_program"):
    reject(validate,startup,1,dict(addresses,**{name:start+16}),"startup")
print("PASS startup profile and forbidden driver checks")
detector=wrap_app(raw[:8]+b'CAPACITY ONLY'+raw[21:],'fm1')
detect_symbols=dict(addresses,friendly_capacity=start+32,usb_enum_buf=start+128)
assert validate(detector,1,detect_symbols,"detect")==17920
for name in ("usb_host_read_sectors","msc_write_sectors","probe_run","fm1_catalog","package_scan","flash_erase"):
    reject(validate,detector,1,dict(detect_symbols,**{name:start+16}),"detect")
reject(validate,detector,1,addresses,"detect")
reject(validate,detector,1,detect_symbols,"startup")
print("PASS capacity-only profile")
fat=wrap_app((raw[:8]+b'FM-1 FAT32 TEST\0'+b'32 KIB VERIFIED').ljust(128,b'\0'),'fm1')
fs=dict(detect_symbols,probe_run=start+40,fat_read_one=start+44,fat_scratch=start+512)
for k in ('__bss_end','__exception_stack_bottom','__exception_stack_top','__main_stack_bottom','__main_stack_top','__ram_end'):
    fs[k]+=32768
assert validate(fat,1,fs,'fat')==17920+32768
for name in ('msc_write_sectors','flash_write','package_scan','fm1_catalog','inspect_stream'):
    reject(validate,fat,1,dict(fs,**{name:start+16}),'fat')
reject(validate,fat,1,dict(fs,fat_scratch=start+516),'fat')
reject(validate,fat,1,dict(fs,fat_scratch=start+128),'fat')
reject(validate,detector,1,fs,'fat')
reject(validate,fat,1,fs,'detect')
print('PASS isolated FAT32 profile and probe buffer bounds')
trial=wrap_app((raw[:8]+b'FM-1 USB WRITE TEST\0WRITE20.BIN ONLY\0SYNC PRECHECK FAILED\0WRITE 4096 BYTES?\0HOLD OCT- 2 SEC\0NO SYNC - TEST ONLY\0VERIFY ON MAC').ljust(168,b'\0'),'fm1')
ts={k:(v+40 if v>=start+128 else v) for k,v in fs.items()}
ts.update(friendly_usb_trial=start+40,trial_target=start+48,trial_read=start+52,trial_scratch=start+552)
assert validate(trial,1,ts,'trial')==17960+32768
reject(validate,trial,1,ts,'fat')
reject(validate,fat,1,ts,'trial')
reject(validate,browser_data,1,dict(browser_symbols,friendly_usb_trial=start+40))
for name in ('msc_write_sectors','flash_write','flash_erase','fl_prog','fm1_catalog','boot_disk_main'):
    reject(validate,trial,1,dict(ts,**{name:start+16}),'trial')
print('PASS separate USB trial and forbidden flash symbols')
