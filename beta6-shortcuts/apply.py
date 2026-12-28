from pathlib import Path
src=Path('firmware/src')
def edit(f,a,b):
 p=src/f;s=p.read_text()
 if a not in s: raise SystemExit(f'{f}: missing {a[:100]}')
 p.write_text(s.replace(a,b,1))

# A short chord is committed on release; the long chord retains exclusive ownership of update mode.
# page_t is available from params.c before ui.c, but keep the declaration near its call.
edit('ui_input.c','static void ui_input(void)','''#define FG_OCT_UPDATE_MS 4000u
#define FG_OCT_SHORT_MS 2000u
static void oct_fx_reset(const page_t *);
static void autosave_soon(void);

// The home row and roll show 16 actual steps, not an entire A-F pattern.
// Capture the view when the second OCT button goes down, not when released.
enum { OCT_NONE, OCT_FX, OCT_HOME, OCT_SEQ, OCT_OVERVIEW };
static struct {
    uint32_t since, pending;
    uint8_t chord, valid, kind, track, entry, pid, page, first, end;
} oct_pair;
static unsigned oct_context(void){
    if(ui.menu||ui.confirm||ui.layer||ui.lock||ui.ly||ui.ml.on||fr.on||name_on()||
       ui.uboot||scrn.st!=SCR_ON||scrn.eat||song.sel>=6)return OCT_NONE;
    if(ui.home)return ui.home_scope?OCT_NONE:OCT_HOME;
    const page_t *p=cur_page();
    if(p->fam==FAM_FX)return OCT_FX;
    if(p->fam==FAM_SEQ){
        if(p->graph==GR_ROLL||p->graph==GR_FEEL)return OCT_SEQ;
        // In chain mode this screen shows section tiles, not editable notes.
        if(p->graph==GR_STEPS&&!(chain_simple_mode&&((chain_simple_mask>>song.sel)&1u)))return OCT_OVERVIEW;
    }
    return OCT_NONE;
}
static void oct_clear_visible(unsigned first,unsigned end){
    track_t *t=TSEL;
    unsigned k=song.sel,len=clamp(t->p[P_SLEN],1,NSTEP);
    if(first>=len){ui_message("NO VISIBLE STEPS");return;}
    if(end>len)end=len;
    unsigned f=motion_guard(),changed=0;
    if(launch_q[k].done){motion_unguard(f);ui_message("PATTERN CHANGED");return;}
    uint64_t locks=motion_lock_steps(k);
    for(unsigned i=first;i<end;i++)
        changed|=t->step[i].n||t->step[i].hit||t->step[i].time==ST_TIE||((locks>>i)&1u);
    if(!changed){motion_unguard(f);ui_message("ALREADY EMPTY");return;}
    tl_undo_take(t,"CLEAR PAGE");
    // If the first untouched step is a continuation, rearticulate its pitches
    // rather than erase the next page or leave an orphaned tie.
    if(end<len){
        step_t prev={0},cur;
        for(unsigned i=0;i<=end;i++){ed_unfold(&cur,&t->step[i],i?&prev:0);prev=cur;}
        if(!cur.hit&&(cur.n&&step_ties(&cur))){
            cur.acc=0;cur.time=ST_NOTE;
            if(!cur.vel)cur.vel=100;
            t->step[end]=cur;
        }
    }
    for(unsigned i=first;i<end;i++){step_clear(&t->step[i]);if((locks>>i)&1u)motion_clear_locks(t,i);}
    motion_unguard(f);
    sel_drop();ui.entry_open=0;ui.force=1;autosave_soon();
    ui_message("VISIBLE STEPS CLEARED");
    str_cpy(ui.msg2,"HOLD SAVE: UNDO",sizeof ui.msg2);
}
static uint32_t oct_pair_input(uint32_t pressed){
    uint32_t mask=(1u<<panel.btn[B_OCTDN])|(1u<<panel.btn[B_OCTUP]);
    uint32_t held=fm1_in.buttons&mask;
    unsigned kind=oct_context();
    if(oct_pair.chord){
        // Swallow all edges until both are up, even if one was released first.
        if(!kind||kind!=oct_pair.kind||song.sel!=oct_pair.track||
           (!ui.home&&ui.page!=oct_pair.page)||(fm1_in.buttons&~mask)||
           (pressed&~mask))oct_pair.valid=0;
        if(held==mask&&fm1_ms-oct_pair.since>=FG_OCT_SHORT_MS)oct_pair.valid=0;
        if(!held){
            if(oct_pair.valid&&fm1_ms-oct_pair.since<FG_OCT_SHORT_MS){
                if(kind==OCT_FX)oct_fx_reset(cur_page());
                else if(lists.cur[song.sel]==oct_pair.entry&&trk_pid[song.sel]==oct_pair.pid)
                    oct_clear_visible(oct_pair.first,oct_pair.end);
                else ui_message("PATTERN CHANGED");
            }
            oct_pair.chord=oct_pair.pending=0;
        }
        return pressed&~mask;
    }
    // A chord which begins on another screen (or while waking) can never
    // become a destructive shortcut simply by moving to an eligible screen.
    if(held==mask&&(!kind||(fm1_in.buttons&~mask)||(pressed&~mask))){
        oct_pair.chord=1;oct_pair.valid=0;oct_pair.kind=OCT_NONE;oct_pair.pending=0;
        return pressed;
    }
    // Only intercept bare OCT taps on the relevant views. Existing shift,
    // menu, dialog and performance-layer gestures retain their own handlers.
    if(!kind||(fm1_in.buttons&~mask)||(pressed&~mask)){
        oct_pair.pending=0;
        return pressed;
    }
    if(held==mask){
        oct_pair.chord=oct_pair.valid=1;oct_pair.since=fm1_ms;oct_pair.pending=0;
        oct_pair.kind=kind;oct_pair.track=song.sel;oct_pair.page=ui.page;
        oct_pair.entry=lists.cur[song.sel];oct_pair.pid=trk_pid[song.sel];
        unsigned count=16,first=kind==OCT_HOME?hl_bar(TSEL,&count):kind==OCT_SEQ?ui.bank*16u:0;
        if(kind==OCT_OVERVIEW)count=clamp(TSEL->p[P_SLEN],1,NSTEP);
        oct_pair.first=first;oct_pair.end=first+count;
        return pressed&~mask;
    }
    if(held){
        oct_pair.pending|=pressed&mask;return pressed&~mask;
    }
    // Simultaneous chord suppressed the first edge; lone OCT retains its normal
    // octave/undo behavior on release, including edge-only simulator taps.
    uint32_t tap=oct_pair.pending;oct_pair.pending=0;
    return pressed|tap;
}

static void ui_input(void)''')
# Before chain/transpose/button handlers. Screen wake cannot clear anything.
edit('ui_input.c','    song_poll();                                        /* (Skiff phase 5) SONG: each track\'s next entry staged */',
'''    song_poll();                                        /* (Skiff phase 5) SONG: each track's next entry staged */
    pressed=oct_pair_input(pressed);''')
# Reset each page's factory preset params, or saved values when a user slot is the source.
# The FX mix uses factory-specific sends; additional FX default to off.
edit('upreset.c','static unsigned custom_slot(unsigned e,unsigned p){','''static void oct_fx_reset(const page_t *p){
    track_t *t=TSEL;unsigned k=song.sel,u=user_of(t),e=t->eng_req,pi=t->preset;
    int16_t base[P_COUNT];
    for(unsigned j=0;j<P_COUNT;j++)base[j]=TP[j].def;
    const __typeof__(up_bank[0].fx[0]) *m=0;
    if(u<UP_SLOTS){
        up_values(up_rec(u),base);
        if(up_bank[u/UP_PER_BANK].fx[u%UP_PER_BANK].tag==0xD6)m=&up_bank[u/UP_PER_BANK].fx[u%UP_PER_BANK];
    }else if(e<NENGINES&&pi<ENGINES[e]->npresets){
        preset_fill(base,ENGINES[e],pi);
        const preset_t *pr=preset_get(ENGINES[e],pi);
        static const uint8_t defaults[4]={0,24,28,36};
        for(unsigned j=0;j<4;j++)base[P_DIST+j]=pr->fx[j]?pr->fx[j]-1:defaults[j];
        for(unsigned j=0;j<NELEM(pr->more)&&pr->more[j].id;j++)base[pr->more[j].id]=pr->more[j].v;
    }
    unsigned f=motion_guard();
    if(groove_fx3(p)){for(unsigned j=0;j<4;j++)fx3_knob[k][j]=m?m->fx3[j]&127:0;}
    else if(groove_clean(p)){for(unsigned j=0;j<4;j++)clean_knob[k][j]=m?m->clean[j]&127:0;}
    else if(groove_quick(p)){for(unsigned j=0;j<4;j++)rack_knob[k][j]=m?clamp(m->rack[j],j==2?-127:0,127):0;}
    else if(live_eq(p)){
        for(unsigned j=0;j<4;j++){unsigned id=P_EQ_G0+j;t->p[id]=motion_base[k][id]=base[id];}
        ae_mode[k]=m&&m->eq<AE_COUNT?m->eq:0;
    }else{
        // FX pages are either track parameters, or one track send followed by
        // three explicitly global bus settings. No offscreen parameter is reset.
        for(unsigned j=0;j<4;j++){
            unsigned id=p->id[j];
            if(id==255)continue;
            if(j&&(p->graph==GR_FXDLY||p->graph==GR_FXREV))song.g[id]=GP[id].def;
            else if(id<P_COUNT)t->p[id]=motion_base[k][id]=base[id];
        }
    }
    motion_unguard(f);ui.force=1;autosave_soon();ui_message("FX PAGE RESET");
}
static unsigned custom_slot(unsigned e,unsigned p){''')
# Use same constant for countdown and execution in physical main loop.
edit('main.c','OCT- + OCT+ held 5 s','OCT- + OCT+ held 4 s')
edit('main.c','fm1_ms - t0 <= 5000u','fm1_ms - t0 <= FG_OCT_UPDATE_MS')
edit('main.c','(5000u - (fm1_ms - t0) + 999u)','(FG_OCT_UPDATE_MS - (fm1_ms - t0) + 999u)')
edit('main.c','fm1_ms - t0 > 5000u','fm1_ms - t0 >= FG_OCT_UPDATE_MS')
# avoid overlapping equality (4 seconds enters update on the exact threshold)
edit('main.c','fm1_ms - t0 <= FG_OCT_UPDATE_MS','fm1_ms - t0 < FG_OCT_UPDATE_MS')
edit('ui_draw.c','#define FG_VERSION "BETA 6"','#define FG_VERSION "BETA 6.1"')
print('Beta 6.1 OCT chord, scoped resets and clear, four-second update')
