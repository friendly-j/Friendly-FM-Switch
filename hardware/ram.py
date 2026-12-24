# SPDX-License-Identifier: GPL-3.0-only
"""Apply only in a disposable E5.2 checkout. FM-1 volatile playback trial."""
from pathlib import Path
src=Path("firmware/src")
def change(name,a,b,end=None):
 p=src/name
 s=p.read_text()
 assert s.count(a)==1,(name,a)
 i=s.index(a)
 p.write_text(s[:i]+b+s[s.index(end,i+len(a)) if end else i+len(a):])
# Separate translation unit from the original package loader. Restrict even direct
# sample editor driver calls. Never enable the emulator configuration here.
change('felucca.c','#include "fm1_cc.h"','''#define FG_RAM_TRIAL 1
#include "fm1_cc.h"''')
change('core.h','#if (!defined(GROOVE_HOST) || FELUCCA_FLASH) && !defined(FG_EMULATOR_TEST)', '''#if defined(FG_RAM_TRIAL)
#if BOARD_SMK37 || !FELUCCA_FLASH || !FELUCCA_OTA || defined(FG_EMULATOR_TEST)
#error FM-1 RAM trial requires the FM-1 updater
#endif
#elif !defined(GROOVE_HOST) || FELUCCA_FLASH''')
change('../hal/fm1_flash_map.h','#define FL_GUARD(off, n) FL_RANGE_OK(off, n)', '''#ifdef FG_RAM_TRIAL
#define FL_GUARD(off, n) ((n)!=0 && FL_IN(off,n,FL_OTA_LO,FL_OTA_HI))
#else
#define FL_GUARD(off, n) FL_RANGE_OK(off, n)
#endif''')
change('storage_hw.c','static uint8_t flash_ok;', '''static const uint8_t flash_ok=0;
static uint8_t trial_update_ok;''')
change('project.c','    union { persist_t per; sks_t sks; } p;', '''    unsigned f=irq_save();
    uint32_t id=FL_FAR(fl_jedec_ram)();
    irq_restore(f);
    trial_update_ok=(id==0x856014u || id==0xB36014u);
''','#endif\n}\n\n/* a project there')
for call in ['ota_boot_cleanup','ota_session']:
 p=src/'main.c'
 import re
 s,n=re.subn(r'if \(flash_ok\)(\s+)'+call+r'\(\)',r'if (trial_update_ok)\1'+call+'()',p.read_text())
 assert n==1
 p.write_text(s)
change('ui_draw.c','    cv_blit(0,154);','''    cv_text_in(0,51-AF_S_CAP_Y,240,&AF_S,"E6 FM-1   RAM ONLY",blue,bg);
    cv_blit(0,154);''')
change('main.c','    kb_boot_hold = 0;','    kb_boot_hold = 0;\n    ui_message("RAM ONLY - NO SAVES");')
import shutil
trial=Path("trial")
trial.mkdir(exist_ok=True)
for name in ["demo.c","arrange_test.h","usb_test.h"]:
 shutil.copyfile(Path(__file__).resolve().parent.parent/"six"/name,trial/name)
# Use the same test inputs as E5 but remove persistence-dependent assertions.
change('../../trial/demo.c','    draw_splash();capture','    host_storage=0;bank_boot();draw_splash();capture')
change('../../trial/arrange_test.h','    project_new();transport_req=0;', '    host_storage=0;bank_boot();project_new();transport_req=0;')
change('../../trial/arrange_test.h','    assert(!project_save(0));memset(&form,0,sizeof form);\n    bank_boot();project_load(0);transport_req=0;frame();','','    assert(form.order[0]==2&&form.order[1]==17);')
change('../../trial/arrange_test.h','    for(int i=0;i<32;i++)form.order[i]=1+i*3;', '    assert(!BK_ON);puts("PASS RAM arrangement");\n','\n}')
# 3 sounding tracks (5 A + 3 B halves), 3 silent timing lanes. 8 RAM records total.
change('../../trial/arrange_test.h','            uint8_t note=40+k+12*j;', '            if(k>=3)continue;\n            uint8_t note=40+k+12*j;')
change('../../trial/arrange_test.h','&&trk[k].step[0].note[0]==40+k+(part==2?12:part*30)', '&&(k>=3?!trk[k].step[0].n:trk[k].step[0].note[0]==40+k+(part==2?12:part*30))')
