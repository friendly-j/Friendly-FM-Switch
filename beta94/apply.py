from pathlib import Path
import subprocess
for path in ['firmware/src/perform.c','firmware/src/settings_persist.c']:
    p=Path(path);p.write_text(p.read_text())
subprocess.run(['patch','-p1','--fuzz=0','--batch','-i',str(Path(__file__).resolve().with_name('changes.patch'))],check=True)

# These two locations differ only in adjacent context in the CI checkout.
def replace(path, old, new):
    p=Path(path); s=p.read_text()
    assert s.count(old)==1,(path,old)
    p.write_text(s.replace(old,new,1))
replace('firmware/src/perform.c',
        'pf.busy = pf.act || pf.mode != BM_NONE || pf.w || pf.la || pf.ha || pf.cw || pf.td || pf.mute || perf_k[0] ||',
        'pf.busy = (pf.act&((1u<<PF_M1)-1u)) || pf.mode != BM_NONE || pf.w || pf.la || pf.ha || pf.cw || pf.td || perf_k[0] ||')
replace('firmware/src/settings_persist.c','    if(s->room[0]==0xB2){',
        '    fg_usb_level=0;\n    if(s->room[3]>=0xD0&&s->room[3]<=0xD7)fg_usb_level=s->room[3]-0xD0;\n    if(s->room[0]==0xB2){')
