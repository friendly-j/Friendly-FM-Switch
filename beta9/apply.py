from pathlib import Path
root=Path('firmware/src')
def edit(f,a,b,n=1):
 p=root/f;s=p.read_text();assert s.count(a)==n,(f,a,s.count(a));p.write_text(s.replace(a,b))
# Restore two KEY modes; shared HOLD logic remains unchanged.
edit('core.h','static inline int fg_sustain(const track_t *t){return t->p[P_AORDER]>=2;}\nstatic inline int fg_key_hold(const track_t *t){return t->p[P_AHOLD]||fg_sustain(t);}\nstatic inline int fg_arp_mode(const track_t *t){return fg_sustain(t)?0:t->p[P_AMODE];}','''static inline int fg_key_hold(const track_t *t){return t->p[P_AHOLD];}
static inline int fg_arp_mode(const track_t *t){return t->p[P_AMODE];}''')
edit('params.c','{"SOLO", "ALL", "SUS", "SUSAL"}','{"SOLO", "ALL"}')
# Settings byte in reserved room: zero or absent = KEY. Existing menu COUNT-IN
# row becomes REC START, retaining its row ID for the editor.
edit('seq.c','static volatile uint8_t transport_req;','''enum { FG_REC_KEY, FG_REC_INSTANT, FG_REC_COUNT };
static uint8_t fg_rec_start;
static volatile uint8_t fg_rec_wait;
static uint8_t fg_rec_first;
static volatile uint8_t transport_req;''')
edit('ui.c','cin_bars = (uint8_t)rp_get(RP_COUNTIN);','cin_bars = fg_rec_start == FG_REC_COUNT ? 1u : 0u;')
edit('menu_items.c','"CLICK LEVEL", "COUNT-IN", "TUNE"','"CLICK LEVEL", "REC START", "TUNE"')
edit('menu_items.c','{"OFF", "1 BAR", "2 BARS"}','{"KEY", "INSTANT", "COUNT-IN"}')
edit('menu_items.c','case MI_CLICK: case MI_CLKLVL: case MI_COUNTIN: return rp_get(row - MI_CLICK);','case MI_CLICK: case MI_CLKLVL: return rp_get(row - MI_CLICK);\n    case MI_COUNTIN: return fg_rec_start;')
edit('menu_items.c','case MI_CLICK: case MI_CLKLVL: case MI_COUNTIN: rp_put(row - MI_CLICK, v); break;','case MI_CLICK: case MI_CLKLVL: rp_put(row - MI_CLICK, v); break;\n    case MI_COUNTIN: fg_rec_start=(uint8_t)(v%3u); rp_apply(); break;')
edit('settings_persist.c','    sks_t *s = (sks_t *)b;\n    persist_t p;','    sks_t *s = (sks_t *)b;\n    persist_t p;\n    fg_rec_start=FG_REC_KEY;')
edit('settings_persist.c','        groove_advanced=s->room[1]&1u;','        groove_advanced=s->room[1]&1u;\n        if(s->room[2]>=0xA0u&&s->room[2]<=0xA2u)fg_rec_start=s->room[2]-0xA0u;')
edit('settings_persist.c','    s->room[1]=groove_advanced|(groove_favs<<1);','    s->room[1]=groove_advanced|(groove_favs<<1);\n    s->room[2]=(uint8_t)(0xA0u+fg_rec_start);')
# Key start happens in the audio event path (panel or MIDI), so the
# triggering notes are kept through the first tick, exactly as count-in
# pickup notes. No main-loop -> ISR lost onset or duplicate sequencer hit.
edit('seq.c','static __attribute__((noinline)) void cin_keep(track_t *t, uint32_t note, uint32_t vel)','static void seq_go(void);\nstatic __attribute__((noinline)) void cin_keep(track_t *t, uint32_t note, uint32_t vel)')
edit('seq.c','if (cin_left != 1u || cin_pos < click_beat_len() / 2u || !((song.rec >> i) & 1u) || (fg_arp_mode(t) && !in_solo))','if ((!fg_rec_first && (cin_left != 1u || cin_pos < click_beat_len() / 2u)) || !((song.rec >> i) & 1u) || (fg_arp_mode(t) && !in_solo))')
edit('seq.c','    uint32_t arp = fg_arp_mode(t) && !in_solo;','''    if(fg_rec_wait && !song.playing && !song.g[G_CLOCK] && ((song.rec >> trk_index(t)) & 1u)){
        fg_rec_wait=0;
        seq_go();
        memset(cin_n,0,sizeof cin_n);
        fg_rec_first=cin_flush=1;
    }
    uint32_t arp = fg_arp_mode(t) && !in_solo;''')
edit('seq.c','    if (cin_left)\n        cin_keep(t, note, vel);\n    if (rec_on(t) && !arp)','    if (cin_left || fg_rec_first)\n        cin_keep(t, note, vel);\n    if (rec_on(t) && !arp && !fg_rec_first)')
edit('seq.c','    if (cin_left) {                                 /* a kept note let go before step 1: recorded, then let go */','    if (cin_left || fg_rec_first) {                 /* a kept note let go before step 1: recorded, then let go */')
edit('seq.c','static void seq_start(void)\n{\n    uint32_t i;','static void seq_start(void)\n{\n    fg_rec_wait=0;\n    uint32_t i;')
edit('seq.c','    ar.run=0;\n    uint32_t i;','    ar.run=0;\n    fg_rec_wait=fg_rec_first=0;\n    uint32_t i;')
edit('seq.c','    if (cin_flush)\n        cin_record();','    if (cin_flush)\n        cin_record();\n    fg_rec_first=0;')
edit('seq.c','    uint32_t clock_mode = (uint32_t)song.g[G_CLOCK];','    uint32_t clock_mode = (uint32_t)song.g[G_CLOCK];\n    if(!song.rec || song.playing || clock_mode)fg_rec_wait=0;')
# Arm at once on an idle KEY start. Keep piano-roll step recording;
# external clock still follows its existing transport semantics.
edit('ui_input.c','    ui.force = 1;                                     /* also refresh the status on MENU / ABOUT */','    if(!song.rec)fg_rec_wait=0;\n    ui.force = 1;                                     /* also refresh the status on MENU / ABOUT */')
edit('ui_input.c','        transport_req = 1;\n    }\n    if ((song.rec & bit) && grid_on())','''        if(fg_rec_start==FG_REC_KEY && !song.g[G_CLOCK] && transport_req!=1u){
            fg_rec_wait=1;
            ui_message("PLAY KEY TO REC");
            return 1;
        }
        transport_req = 1;
    }
    if ((song.rec & bit) && grid_on())''')
# While waiting, PLAY explicitly starts the transport normally. REC disarms.
# A pending double tap is unnecessary before the first KEY note; still supports
# opening REC layer on a quick second tap while waiting.
edit('ui_input.c','    static uint8_t rec_track;','    static uint8_t rec_track, rec_immediate;')
edit('ui_input.c','            rec_pending = 0;\n            rec_tap();\n        }','            rec_pending = 0;\n            if(!rec_immediate)rec_tap();\n            rec_immediate=0;\n        }')
edit('ui_input.c','                rec_pending = 0;\n                layer_shift_lock(rec_bit, now);','''                rec_pending = 0;
                if(rec_immediate){rec_immediate=0; if(fg_rec_wait)rec_tap(); else {rec_tap();break;}}
                layer_shift_lock(rec_bit, now);''')
edit('ui_input.c','                rec_pending = fm1_ms + 1u;\n                rec_track = song.sel;','''                rec_pending = fm1_ms + 1u;
                rec_track = song.sel;
                rec_immediate=0;
                if(fg_rec_start==FG_REC_KEY&&!song.playing&&!seq_counting()&&!roll_on()&&!song.g[G_CLOCK]){
                    rec_tap();rec_immediate=1;
                }''')
edit('ui_draw.c','#define FG_VERSION "BETA 8"','#define FG_VERSION "BETA 9"')
# Exact fixed-point playback step at non-power-of-two import rates.
edit('eng_sample.c','/* ---- user sample slots','''/* Q16 ratio x Q16 source rate, exact without a 64-bit multiply on FM-1. */
static inline uint32_t smp_stepq(uint32_t r,uint32_t rate)
{
    uint32_t lo=r&65535u;
    return (r>>16)*rate+lo*(rate>>16)+((lo*(rate&65535u))>>16);
}
/* ---- user sample slots''')
edit('eng_sample.c','(r >> 8) * (z->rate >> 8)','smp_stepq(r,z->rate)')
edit('eng_slice.c','(pow2_q16(clamp(m->pitch16 - v->pitch_cur + p[P_E3] * 16, -1536, 576)) >> 8) * (s->rate >> 8)','smp_stepq(pow2_q16(clamp(m->pitch16 - v->pitch_cur + p[P_E3] * 16, -1536, 576)),s->rate)')
edit('eng_drum.c','(pow2_q16(d16) >> 8) * (z->rate >> 8)','smp_stepq(pow2_q16(d16),z->rate)')
# Stopped piano-roll step recording takes precedence.
edit('ui_input.c',"    song.grid = (uint8_t)keys_mode();                 /* (seq.c: the keys are the grid's) */","    if(fg_rec_wait && roll_on())fg_rec_wait=0;\n    song.grid = (uint8_t)keys_mode();                 /* (seq.c: the keys are the grid's) */")
