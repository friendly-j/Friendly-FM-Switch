# SPDX-License-Identifier: GPL-3.0-only
"""FM-1 Beta 3; apply after beta2/apply.py, with bank_guard.py already applied."""
from pathlib import Path
src=Path("firmware/src")
def edit(name,a,b):
 p=src/name
 s=p.read_text()
 assert s.count(a)==1,(name,a,s.count(a))
 p.write_text(s.replace(a,b))

# fl_prog_ram temporarily switches off memory-mapped flash. In E7/Beta 1/2
# bk_write passed its const pending marker straight from XIP to fl_write.
# Stage every storage write in a dedicated RAM page BEFORE switching XIP off.
# A fixed buffer avoids extra stack pressure in the nested song-save path.
edit("storage_hw.c",'''static int st_prog(uint32_t off, const void *src, uint32_t n)
{
    if (!flash_ok || !FL_STORE_OK(off, n))                   /* only inside the storage areas */
        return -8;
    return fl_write(off, src, n);
}''','''static uint8_t st_page[256] __attribute__((aligned(4)));
static int st_prog(uint32_t off, const void *src, uint32_t n)
{
    if (!flash_ok || !n || !FL_STORE_OK(off, n))
        return -8;
    const uint8_t *p=src;
    while(n){
        uint32_t chunk=256u-(off&255u);
        if(chunk>n)chunk=n;
        memcpy(st_page,p,chunk); // XIP is still enabled
        fm1_wdt_feed();
        int rc=fl_write(off,st_page,chunk);
        if(rc)return rc;
        off+=chunk;p+=chunk;n-=chunk;
    }
    return 0;
}''')
# Bulk saves/Save As loop through many erases without coming back to main.
edit("storage_hw.c","    f = irq_save();\n    audio_silence();","    fm1_wdt_feed();\n    f = irq_save();\n    audio_silence();")
edit("storage_hw.c","    rc = FL_FAR(fl_erase4k_ram)(off, &took);\n    irq_restore(f);","    rc = FL_FAR(fl_erase4k_ram)(off, &took);\n    irq_restore(f);\n    fm1_wdt_feed();")
# Preserve all healthy data, distinguish which existing check blocked storage.
edit("storage_hw.c","static uint8_t update_ok;","static uint8_t update_ok,store_reason;")
edit("project.c","    if (!flash_ok)\n        return;\n    if(!section_store_ok()||!fg_objects_ok()){flash_ok=0;return;}",'''    if (!flash_ok){store_reason=1;return;}
    if(!section_store_ok()){store_reason=2;flash_ok=0;return;}
    if(!fg_objects_ok()){store_reason=3;flash_ok=0;return;}''')
edit("main.c",'if(!flash_ok)ui_message("RAM ONLY - NO SAVES");','if(!flash_ok)ui_way("RAM ONLY - NO SAVES",store_reason==1?"FLASH ID":store_reason==2?"BANK CHECK":"OBJECT CHECK");')
edit("ui_draw.c",'"BETA 2 - SAVES ON":"BETA 2 - RAM ONLY"','"BETA 3 - SAVES ON":"BETA 3 - RAM ONLY"')
