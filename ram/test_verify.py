from verify import validate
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
    data=wrap_app(raw,model)
    assert validate(data,tag,symbols)==17920
    for image,board,change in [(data,3-tag,{}),(data[:-1],tag,{}),
        (b'x'+data[1:],tag,{}),(data,tag,dict(__ram_end=0x1c7f001)),
        (data,tag,dict(__bss_end=start+513)),(data,tag,dict(app_entry=start+4))]:
        try:
            validate(image,board,{**symbols,**change})
        except ValueError:
            continue
        raise AssertionError("invalid image accepted")
print("PASS: both APP1 tags, 12 invalid image/layout cases")
