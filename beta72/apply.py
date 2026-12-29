from pathlib import Path
root=Path('firmware/src')
def edit(f,a,b):
    p=root/f;s=p.read_text()
    if a not in s: raise RuntimeError((f,a))
    p.write_text(s.replace(a,b,1))
def all_edit(f,a,b):
    p=root/f;s=p.read_text()
    if a not in s: raise RuntimeError((f,a))
    p.write_text(s.replace(a,b))
edit('core.h','#define NPART NTRK','#define NPART 6                  /* live parts; NTRK remains the legacy project width */')
edit('core.h','static track_t trk[NTRK];','static uint32_t fg_hold_notes[4]; /* selected panel HOLD notes, refreshed on key changes */\nstatic uint8_t fg_hold_track=255;\nstatic track_t trk[NTRK];')
edit('engines.c','eng_mem[NTRK]','eng_mem[NPART]')
edit('engines.c','TRK_DEF[NPART][2]','TRK_DEF[NTRK][2]')
edit('engines.c','TRK_DEF[i % NPART]','TRK_DEF[i % NTRK]')
for f,items in [('fx.c',['ins','rack','fx3','clean_state','rev_send_tone','rev_send_low']),('track_eq.c',['eq_state','eq_live'])]:
    for name in items:edit(f,name+'[NTRK]',name+'[NPART]')
edit('project.c','for(unsigned i=0;i<NTRK;i++){fx3[i].ready','for(unsigned i=0;i<NPART;i++){fx3[i].ready')
edit('voice.c','    uint32_t i, any = 0;\n    if (t->xf_on','    uint32_t i, any = 0;\n    if ((uint32_t)(t-trk)>=NPART) return;\n    if (t->xf_on')
# Skip hidden sequencer events and inactive engine transitions; follow order can contain legacy tracks, so filter.
edit('seq.c','        engine_block(t);','        if(i>=NPART)continue;\n        engine_block(t);')
edit('seq.c','        seq_tick(&trk[ord & 15u], seq_n);','        if((ord&15u)<NPART)seq_tick(&trk[ord & 15u], seq_n);')
# Keep the old param ID and stored values. 0 = SOLO, 1 = ALL; old default NOTE becomes SOLO.
edit('params.c','{\"NOTE\", \"PLAYED\"}','{\"SOLO\", \"ALL\"}')
edit('params.c','PE(\"ORDER\", N_ORDER, 0)','PE(\"KEY\", N_ORDER, 0)')
edit('seq.c','    if (!t->p[P_AORDER])\n        for (i = 1;','    /* KEY selection does not affect arp pitch ordering. */\n    {\n        for (i = 1;')
edit('seq.c','    for (o = 0; o < (uint32_t)t->p[P_AOCT]; o++)','    }\n    for (o = 0; o < (uint32_t)t->p[P_AOCT]; o++)')
# Voice envelope floor only on notes owned by the panel latch, not sequencer/MIDI.
edit('voice.c','    switch (v->stage) {\n    case 1:', '''    if(v->gate && !t->p[P_AMODE] && fg_hold_track==(uint32_t)(t-trk)
       && (fg_hold_notes[v->note>>5] & (1u<<(v->note&31u))) && sus<(1<<22)
       && !ENGINES[t->engine]->oneshot && !ENGINES[t->engine]->sampled)
        sus=1<<22;
    switch (v->stage) {
    case 1:''')
# More accurate quietness for voice steal including engine output estimate.
edit('voice.c','return a->env < b->env || (a->env == b->env && a->age < b->age);','return a->env_out < b->env_out || (a->env_out == b->env_out && a->age < b->age);')
# Ignore hidden parts in mix even if a stale mask reaches CPU2.
edit('fx.c','    int32_t *b = SM(b), lane_bus[CTL], *send = 0;','    if((uint32_t)(t-trk)>=NPART)return;\n    int32_t *b = SM(b), lane_bus[CTL], *send = 0;')
# Track 7/8 settings stay addressable by old editor protocol but are removed from physical menu.
# map physical row index around the two hidden rows without renumbering MI_* IDs.
edit('menu_items.c','static uint32_t mtab_rows(uint32_t t)','static uint32_t mtab_rows(uint32_t t)')
edit('menu_items.c','    return n;\n}\n/* a row OCT+', '    return n-(t==MTAB_MIDI?2u:0u);\n}\nstatic uint32_t mtab_row_id(uint32_t t,uint32_t k){\n    uint32_t i=mtab_first(t)+k;return t==MTAB_MIDI&&i>=MI_TCH7?i+2u:i;\n}\nstatic uint32_t mtab_row_pos(uint32_t t,uint32_t i){\n    return i-mtab_first(t)-(t==MTAB_MIDI&&i>MI_TCH8?2u:0u);\n}\n/* a row OCT+')
edit('ui_menu.c','uint32_t k = ui.menu_sel - mtab_first(menu_tab());','uint32_t k = mtab_row_pos(menu_tab(),ui.menu_sel);')
edit('ui_menu.c','first = mtab_first(menu_tab()) + mr_top();','first = mr_top();')
edit('ui_menu.c','menu_row(k, first + k);','menu_row(k, mtab_row_id(menu_tab(),first+k));')
edit('ui_menu.c','uint32_t t = menu_tab(), f = mtab_first(t), n = mtab_rows(t), k = (ui.menu_sel - f + (s > 0 ? 1u : n - 1u)) % n;','uint32_t t = menu_tab(), n = mtab_rows(t), k = (mtab_row_pos(t,ui.menu_sel) + (s > 0 ? 1u : n - 1u)) % n;')
edit('ui_menu.c','ui.menu_sel = (uint8_t)(f + k);','ui.menu_sel = (uint8_t)mtab_row_id(t,k);')
edit('ui_menu.c','ui.menu_row[t] = (uint8_t)(ui.menu_sel - mtab_first(t));','ui.menu_row[t] = (uint8_t)mtab_row_pos(t,ui.menu_sel);')
edit('ui_menu.c','ui.menu_sel = (uint8_t)(mtab_first(t) + k);','ui.menu_sel = (uint8_t)mtab_row_id(t,k);')
# New HOLD ownership: keys are registered on press, so simultaneous holds are capped as well.
edit('seq.c','static uint8_t kb_ped_sol;', 'static uint8_t fg_key_mode;\nstatic uint8_t kb_ped_sol;')
edit('seq.c','if (kb_trk[k] == song.sel && !drum_track(t) && kb_hold_on(t)) {','if (kb_ped[k] && kb_trk[k]==song.sel && kb_hold_on(t))return;\n    if (kb_trk[k] == song.sel && !song.grid && kb_hold_on(t) && kb_chn[k]) {')
edit('seq.c','        kb_ped[k] = 0;\n        key_off(k, &trk[kb_trk[k] % NTRK]);','        kb_ped[k] = 0;\n        key_off(k, &trk[kb_trk[k] % NTRK]);\n        kb_note[k]=KB_SILENT;')
edit('seq.c','                kb_ped[k] = 0;\n                key_off(k, t);','                kb_ped[k] = 0;\n                key_off(k, t);\n                kb_note[k]=KB_SILENT;')
edit('seq.c','    if (!kb_ped_trk || (i == song.sel && kb_hold_on(&trk[song.sel]) && !((pr >> i) & 1u)))','    if (!kb_ped_trk || (i == song.sel && kb_hold_on(&trk[song.sel]) && fg_key_mode==trk[song.sel].p[P_AORDER] && !((pr >> i) & 1u)))')
# On key release, including previously physically held keys, enforce capacity and rules.
edit('seq.c','            /* HOLD adds this key to the latched chord rather than replacing it. */\n            key_on(k, &trk[kb_trk[k]]);','''            track_t *t=&trk[kb_trk[k]];
            if(t->p[P_AHOLD] && !song.grid && !kb_pedal()){
                unsigned count=0;
                if(!t->p[P_AORDER]){kb_ped_end();if(t->p[P_AMODE]&&t->arp_note)arp_off(t);}
                else for(unsigned j=0;j<KB_N;j++)count+=kb_ped[j]&&kb_trk[j]==song.sel;
                if(count>=8){kb_note[k]=KB_SILENT;continue;}
                key_on(k,t);
                if(kb_chn[k]){kb_ped[k]=1;kb_ped_trk=(uint8_t)(song.sel+1u);fg_key_mode=(uint8_t)t->p[P_AORDER];}
            }else key_on(k,t);''')
# Existing local note-off for grid still works. Prevent stale latch on preset/panic including pressed keys.
edit('seq.c','        if(kb_ped_trk==i+1u && (t->armp!=t->p[P_AMODE] || (pr>>i&1u)))kb_ped_end();','''        if(kb_ped_trk==i+1u && (t->armp!=t->p[P_AMODE] || (pr>>i&1u)))kb_ped_end();
        if((pr>>i)&1u)for(unsigned j=0;j<KB_N;j++)if(kb_trk[j]==i){kb_chn[j]=kb_ped[j]=0;kb_note[j]=KB_SILENT;}''')
# Refresh note mask after keyboard and panic at block start. Retrigger decaying engines once per quarter note.
edit('seq.c','    keyboard_block();\n    while (mi_r != mi_w)', '''    keyboard_block();
    fg_hold_track=255;
    memset(fg_hold_notes,0,sizeof fg_hold_notes);
    if(kb_ped_trk && kb_ped_trk<=NPART){
        unsigned tr=kb_ped_trk-1u;track_t *t=&trk[tr];
        if(t->p[P_AHOLD]&&!t->p[P_AMODE]){
            fg_hold_track=(uint8_t)tr;
            for(unsigned k=0;k<KB_N;k++)if(kb_ped[k]&&kb_trk[k]==tr)
                for(unsigned j=0;j<kb_chn[k];j++){unsigned nt=kb_chord[k][j];fg_hold_notes[nt>>5]|=1u<<(nt&31u);}
            if(beat_pos+n>=beat_samples()){
                const engine_t *e=ENGINES[t->engine];
                if(e->oneshot||e->sampled||e->ownenv){
                    for(unsigned nt=0;nt<128;nt++)if(fg_hold_notes[nt>>5]&(1u<<(nt&31u))){
                        unsigned sounding=0;
                        for(unsigned v=0;v<NVOICE;v++)if(t->v[v].active&&t->v[v].gate&&t->v[v].note==nt)sounding=1;
                        if(e->oneshot||!sounding)trk_note_on(t,nt,100);
                    }
                }
            }
        }
    }
    while (mi_r != mi_w)''')
# Panic chord only in ARP screens, leaving home/FX/SEQ and long update mode intact.
edit('ui_input.c','OCT_SEQ, OCT_OVERVIEW };','OCT_SEQ, OCT_OVERVIEW, OCT_PANIC };')
edit('ui_input.c','    if(p->fam==FAM_FX)return OCT_FX;','    if(p->fam==FAM_FX)return OCT_FX;\n    if(p->fam==FAM_ARP)return OCT_PANIC;')
edit('ui_input.c','                if(kind==OCT_FX)oct_fx_reset(cur_page());','                if(kind==OCT_FX)oct_fx_reset(cur_page());\n                else if(kind==OCT_PANIC){panic_req|=(1u<<NPART)-1u;ui_message(\"ALL NOTES OFF\");}')
edit('ui_draw.c','#define FG_VERSION "BETA 7.1"','#define FG_VERSION "BETA 7.2"')
edit('ui_input.c','if(TSEL->p[P_AHOLD] && !drum_track(TSEL)) {','if(TSEL->p[P_AHOLD]) {')
edit('seq.c','if (kb_trk[k] == song.sel && !song.grid && kb_hold_on(t) && kb_chn[k]) {','if (kb_trk[k] == song.sel && !song.grid && kb_pedal() && kb_chn[k]) {')
# No fresh panel latches on key-up; a press made while HOLD was on was already registered.
# Keep hardware pedal path independently.
edit('seq.c','    fg_hold_track=255;\n    memset(fg_hold_notes,0,sizeof fg_hold_notes);','    fg_hold_track=255;\n    memset(fg_hold_notes,0,sizeof fg_hold_notes);')
# Rate-limit repeat independent of external clock state; quarter-note interval at current BPM.
edit('seq.c','            if(beat_pos+n>=beat_samples()){','            static uint32_t repeat_left;\n            if(repeat_left>n)repeat_left-=n;\n            else{repeat_left=beat_samples();')
# Inactive part guard on the host renderer as well.
edit('voice.c','static uint32_t track_render_sends(track_t *t, int32_t *out, uint32_t n, int32_t *send)\n{','static uint32_t track_render_sends(track_t *t, int32_t *out, uint32_t n, int32_t *send)\n{\n    if((uint32_t)(t-trk)>=NPART){memset(out,0,n*sizeof *out);if(send)memset(send,0,n*sizeof *send);return 0;}')
# Avoid modulo-six in hot paths where live track indices are already guarded.
edit('engines.c','(uint32_t)(t - trk) % NPART','(uint32_t)(t - trk)')
all_edit('fx.c','(uint32_t)(t - trk) % NPART','(uint32_t)(t - trk)')
edit('core.h','#define C1_PI(t) ((uint32_t)((t) - trk) % C1_NP)','#define C1_PI(t) (FELUCCA_CPU2 ? (uint32_t)((t) - trk) : 0u)')
# Additional FM6 and modulation working state (factory/serialized patches are unchanged).
for name in ('fm6_own','fm6_eff','fm6_lfo','fm6_lfo_v','fm6_lfo_d'):
    edit('eng_fm6.c',name+'[NTRK]',name+'[NPART]')
edit('eng_fm6.c','uint32_t tr, bit;\n    for (tr = 0; tr < NTRK; tr++)','uint32_t tr, bit;\n    for (tr = 0; tr < NPART; tr++)')
edit('eng_fm6.c','    if (tr >= NTRK)\n        return;\n    if (fm6_eff','    if (tr >= NPART)\n        return;\n    if (fm6_eff')
edit('mod.c','mod_w[NTRK]','mod_w[NPART]')
# Refresh/clock latch outside the audio event function's body, with no immediate double trigger.
p=root/'seq.c';s=p.read_text();a=s.index('    fg_hold_track=255;\n    memset(fg_hold_notes');b=s.index('    while (mi_r != mi_w)',a)
p.write_text(s[:a]+'    fg_hold_tick(n);\n'+s[b:])
edit('seq.c','static __attribute__((noinline)) void events_block(uint32_t n)', '''static __attribute__((noinline)) void fg_hold_tick(unsigned n){
    static uint32_t repeat_left;
    unsigned previous=fg_hold_track;
    fg_hold_track=255;
    if(!kb_ped_trk||kb_ped_trk>NPART){repeat_left=0;return;}
    unsigned tr=kb_ped_trk-1u;track_t *t=&trk[tr];
    if(!t->p[P_AHOLD]||t->p[P_AMODE]){repeat_left=0;return;}
    memset(fg_hold_notes,0,sizeof fg_hold_notes);
    for(unsigned k=0;k<KB_N;k++)if(kb_ped[k]&&kb_trk[k]==tr)
        for(unsigned j=0;j<kb_chn[k];j++){unsigned nt=kb_chord[k][j];fg_hold_notes[nt>>5]|=1u<<(nt&31u);}
    if(!(fg_hold_notes[0]|fg_hold_notes[1]|fg_hold_notes[2]|fg_hold_notes[3])){repeat_left=0;kb_ped_trk=0;return;}
    fg_hold_track=(uint8_t)tr;
    const engine_t *e=ENGINES[t->engine];
    if(!(e->oneshot||e->sampled||e->ownenv))return;
    if(!repeat_left||previous!=tr){repeat_left=beat_samples();return;}
    if(repeat_left>n){repeat_left-=n;return;}
    repeat_left=beat_samples();
    for(unsigned nt=0;nt<128;nt++)if(fg_hold_notes[nt>>5]&(1u<<(nt&31u))){
        unsigned sounding=0;
        for(unsigned v=0;v<NVOICE;v++)if(t->v[v].active&&t->v[v].gate&&t->v[v].note==nt)sounding=1;
        if(e->oneshot||!sounding)trk_note_on(t,nt,100);
    }
}
static __attribute__((noinline)) void events_block(uint32_t n)''')
# Enabling HOLD while a key is already physically down should also latch it on release,
# subject to the same SOLO/ALL limit. Keep normal key-off if the limit is already met.
edit('seq.c','    if (kb_trk[k] == song.sel && !song.grid && kb_pedal() && kb_chn[k]) {','''    unsigned count=0;
    if(t->p[P_AHOLD]&&!song.grid&&kb_trk[k]==song.sel&&kb_chn[k]){
        for(unsigned j=0;j<KB_N;j++)count+=kb_ped[j]&&kb_trk[j]==song.sel;
        if(count<(t->p[P_AORDER]?8u:1u)){
            kb_ped[k]=1;kb_ped_trk=(uint8_t)(song.sel+1u);fg_key_mode=(uint8_t)t->p[P_AORDER];return;
        }
    }
    if (kb_trk[k] == song.sel && !song.grid && kb_pedal() && kb_chn[k]) {''')
edit('voice.c','&& !ENGINES[t->engine]->oneshot && !ENGINES[t->engine]->sampled)','&& !ENGINES[t->engine]->oneshot)')
