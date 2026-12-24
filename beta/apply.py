# SPDX-License-Identifier: GPL-3.0-only
"""FM-1 physical beta, applied only after E7."""
from pathlib import Path
src=Path("firmware/src")
def edit(name,a,b):
 p=src/name
 s=p.read_text()
 assert s.count(a)==1,(name,a)
 p.write_text(s.replace(a,b))

edit("felucca.c",'#include "fm1_cc.h"','#define FG_FM1_BETA 1\n#include "fm1_cc.h"')
edit("core.h",'#if (!defined(GROOVE_HOST) || FELUCCA_FLASH) && !defined(FG_EMULATOR_TEST)\n#error Section storage prototype requires an isolated simulator\n#endif','''#if defined(FG_FM1_BETA)
#if BOARD_SMK37 || !FELUCCA_FLASH || !FELUCCA_OTA || defined(FG_EMULATOR_TEST)
#error FM-1 beta requires FM-1 flash and updater
#endif
#elif (!defined(GROOVE_HOST) || FELUCCA_FLASH) && !defined(FG_EMULATOR_TEST)
#error Section storage prototype requires an isolated simulator
#endif''')
edit("storage_hw.c",'static uint8_t flash_ok;', 'static uint8_t update_ok;\nstatic uint8_t flash_ok;')
# Keep the update route available if the bank is rejected. The existing editor
# and store hooks reject mutations with flash_ok cleared.
edit("project.c",'    if (!flash_ok)\n        return;\n    if(!section_store_ok())','    update_ok=flash_ok;\n    if (!flash_ok)\n        return;\n    if(!section_store_ok())')
edit("main.c",'            if (flash_ok)\n                ota_session();','            if (update_ok)\n                ota_session();')
# Do not initialize or clean foreign storage. Check every non-sample object
# sector as well. Allow valid known storage objects and erased sectors; an
# object pair without a valid copy and with nonblank bytes is read-only.
edit("project.c",'static int section_store_ok(void);','''static int section_store_ok(void);
static int fg_objects_ok(void){
    for(unsigned obj=0;obj<OBJ_COUNT;obj++){
        if(obj==OBJ_FM6BANK)continue; // shares the UPFM6 pair
        st_hdr_t h;
        if(st_current(obj,&h)>=0)continue;
        if(obj==OBJ_UPFM6&&st_current(OBJ_FM6BANK,&h)>=0)continue;
        for(unsigned c=0;c<2;c++){
            for(unsigned off=0;off<4096;off+=256){
                if(st_read(st_sector(obj,c)+off,st_buf,256))return 0;
                for(unsigned j=0;j<256;j++)if(st_buf[j]!=255)return 0;
            }
        }
    }
    return 1;
}''')
edit("project.c",'if(!section_store_ok()){flash_ok=0;return;}','if(!section_store_ok()||!fg_objects_ok()){flash_ok=0;return;}')
edit("ui_draw.c","static void draw_splash(void){","static uint8_t flash_ok;\nstatic void draw_splash(void){")
edit("ui_draw.c",'"E7 EMULATOR ONLY"','flash_ok?"BETA 1 - SAVES ON":"BETA 1 - RAM ONLY"')
edit("main.c",'    scrn.idle = fm1_ms;', '    if(!flash_ok)ui_message("RAM ONLY - NO SAVES");\n    scrn.idle = fm1_ms;')
# Always repopulate the project directory from checked flash on a physical boot;
# previous firmware's .noinit data is not evidence of a compatible project.
edit("project.c","    update_ok=flash_ok;","    memset(proj_slot,0,sizeof proj_slot);\n    update_ok=flash_ok;")
edit("bank.c","        unsigned base=bk_sector(i);","        fm1_wdt_feed();\n        unsigned base=bk_sector(i);")
edit("project.c","        if(obj==OBJ_FM6BANK)continue;","        fm1_wdt_feed();\n        if(obj==OBJ_FM6BANK)continue;")
