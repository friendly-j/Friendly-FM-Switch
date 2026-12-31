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
# The loader compiles shared usb.c without the synthesizer.
replace('firmware/src/fx.c','static volatile uint8_t fx_usb_fixed,fg_usb_level;', '#define FG_USB_GAIN 1\nstatic volatile uint8_t fx_usb_fixed,fg_usb_level;')
replace('firmware/src/usb.c','static uint32_t fg_usb_clips;', '#if FELUCCA_UAC && defined(FG_USB_GAIN)\nstatic uint32_t fg_usb_clips;')
replace('firmware/src/usb.c','static inline int32_t uac_s16(int32_t v)', '#elif FELUCCA_UAC\nstatic inline void fg_usb_tick(void){}\n#endif\nstatic inline int32_t uac_s16(int32_t v)')
replace('firmware/src/usb.c','    if(v>32767||v< -32768)fg_usb_clips++;','#if FELUCCA_UAC && defined(FG_USB_GAIN)\n    if(v>32767||v< -32768)fg_usb_clips++;\n#endif')
replace('firmware/src/usb.c','    if(fg_usb_gain!=65536){x=mulq16(x,fg_usb_gain);v=x>>7;lo=x&127;}','#if FELUCCA_UAC && defined(FG_USB_GAIN)\n    if(fg_usb_gain!=65536){x=mulq16(x,fg_usb_gain);v=x>>7;lo=x&127;}\n#endif')
