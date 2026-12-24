# SPDX-License-Identifier: GPL-3.0-only
"""FM-1 Beta 2: apply after beta/apply.py in disposable upstream checkout."""
from pathlib import Path
src=Path("firmware/src")
def edit(name,a,b):
 p=src/name
 s=p.read_text()
 assert s.count(a)==1,(name,a,s.count(a))
 p.write_text(s.replace(a,b))

# One explicit, confirmed operation only when storage is blocked and flash ID
# is recognized. The format routine only touches named, checked user ranges.
edit("project.c","static int fg_objects_ok(void){",'''static int fg_format_range(unsigned lo,unsigned hi){
    for(unsigned p=lo;p<hi;p+=4096){
        fm1_wdt_feed();
        if(!FL_STORE_OK(p,4096)||st_erase(p))return 0;
        for(unsigned off=0;off<4096;off+=256){
            if(st_read(p+off,st_buf,256))return 0;
            for(unsigned j=0;j<256;j++)if(st_buf[j]!=255)return 0;
        }
    }
    return 1;
}
static int fg_format_store(void){
    return fg_format_range(FL_DATA_LO,FL_DATA_HI)
        && fg_format_range(FL_AUTO_LO,FL_BANK_HI)
        && fg_format_range(FL_USR_LO,FL_GLOB_HI);
}
static int fg_objects_ok(void){''')
edit("project.c","static void persist_boot(void)",'''static void fg_reset_storage(void){
    if(flash_ok){ui_message("SAVES ALREADY ON");return;}
    if(!update_ok){ui_message("UNKNOWN FLASH ID");return;}
    if(transport_busy()){ui_message("STOP PLAYBACK");return;}
    lcd_fill(0,0,240,240,T_BG);
    draw_text_line(0,90,240,&AF_M,"INITIALISING",T_TEXT,T_BG,1);
    draw_text_line(0,120,240,&AF_S,"KEEP POWER ON",T_TEXT,T_BG,1);
    flash_ok=1; // storage hooks; only this synchronous operation runs
    int ok=fg_format_store();
    flash_ok=0;
    if(!ok){ui_message("INIT FAILED");ui.force=1;return;}
    bootguard.pending=0;
    fm1_reboot(); // bank, project directory and settings reloaded from blank flash
}
static void persist_boot(void)''')
# New menu action lives in FULL > SYSTEM, not a destructive default on boot.
edit("menu_items.c","MI_PANEL, MI_RESET, MI_ABOUT, MI_COUNT MI_SERIAL_OUT","MI_PANEL, MI_RESET, MI_ABOUT, MI_INIT_STORE, MI_COUNT MI_SERIAL_OUT")
edit("menu_items.c",'"ABOUT"};', '''"ABOUT"
#if !BOARD_SMK37
                                              , "INIT STORAGE"
#endif
};''')
edit("menu_items.c","MTAB_SYSTEM, MTAB_SYSTEM, MTAB_SYSTEM,                                  /* CALIBRATION",'''MTAB_SYSTEM, MTAB_SYSTEM, MTAB_SYSTEM,
#if !BOARD_SMK37
    MTAB_SYSTEM,
#endif
    /* CALIBRATION''')
edit("ui.c","CF_CLEAR_TRKS, CF_COUNT","CF_CLEAR_TRKS, CF_INIT_STORE, CF_COUNT")
edit("ui.c","static void confirm_open(uint32_t kind, uint32_t trk)","static void fg_reset_storage(void);\nstatic void confirm_open(uint32_t kind, uint32_t trk)")
edit("ui_menu.c","        } else if (ui.menu_sel == MI_RESET)",'''        } else if (ui.menu_sel == MI_INIT_STORE) {
            menu_close();
            confirm_open(CF_INIT_STORE,0);
        } else if (ui.menu_sel == MI_RESET)''')
edit("ui_input.c","            } else if (kind == CF_RESET_SET)",'''            } else if (kind == CF_INIT_STORE) {
                fg_reset_storage();
            } else if (kind == CF_RESET_SET)''')
edit("ui_draw.c","    case CF_RESET_SET:",'''    case CF_INIT_STORE:
        str_cpy(a,"ERASE ALL USER DATA?",24);
        str_cpy(b,"songs, presets, samples, settings",40);
        break;
    case CF_RESET_SET:''')
edit("ui_blocks.c",'[CF_RESET_SET] = "RESET",','[CF_RESET_SET] = "RESET", [CF_INIT_STORE] = "ERASE",')
edit("ui_draw.c",'"BETA 1 - SAVES ON":"BETA 1 - RAM ONLY"','"BETA 2 - SAVES ON":"BETA 2 - RAM ONLY"')
# Save mode and favourite-only flags in unused reserved SKS1 bytes.
edit("settings_persist.c","    s->palette = p.palette;",'''    if(s->room[0]==0xB2){
        groove_advanced=s->room[1]&1u;
        groove_favs=(s->room[1]>>1)&1u;
    }
    s->palette = p.palette;''')
edit("settings_persist.c","    s->magic = SKS_MAGIC;",'''    s->room[0]=0xB2;
    s->room[1]=groove_advanced|(groove_favs<<1);
    s->magic = SKS_MAGIC;''')
edit("ui_input.c","groove_favs=steps>0;","groove_favs=steps>0;settings_save();")
edit("ui_input.c","groove_advanced^=1;if","groove_advanced^=1;settings_save();if")
# Include selected track in autosave change detection; it is already captured.
edit("project.c","    h=as_mix(h,&form,sizeof form);","    h=as_mix(h,&song.sel,sizeof song.sel);\n    h=as_mix(h,&form,sizeof form);")
# Keep the exact bank ID LIVEROOM for validation; display the requested name.
edit("eng_drum.c",'{"LIVE ROOM", {DK_STUDIO_DRY','{"ACCOUSTIC", {DK_STUDIO_DRY')
