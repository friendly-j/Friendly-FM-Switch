# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import re
src=Path('firmware/src')
def edit(f,a,b,n=1):
 p=src/f;s=p.read_text();assert s.count(a)==n,(f,a,s.count(a));p.write_text(s.replace(a,b))
# Preserve every storage identifier and record size; only enlarge temporary buffer.
edit('bank.c','#define PEND_N 16u','#define PEND_N 32u')
edit('bank.c','ui_message("RAM FULL")','ui_message("EDIT BUFFER FULL")')
edit('bank.c','static int pool_used(uint32_t id)','static unsigned fg_edit_used(void) {\n    unsigned n=0;\n    for(unsigned i=0;i<PEND_N;i++)n+=BK_ON?(pend_id[i]!=PAT_NONE):(startup.ram.owner[i]!=0);\n    return n;\n}\nstatic int pool_used(uint32_t id)')
# Local keyboard HOLD is independently toggled. MIDI HOLD semantics and pedal path remain separate.
edit('seq.c','if (t->p[P_AHOLD] && t->arp_phys == 0u)','if (t->p[P_AHOLD] && !in_key && t->arp_phys == 0u)')
edit('seq.c','if (t->p[P_AHOLD])\n        return;\n    for (i = 0; i < t->nheld; i++)','if (t->p[P_AHOLD] && !in_key)\n        return;\n    for (i = 0; i < t->nheld; i++)')
edit('seq.c','    in_solo = kb_sol[k];\n    for (i = 0; i < n; i++)','    in_solo = kb_sol[k];\n    in_key = (uint8_t)KB_IN(k);\n    for (i = 0; i < n; i++)')
edit('seq.c','    in_solo = 0;\n}\n\n#ifdef FM1_INPUT_LAT','    in_solo = in_key = 0;\n}\n\n#ifdef FM1_INPUT_LAT')
edit('seq.c','return kb_pedal() || (t->p[P_AHOLD] && !t->p[P_AMODE]);','return kb_pedal() || t->p[P_AHOLD];')
# Keep normal layer/name/grid actions unchanged. Second press toggles off and never starts another note.
edit('seq.c','            kb_again(k);\n            kb_trk[k] = song.sel;\n            if (kb_asleep)', '''            if (!lay && !song.grid && !kb_asleep && kb_ped[k] &&
                kb_trk[k]==song.sel && trk[song.sel].p[P_AHOLD] && !kb_pedal()) {
                kb_again(k);
                kb_note[k]=KB_SILENT;
                continue;
            }
            if (!lay && !song.grid && !kb_asleep)kb_again(k);
            kb_trk[k] = song.sel;
            if (kb_asleep)''')
# Layer key presses cannot overwrite a latched key's ownership or pitch. Release handles the layer first.
edit('seq.c','            kb_trk[k] = song.sel;\n            if (kb_asleep)','            if (!kb_ped[k])kb_trk[k] = song.sel;\n            if (kb_asleep)')
edit('seq.c','            kb_fresh(k);                          /* ((2.0.3, #72) KBD HOLD: a new chord, or one joined) */','            /* HOLD adds this key to the latched chord rather than replacing it. */')
edit('seq.c','if (kb_ped_sol && !kb_pedal())','if (kb_ped_sol && !kb_pedal() && !trk[song.sel].p[P_AHOLD])')
# Release latched keys before switching performance mode, keeping sequencer notes independent.
edit('seq.c','        /* ARP turned off, or HOLD released with no key down: drop the latched chord */','        if(kb_ped_trk==i+1u && (t->armp!=t->p[P_AMODE] || (pr>>i&1u)))kb_ped_end();\n        /* ARP turned off, or HOLD released with no key down: drop the latched chord */')
# The per-key ownership is also the LED source (physical key pressed to toggle OFF stays dark).
edit('ui_input.c','    c = name_on() && !ui.menu ? name_leds(br) : ui.layer ? layer_leds(br) : grid_on() ? grid_leds() :\n                 (fm1_in.notes & ~kb_layer) | play_leds() | step_leds();','''    uint32_t keys=fm1_in.notes & ~kb_layer;
    if(TSEL->p[P_AHOLD] && !drum_track(TSEL)) {
        for(unsigned k=0;k<27u;k++) {
            uint32_t bit=1u<<k;
            if(kb_trk[k]==song.sel && kb_chn[k] && (kb_ped[k] || (keys&bit)))keys|=bit;
            else if(kb_note[k]==KB_SILENT)keys&=~bit;
        }
    }
    c = name_on() && !ui.menu ? name_leds(br) : ui.layer ? layer_leds(br) : grid_on() ? grid_leds() :
                 keys | play_leds() | step_leds();''')
# Project screen, selection and editor mutations: three slots. Preserve legacy serialized layout and USB response length.
edit('ui_graph.c','static char graph_pname[4][13]','static char graph_pname[3][13]')
edit('ui_graph.c','for (i = 0; i < 4u; i++) mask |= (uint8_t)((project_name(i, graph_pname[i]) != 0) << i);','for (i = 0; i < 3u; i++) mask |= (uint8_t)((project_name(i, graph_pname[i]) != 0) << i);')
edit('ui_graph.c','return graph_pname[slot & 3u];','return slot<3u?graph_pname[slot]:"";')
edit('ui_graph.c','if (pg->graph == GR_SLOTS) {                     /* (a checksum over each slot) */\n        for (i = 0; i < 4u; i++)','if (pg->graph == GR_SLOTS) {                     /* (a checksum over each slot) */\n        for (i = 0; i < 3u; i++)')
edit('ui_graph.c','static void graph_slots(void)\n{\n    uint32_t i;\n    for (i = 0; i < 4u; i++) {\n        int32_t y = 12 + (int32_t)i * 26;','static void graph_slots(void)\n{\n    uint32_t i;\n    for (i = 0; i < 3u; i++) {\n        int32_t y = 12 + (int32_t)i * 29;')
edit('project.c','static int project_name(uint32_t slot, char *b)\n{\n    b[0] = 0;','static int project_name(uint32_t slot, char *b)\n{\n    b[0] = 0;\n    if(slot>=3u)return 0;')
edit('project.c','static int project_rename(uint32_t slot, const char *name)\n{','static int project_rename(uint32_t slot, const char *name)\n{\n    if(slot>=3u)return 1;')
edit('project.c','static int project_used(uint32_t slot)\n{','static int project_used(uint32_t slot)\n{\n    if(slot>=3u)return 0;')
edit('editor_project.c','a[1] < 4u && ed_proj_name_in','a[1] < 3u && ed_proj_name_in')
# Real audio correction: crossfade old OMNI output on retrigger (existing per-voice scratch state, no extra RAM).
edit('eng_omni.c','    (void)t;v->s[0]=0;v->s[1]=1<<24;v->s[2]=v->s[3]=v->s[4]=0;','    (void)t;v->s[6]=v->env_out?v->s[5]:0;v->s[5]=0;\n    v->s[0]=0;v->s[1]=1<<24;v->s[2]=v->s[3]=v->s[4]=0;')
edit('eng_omni.c','    if(n<72)v->side=0;else v->side=1;','    if(!v->env_out)v->side=(uint8_t)(n>=72);')
edit('eng_omni.c','    int32_t vel=v->vel*258;','    int32_t vel=v->vel*258,carry=v->s[6];')
edit('eng_omni.c','            int32_t bass=om_wave(4,bp,inc>=0x05555555u)+mulq15(om_wave(5,bp,inc>=0x05555555u),32767-mulq15(eq,eq));\n            y1+=((gain2-y1)*1638)>>15;\n            x+=mulq15(bass,y1);','''            y1+=((gain2-y1)*1638)>>15;
            if(y1){
                int32_t bass=om_wave(4,bp,inc>=0x05555555u)+mulq15(om_wave(5,bp,inc>=0x05555555u),32767-mulq15(eq,eq));
                x+=mulq15(bass,y1);
            }''')
edit('eng_omni.c','        out[i]+=voice_amp(x,m,i);','        if(carry)x=(x*(int32_t)i+carry*(int32_t)(CTL-i))>>CTL_LOG2;\n        v->s[5]=x;\n        out[i]+=voice_amp(x,m,i);')
edit('eng_omni.c','    v->s[1]=e;v->s[2]=g;','    v->s[6]=0;v->s[1]=e;v->s[2]=g;')
# Prevent unnecessary engine coefficient recalculation when no voice is active. Keep LFO/bend/mod clocks and FX tails.
# WT and FM6 block callbacks maintain internal state, so retain those callbacks. Only skip envelope setup with no active voices.
edit('voice.c','    AUDIO_FAR(esync_coef)(t);                                      /* ((1.3) this block\'s envelope steps for env_tick: ENV SYNC) */','''    for(i=0;i<NVOICE;i++)if(t->v[i].active)break;
    if(i<NVOICE)AUDIO_FAR(esync_coef)(t);''')
# Ensure inactive reverse paths never index beyond the six real tracks.
edit('fx.c','static inline int fx3_on(unsigned k){return fx3_knob[k][0]|','static inline int fx3_on(unsigned k){return (k<6u?fx3_knob[k][0]:0)|')
# Root-level operation stays inside the original six-track architecture. No risky shrink of the stored NTRK layout.
# Ensure no old fourth slot GUI cache remains and version is displayed.
edit('ui_draw.c','#define FG_VERSION "BETA 7"','#define FG_VERSION "BETA 7.1"')
# Diagnostics (read-only, no flash writes). HW counters are exposed only by the real physical build.
edit('felucca.c','#include "audio.c"','#include "audio.c"\n#define FG_HW_METRICS 1')
edit('ui.c','static int project_used(uint32_t slot);','static int project_used(uint32_t slot);\nstatic unsigned fg_edit_used(void);\nstatic int fg_save_ready(void);')
edit('project.c','static int project_used(uint32_t slot)\n{','static int fg_save_ready(void){return flash_ok!=0;}\nstatic int project_used(uint32_t slot)\n{')
edit('menu_items.c','MI_ABOUT, MI_INIT_STORE, MI_COUNT','MI_ABOUT, MI_INIT_STORE, MI_DIAG, MI_COUNT')
edit('menu_items.c',', "INIT STORAGE"',', "INIT STORAGE", "DIAGNOSTICS"')
edit('menu_items.c','    MTAB_SYSTEM,\n#endif\n    /* CALIBRATION','    MTAB_SYSTEM, MTAB_SYSTEM,\n#endif\n    /* CALIBRATION')
edit('ui_menu.c','ui.menu == 2 ? "ABOUT" : "MENU"','ui.menu == 3 ? "STATUS" : ui.menu == 2 ? "ABOUT" : "MENU"')
edit('ui_menu.c','static void draw_menu(void)','''#if !BOARD_SMK37
static unsigned fg_diag_peak(void){
#ifdef FG_HW_METRICS
    return audio_max_us*100u/(HALF_FRAMES*1000000u/FS);
#else
    return 0;
#endif
}
static unsigned fg_diag_late(void){
#ifdef FG_HW_METRICS
    return felucca_dbg.late;
#else
    return 0;
#endif
}
static void fg_diag_row(int y,const char*name,unsigned value){
    char b[16];fmt_int(b,(int32_t)value);
    cv_text(8,y,&AF_M,name,T_TEXT);
    cv_text_r(230,y,&AF_M,b,T_THEME,T_BG);
}
static void fg_diag_draw(void){
    cv_begin(240,112,T_BG);
    fg_diag_row(5,"CPU %",song.cpu_q8*100u/256u);
    fg_diag_row(32,"PEAK CPU %",fg_diag_peak());
    fg_diag_row(59,"LATE AUDIO",fg_diag_late());
    fg_diag_row(86,"ACTIVE VOICES",voices_busy());
    cv_blit(0,H_HEAD);
    cv_begin(240,240-H_HEAD-112,T_BG);
    fg_diag_row(3,"VOICE CUTS",voice_kills);
    fg_diag_row(27,"VOICE REUSES",voice_steals);
    fg_diag_row(51,"EDITS / 32",fg_edit_used());
    cv_text(8,75,&AF_S,fg_save_ready()?"SAVES ON":"RAM ONLY - NO SAVES",T_THEME);
    cv_blit(0,H_HEAD+112);
}
#endif
static void draw_menu(void)''')
edit('ui_menu.c','    if (ui.menu == 1)\n        mt_follow();','''#if !BOARD_SMK37
    if(ui.menu==3){
        if(ui.force || fm1_ms/250u!=ui.menu_sig){ui.menu_sig=fm1_ms/250u;menu_head();fg_diag_draw();}
        return;
    }
#endif
    if (ui.menu == 1)
        mt_follow();''')
edit('ui_menu.c','else if ((s = panel_enc(EN_PRESET)) != 0)\n            ui.menu_scroll','else if (ui.menu==2 && (s = panel_enc(EN_PRESET)) != 0)\n            ui.menu_scroll')
edit('ui_menu.c','        } else if (ui.menu_sel == MI_INIT_STORE) {','''#if !BOARD_SMK37
        } else if (ui.menu_sel == MI_DIAG) {
            ui.menu=3;ui.force=1;
#endif
        } else if (ui.menu_sel == MI_INIT_STORE) {''')
# Version remains FM-1 only; all previous song/session layout and settings bytes stable.
# UI-only scope scratch belongs in the non-ISR pool (1 KiB main RAM recovered); audio's scope_buf is unchanged.
edit('ui_graph.c','static int16_t groove_pixels[SCOPE_N];','static int16_t groove_pixels[SCOPE_N] __attribute__((section(".pool")));')
edit('ui_graph.c','static char graph_pname[3][13];','static char graph_pname[3][13] __attribute__((section(".pool")));')
# Echo uses the shared sends, not the reverse/wall/compressor sample loop. Retain all actual effect tails.
edit('fx.c','static inline int fx3_on(unsigned k){return (k<6u?fx3_knob[k][0]:0)|fx3_knob[k][1]|fx3_knob[k][2]|fx3_knob[k][3]|fx3[k].ready|fx3[k].pos|fx3[k].gain;}','static inline int fx3_on(unsigned k){return k<6u&&(fx3_knob[k][0]|fx3_knob[k][2]|fx3_knob[k][3]|fx3[k].ready|fx3[k].pos|fx3[k].gain);}')
# New note bursts should distribute to both cores on the first block, not the block after.
edit('fx.c','    uint32_t pending = (1u << NPART) - 1u, mask = 0, main_cost = 0, other_cost = 0;', '''    uint32_t pending = (1u << NPART) - 1u, mask = 0, main_cost = 0, other_cost = 0;
    static uint32_t last_vage __attribute__((section(".pool")));
    if(last_vage!=vage){
        last_vage=vage;
        for(unsigned k=0;k<NPART;k++){
            unsigned count=0;
            for(unsigned v=0;v<NVOICE;v++)count+=trk[k].v[v].active!=0;
            unsigned cost=count*ENG_VCOST[eng_idx(trk[k].engine)];
            if(cost && cost+60u>part_cost[k])part_cost[k]=(uint16_t)(cost+60u);
        }
    }''')
# If a user toggles a currently sounding ARP degree off, stop that ARP event immediately (others continue on next tick).
edit('seq.c','''                kb_again(k);
                kb_note[k]=KB_SILENT;
                continue;''','''                track_t *t=&trk[song.sel];
                kb_again(k);
                if(t->p[P_AMODE] && t->arp_note)arp_off(t);
                kb_note[k]=KB_SILENT;
                continue;''')
# Avoid saying RAM FULL when the requested switch is simply waiting for a bank operation; distinguish retry vs stop.
edit('ui_input.c','else ui_message("BANK BUSY");','else ui_message(transport_busy()?"WAIT / STOP TO EDIT":"PATTERN BUSY - RETRY");')
# Keep existing credit notices, but make device identity accurate for FM-1-only release.
edit('ui_menu.c','"FM-1 / SMK-37 PRO"','"FM-1"')
# Diagnostics include the actual deadline-related voice cuts separate from general budget steals.
edit('ui_menu.c','static void fg_diag_row(int y,const char*name,unsigned value){','''static unsigned fg_diag_shed(void){
#ifdef FG_HW_METRICS
    return shed_count;
#else
    return 0;
#endif
}
static void fg_diag_row(int y,const char*name,unsigned value){''')
edit('ui_menu.c','fg_diag_row(3,"VOICE CUTS",voice_kills);','fg_diag_row(3,"CPU VOICE CUTS",fg_diag_shed());')
# Save status is read from the same storage guard as the bank, also in host builds.
edit('project.c','static int fg_save_ready(void){return flash_ok!=0;}\n','')
edit('bank.c','static int bk_head(uint32_t i, bk_hdr_t *h)','static int fg_save_ready(void){return BK_ON!=0;}\nstatic int bk_head(uint32_t i, bk_hdr_t *h)')
# Tracks 7/8 already cannot produce notes (trk_note_on/go guard). Keep their legacy serialized state,
# but do not render them or schedule them on either core. No voice budget or enabled effect is reduced.
p=src/'fx.c';s=p.read_text();a=s.index('static AUDIO_RAM void c1_parts(');b=s.index('/* (2.5, #110) MASTER',a);q=s[a:b].replace('i < NPART','i < 6u').replace('k<NPART','k<6u').replace('(1u << NPART) - 1u','(1u << 6) - 1u');s=s[:a]+q+s[b:];a=s.index('static void mix_block(int32_t *out');q=s[a:];q=q.replace('((1u << NPART) - 1u)','((1u << 6) - 1u)').replace('i < NPART','i < 6u');s=s[:a]+q;p.write_text(s)
