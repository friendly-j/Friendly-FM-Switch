from pathlib import Path
root=Path('firmware/src')
def edit(file,old,new):
    p=root/file
    s=p.read_text()
    assert s.count(old)==1,(file,old,s.count(old))
    p.write_text(s.replace(old,new,1))

edit('ui_draw.c','#define FG_VERSION "BETA 9.5"','#define FG_VERSION "BETA 9.6"')
# The persistent solo mask is independent of transient performance effects.
edit('perform.c','''uint32_t held = perf_kill ? 0u : (perf_held | perf_latched | (uint32_t)perf_cut << PF_M1 |
                    (perf_solo ? (~(uint32_t)perf_solo & ((1u << NTRK) - 1u)) << PF_M1 : 0u)) & AUDIO_FAR(perf_avail)();''','''uint32_t held = ((perf_kill ? 0u : (perf_held | perf_latched | (uint32_t)perf_cut << PF_M1)) |
                    (perf_solo ? (~(uint32_t)perf_solo & ((1u << NPART) - 1u)) << PF_M1 : 0u)) & AUDIO_FAR(perf_avail)();''')

# Shadow just the still-held notes of a faded-out solo-excluded track.
# No sequencer, clock, follower, MIDI or storage state is removed.
edit('voice.c','static uint32_t vage;', '''static uint8_t fg_solo_parked, fg_solo_target;
typedef struct { uint8_t n, note[NVOICE], vel[NVOICE]; } fg_solo_notes_t;
static fg_solo_notes_t fg_solo_notes[NPART] __attribute__((section(".pool")));
static void fg_solo_forget(unsigned k, unsigned note)
{
    fg_solo_notes_t *h=&fg_solo_notes[k];
    for(unsigned i=0;i<h->n;i++) if(h->note[i]==note){
        for(unsigned j=i+1;j<h->n;j++){h->note[j-1]=h->note[j];h->vel[j-1]=h->vel[j];}
        h->n--;return;
    }
}
static void fg_solo_remember(unsigned k,unsigned note,unsigned vel)
{
    if(note>=128u)return;
    fg_solo_notes_t *h=&fg_solo_notes[k];
    fg_solo_forget(k,note);
    if(h->n==NVOICE)fg_solo_forget(k,h->note[0]);
    h->note[h->n]=(uint8_t)note;h->vel[h->n++]=(uint8_t)vel;
}
static uint32_t vage;''')
edit('voice.c','''    uint32_t any = 0, i, mode = trk_vmode(t);
    duck_note(t, note);''','''    uint32_t any = 0, i, mode = trk_vmode(t);
    unsigned k=(unsigned)(t-trk);
    if(k<NPART && (fg_solo_parked&(1u<<k))){
        if(!ENGINES[t->engine]->oneshot && !ENGINES[t->engine]->sampled)
            fg_solo_remember(k,note,vel);
        return;
    }
    duck_note(t, note);''')
edit('voice.c','''    note = fol_off(t, note);''','''    note = fol_off(t, note);
    if((unsigned)(t-trk)<NPART)fg_solo_forget((unsigned)(t-trk),note);''')
edit('voice.c','''static void trk_all_off(track_t *t)
{
    uint32_t i;''','''static void trk_all_off(track_t *t)
{
    uint32_t i;
    if((unsigned)(t-trk)<NPART)fg_solo_notes[(unsigned)(t-trk)].n=0;''')
# Once the audible ramp is fully closed, release voices and park their local DSP.
# Do the state change on core 0 outside the parallel rendering section.
edit('fx.c','#include "track_eq.c"','''#include "track_eq.c"

/* A soloed-out part is equivalent to a muted synth, but retains its clock and
 * logical notes. Re-enter pitched held notes (not drum hits or old samples)
 * on un-solo. Shared bus tails are never cut. */
static __attribute__((noinline)) void fg_solo_park(track_t *t,unsigned k)
{
    if(!ENGINES[t->engine]->oneshot && !ENGINES[t->engine]->sampled){
        if(trk_vmode(t)==V_POLY){
            for(unsigned i=0;i<NVOICE;i++)if(t->v[i].active && t->v[i].gate && t->v[i].stage!=4u)
                fg_solo_remember(k,t->v[i].note,t->v[i].vel);
        }else{
            for(unsigned i=0;i<t->nmono;i++)
                fg_solo_remember(k,t->mono_stack[i],t->v[0].vel);
        }
    }
    for(unsigned i=0;i<NVOICE;i++){
        voice_t *v=&t->v[i];
        v->active=v->gate=v->stage=v->stage2=0;
        v->env=v->env_out=v->env2=0;
    }
    t->nmono=t->mono_note=0;
    t->xf=0; /* an in-progress engine fade can finish on the next event block */
    t->tail=0;t->peak=0;
    t->dist_hp=t->dist_lp1=t->dist_lp2=t->dist_dc=0;
    if(eq_live[k])eq_reset(k);
    if(t->ins_run)AUDIO_FAR(ins_rest)(t);
    if(rack[k].running)memset(&rack[k],0,sizeof(rack_t));
    memset(&clean_state[k],0,sizeof(clean_t));
    sl[k].rec=sl[k].loop=sl[k].rec_sum=sl[k].gc=sl[k].w=0;
    fg_solo_parked|=1u<<k;
}
static __attribute__((noinline)) void fg_solo_prepare(void)
{
    unsigned mask=perf_solo & ((1u<<NPART)-1u);
    fg_solo_target=mask ? ((1u<<NPART)-1u)&~mask : 0;
    unsigned resumed=0;
    for(unsigned k=0;k<NPART;k++){
        unsigned bit=1u<<k;
        if(fg_solo_target&bit){
            if(!(fg_solo_parked&bit) && pf.mg[k]==0)fg_solo_park(&trk[k],k);
        }else if(fg_solo_parked&bit){
            track_t *t=&trk[k];fg_solo_notes_t *h=&fg_solo_notes[k];
            int recall=h->n && !t->p[P_MUTE] && t->eng_req==t->engine && !ENGINES[t->engine]->oneshot && !ENGINES[t->engine]->sampled;
            /* Stagger held-voice restarts by one control block per track (under 5ms total).
             * This avoids a large note-on burst when all six tracks become audible at once. */
            if(recall && resumed)continue;
            fg_solo_parked&=~bit;
            if(recall){
                resumed=1;
                for(unsigned i=0;i<h->n;i++)trk_sound_on(t,h->note[i],h->vel[i]);
            }
            h->n=0;
        }
    }
}
''')
edit('fx.c','''    uint32_t i, nr, track = (uint32_t)(t - trk);
    int eq =''','''    uint32_t i, nr, track = (uint32_t)(t - trk);
    if(fg_solo_parked & (1u<<track)){
        /* Keep synced LFO and slicer phase; skip all synth, insert, pan and send work. */
#if FELUCCA_CPU2
        part_cost[track]=0;
        track_lfo_adv(t);
#else
        track_lfo_tick(t);
#endif
        slicer_track(t,0,n);
        t->peak=0;
        return;
    }
    int eq =''')
edit('fx.c','''        slicer_track(t, 0, n);                          /* (the SLICER's step clock runs on) */''','''        slicer_track(t, 0, n);                          /* (the SLICER's step clock runs on) */
        /* There is no audio to ramp; settle its gain even on an empty track. */
        pf.mg[track]=((pf.mute>>track)&1u)||t->p[P_MUTE]?0:32768;''')
edit('fx.c','''    events_block(n);
    duck_block(n);''','''    if(perf_solo || fg_solo_parked || fg_solo_target)fg_solo_prepare();
    events_block(n);
    duck_block(n);''')
# Do not inherit transient solo or shadow notes at a project change.
edit('project.c','''    live_solo=0;
    memset((void*)resize_to''','''    live_solo=perf_solo=fg_solo_parked=fg_solo_target=0;
    memset(fg_solo_notes,0,sizeof fg_solo_notes);
    memset((void*)resize_to''')
# CPU voice cuts: prefer an inaudible track during a transition, then normal voice rules.
edit('audio.c','''    voice_t *best = 0;
    for (p = 0; p < NPART; p++)''','''    voice_t *best = 0;
    for(p=0;p<NPART;p++)if((fg_solo_target&(1u<<p))||trk[p].p[P_MUTE])
        for(i=0;i<NVOICE;i++){
            voice_t *v=&trk[p].v[i];
            if(v->active && !v->gate && v->stage!=4u && (!best || v_quieter(v,best)))best=v;
        }
    if(best){voice_kill(best);shed_count++;return;}
    for (p = 0; p < NPART; p++)''')
edit('audio.c','''(!best || v->env < best->env)''','''(!best || v_quieter(v,best))''')
# Expose full wall-clock deadline consumption, not render time minus nested timer.
edit('audio.c','''return (all - t5_nested_ticks) / FM1_TICKS_PER_US;''','''return all / FM1_TICKS_PER_US;''')
p=root/'audio.c';s=p.read_text().replace('the render alone in us. The deadline sees','the full elapsed time in us. The deadline sees');p.write_text(s)
# Strict header bounds; fit two capital-height lines safely above a 1px rule.
edit('ui_blocks.c','cv_begin(240, H_HEAD + 3, T_BG);','cv_begin(240, H_HEAD, T_BG);')
edit('ui_blocks.c','''            cv_text_r(r,0,&AF_S,h,T_TEXT,T_BG);''','''            cv_text_r(r,-AF_S_CAP_Y,&AF_S,h,T_TEXT,T_BG);''')
edit('ui_blocks.c','''            cv_text_r(r,11,&AF_S,h,status?T_ACCENT:T_MID,T_BG);''','''            cv_text_r(r,H_HEAD-3-AF_S_CAP_H-AF_S_CAP_Y,&AF_S,h,status?T_ACCENT:T_MID,T_BG);''')
edit('ui_blocks.c','''        /* Grow into the existing header/card gap, without covering text. */
        cv_rect(0, H_HEAD - 3, 240, 6, T_LINE);
        cv_rect(0, H_HEAD - 3, (int32_t)(240u * s_at / s_n), 6, T_THEME);''','''        /* The progress rule belongs entirely to the header, not track 1. */
        cv_rect(0, H_HEAD - 1, 240, 1, T_LINE);
        cv_rect(0, H_HEAD - 1, (int32_t)(240u * s_at / s_n), 1, T_THEME);''')
edit('ui_blocks.c','''cv_rect((int32_t)x - 1, H_HEAD - 3, 2, 6, T_BG);''','''cv_rect((int32_t)x - 1, H_HEAD - 1, 2, 1, T_BG);''')
# Diagnostics reset without reboot (hardware counters are a consistent short snapshot).
edit('ui_menu.c','''static void fg_diag_draw(void){''','''static void fg_diag_reset(void){
    fm1_irq_off();
#ifdef FG_HW_METRICS
    audio_max_us=0;felucca_dbg.late=0;shed_count=0;
#if FELUCCA_UAC
    uac.underruns=uac.overruns=fg_usb_clips=0;
#endif
#endif
    voice_steals=0;
    fm1_irq_on();
}
static void fg_diag_draw(void){''')
edit('ui_menu.c','''    cv_text(8,75,&AF_S,fg_save_ready()?"SAVES ON":"RAM ONLY - NO SAVES",T_THEME);
    cv_blit''','''    cv_text(8,75,&AF_S,fg_save_ready()?"SAVES ON":"RAM ONLY - NO SAVES",T_THEME);
    cv_text_r(232,88,&AF_S,"OCT+: RESET",T_MID,T_BG);
    cv_blit''')
edit('ui_menu.c','''        if (dn)
            ui.menu = 1, ui.force = 1;
        else if (ui.menu==2''','''        if (dn)
            ui.menu = 1, ui.force = 1;
#if !BOARD_SMK37
        else if (ui.menu==3 && up){fg_diag_reset();ui.force=1;}
#endif
        else if (ui.menu==2''')

# NEW follows the same transient reset as LOAD.
edit('project.c',"""    seq_stop();
    evolve_clear(); /* transient EVOLVE never carries into a loaded/new project */""","""    seq_stop();
    live_solo=perf_solo=fg_solo_parked=fg_solo_target=0;
    memset(fg_solo_notes,0,sizeof fg_solo_notes);
    evolve_clear(); /* transient EVOLVE never carries into a loaded/new project */""")
# Give STATUS and the mode badge each their own ink width.
edit('ui_menu.c',"""    cv_text(5, HEAD_MY, &AF_M, ui.menu == 3 ? "STATUS" : ui.menu == 2 ? "ABOUT" : "MENU", T_TEXT);
    groove_badge(50);""","""    int32_t title_end=cv_text(5, HEAD_MY, &AF_M, ui.menu == 3 ? "STATUS" : ui.menu == 2 ? "ABOUT" : "MENU", T_TEXT);
    groove_badge(title_end+5>50?title_end+5:50);""")

edit('voice.c',"""        t->engine = eng_idx(t->eng_req);
        memset(eng_part""","""        t->engine = eng_idx(t->eng_req);
        fg_solo_notes[(unsigned)(t-trk)].n=0;
        memset(eng_part""")
# Idle or solo-only performance processing does not need the tempo/loop length test.
edit('perform.c','''(perf_solo ? (~(uint32_t)perf_solo & ((1u << NPART) - 1u)) << PF_M1 : 0u)) & AUDIO_FAR(perf_avail)();''','''(perf_solo ? (~(uint32_t)perf_solo & ((1u << NPART) - 1u)) << PF_M1 : 0u));
    if(held & PF_Q)held &= AUDIO_FAR(perf_avail)();''')
