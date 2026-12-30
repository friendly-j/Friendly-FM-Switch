from pathlib import Path
root=Path('firmware/src')
def edit(f,a,b,n=1):
 p=root/f;s=p.read_text();assert s.count(a)==n,(f,a,s.count(a));p.write_text(s.replace(a,b))
edit('ui_draw.c','#define FG_VERSION "BETA 9.1"','#define FG_VERSION "BETA 9.2"')
edit('project.c','    if(flash_ok){ui_message("SAVES ALREADY ON");return;}\n','')
edit('menu_items.c','"INIT STORAGE"','"FACTORY RESET"')
# Allow mode switch to preserve a PRO-only page until user navigates away.
edit('ui.c','static int page_visible(uint32_t i)','static uint8_t fg_mode_page=255,fg_mode_track,fg_mode_engine;\nstatic int page_visible(uint32_t i)')
edit('ui.c','static void page_entered(void)\n{','static void page_entered(void)\n{\n    fg_mode_page=255;')
edit('ui.c','static void go_home(void)\n{','static void go_home(void)\n{\n    fg_mode_page=255;')
edit('ui_draw.c','if (!ui.home && !page_visible(ui.page)) {','if (!ui.home && !page_visible(ui.page) && !(fg_mode_page==ui.page && fg_mode_track==song.sel && fg_mode_engine==TSEL->eng_req)) {')
edit('ui_input.c','    if(pressed&mode_bit)mode_since=fm1_ms;','''    static uint8_t mode_pending;
    if(pressed&mode_bit){mode_since=fm1_ms;mode_pending=1;}
    if(!(fm1_in.buttons&mode_bit)||fm1_in.buttons!=mode_bit||
       fm1_in.notes||ui.menu||ui.confirm||ui.layer||ui.lock||fr.on||ui.ml.on||name_on()||ui.uboot)
        mode_pending=0;
    if(mode_pending && fm1_ms-mode_since>=1500u){
        mode_pending=0;ui.pg_down &= (uint16_t)~mode_bit;
        groove_advanced^=1;settings_save();if(!groove_advanced)fx_arm(0);theme_apply();
        fg_mode_page=ui.home?255:ui.page;fg_mode_track=song.sel;fg_mode_engine=TSEL->eng_req;
        ui.force=1;
    }''')
p=root/'ui_input.c';s=p.read_text();start=s.index('    if((ui.pg_down & mode_bit) &&');end=s.index('    ui_notices();',start);p.write_text(s[:start]+s[end:])
edit('ui_input.c','        if (mom_down())                                 /*','        if(mom_down())mode_pending=0;\n        if (mom_down())                                 /*')
edit('ui.c','static void track_clear_all(unsigned);','static void track_clear_all(unsigned);\nstatic void track_clear_project(void);')
# Reset sound and setting pages using the same preset data as FX.
edit('upreset.c','static void oct_fx_reset(const page_t *p){','static void oct_fx_reset(const page_t *p){')
edit('upreset.c','    }else{\n        // FX pages are either track parameters,','''    }else if(p->fam!=FAM_FX){
        // Only actual editable parameters, never navigation or song actions.
        for(unsigned j=0;j<4;j++){
            int16_t *v=0;const param_desc_t *d=page_desc(p,j,&v);
            if(!d||!v)continue;
            uintptr_t a=(uintptr_t)v,lo=(uintptr_t)t->p,hi=lo+sizeof t->p;
            if(a>=lo&&a<hi){
                unsigned id=v-t->p;
                if(id==P_SLEN||id==P_SDIV)continue;
                *v=motion_base[k][id]=clamp(param_kept(id)?d->def:base[id],d->min,d->max);
            }else if(p->graph!=GR_SMIX||j)*v=d->def;
        }
        if(p->graph==GR_LANES)groove_punch[k][page_lane()]=0;
        if(p->fam==FAM_ARP)panic_req|=1u<<k;
    }else{
        // FX pages are either track parameters,''')
edit('upreset.c','ui_message("FX PAGE RESET");','ui_message(p->fam==FAM_FX?"FX PAGE RESET":"PAGE RESET");')
edit('ui_input.c','enum { OCT_NONE, OCT_FX, OCT_HOME, OCT_SEQ, OCT_OVERVIEW, OCT_PANIC };','enum { OCT_NONE, OCT_FX, OCT_HOME, OCT_SEQ, OCT_OVERVIEW, OCT_PARAM };')
edit('ui_input.c','uint8_t chord, valid, kind, track, entry, pid, page, first, end;','uint8_t chord, valid, kind, track, entry, pid, page, first, end, released;\n    uint16_t duration;')
edit('ui_input.c','ui.uboot||scrn.st!=SCR_ON','scrn.st!=SCR_ON')
edit('ui_input.c','    if(p->fam==FAM_ARP)return OCT_PANIC;','''    if(p->fam==FAM_ARP||p->fam==FAM_ENV||p->fam==FAM_SCL||p->fam==FAM_GLO||
       p->graph==GR_LFO||p->graph==GR_ADSR||p->graph==GR_GLOBAL||
       p->graph==GR_MOD||p->graph==GR_LANES||p->graph==GR_LMIX||
       p->graph==GR_SMIX||(p->fam==FAM_EDIT&&(p->scope==SC_ENGINE||p->graph==GR_NONE||p->graph==GR_VOICE||p->graph==GR_VOICE2)))return OCT_PARAM;''')
edit('ui_input.c','if(p->graph==GR_STEPS&&!(chain_simple_mode&&((chain_simple_mask>>song.sel)&1u)))return OCT_OVERVIEW;','if(p->graph==GR_STEPS&&!(chain_simple_mode&&((chain_simple_mask>>song.sel)&1u)))return OCT_OVERVIEW;')
edit('ui_input.c','    if(ui.home)return ui.home_scope?OCT_NONE:OCT_HOME;','    if(ui.home)return ui.home_scope?OCT_NONE:OCT_HOME;')
edit('ui_input.c','''        if(held==mask&&fm1_ms-oct_pair.since>=FG_OCT_SHORT_MS)oct_pair.valid=0;
        if(!held){
            if(oct_pair.valid&&fm1_ms-oct_pair.since<FG_OCT_SHORT_MS){
                if(kind==OCT_FX)oct_fx_reset(cur_page());
                else if(kind==OCT_PANIC){panic_req|=(1u<<NPART)-1u;ui_message("ALL NOTES OFF");}''','''        if(held!=mask&&!oct_pair.released){
            oct_pair.released=1;oct_pair.duration=clamp(fm1_ms-oct_pair.since,0,65535);
        }
        if(!held){
            if(oct_pair.valid&&oct_pair.duration>=FG_OCT_SHORT_MS&&oct_pair.duration<FG_OCT_UPDATE_MS&&kind==OCT_HOME)
                track_clear_all(oct_pair.track);
            else if(oct_pair.valid&&oct_pair.duration<FG_OCT_SHORT_MS){
                if(kind==OCT_FX||kind==OCT_PARAM)oct_fx_reset(cur_page());''')
edit('ui_input.c','oct_pair.chord=oct_pair.valid=1;oct_pair.since=fm1_ms;oct_pair.pending=0;','oct_pair.chord=oct_pair.valid=1;oct_pair.since=fm1_ms;oct_pair.pending=0;oct_pair.released=0;')
# Clear-all uses existing bank records and preserves timing, names, arrangement and FX.
edit('chain_simple.c','static void track_clear_all(unsigned k){','static int track_clear_check(unsigned k){')
edit('chain_simple.c','if(k>=6||transport_busy()){ui_message("STOP TO CLEAR");return;}','if(k>=6||transport_busy()){ui_message("STOP TO CLEAR");return 0;}')
edit('chain_simple.c','if(trk_keep(k)){ui_message("BANK WRITE BUSY");return;}','if(trk_keep(k)){ui_message("BANK WRITE BUSY");return 0;}')
edit('chain_simple.c','if(pat_refs(id,k,e)>proj_current_refs(id)){ui_message("SHARED PATTERN");return;}','if(pat_refs(id,k,e)>proj_current_refs(id)){ui_message("SHARED PATTERN");return 0;}')
edit('chain_simple.c','''        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return;}
    }
    for(unsigned e=0;e<12;e++)if(bank_used(k,e)){''','''        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return 0;}
    }
    return 1;
}
static int track_clear_write(unsigned k){
    for(unsigned e=0;e<12;e++)if(bank_used(k,e)){''')
edit('chain_simple.c','''        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return;}
        rec_empty(bk_rec,0);
        if(pat_keep_now(id,bk_rec)){ui_message("BANK WRITE BUSY");return;}''','''        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return 0;}
        rec_empty(bk_rec,0);
        if(pat_keep_now(id,bk_rec)){ui_message("BANK WRITE BUSY");return 0;}''')
edit('chain_simple.c','undo_clear();autosave_soon();ui.force=1;ui_message("TRACK CLEARED");','''undo_clear();autosave_soon();ui.force=1;return 1;
}
static void track_clear_all(unsigned k){
    if(track_clear_check(k)&&track_clear_write(k))ui_message("TRACK CLEARED");
}
static void track_clear_project(void){
    if(transport_busy()){ui_message("STOP TO CLEAR");return;}
    for(unsigned k=0;k<NPART;k++)if(!track_clear_check(k))return;
    for(unsigned k=0;k<NPART;k++)if(!track_clear_write(k))return;
    ui_message("ALL TRACKS CLEARED");''')
p=root/'ui_input.c';s=p.read_text();a=s.index('static void tracks_wipe(void)');b=s.index('\n/* OCT+ on an action page',a);p.write_text(s[:a]+'static void tracks_wipe(void) { track_clear_project(); }\n'+s[b:])
edit('ui_draw.c','"the patterns stay in PATTERNS"','"all A-F notes; no undo"')
# OMNI custom ADSR calculated with existing envelope coefficients; factory values use the original envelope.
edit('ui.c','if (e->ownenv && (id == P_ATK || id == P_EG2_ATK))','if (e->ownenv && (id == P_EG2_ATK || (id == P_ATK && e != &ENG_OMNI)))')
edit('eng_omni.c','static void om_note_on(track_t*t,voice_t*v){','''static int om_custom_env(const int16_t *p){
    return p[P_ATK]!=0||p[P_DEC]!=60||p[P_SUS]!=127||p[P_REL]!=110;
}
static void om_note_on(track_t*t,voice_t*v){''')
edit('eng_omni.c','v->s[0]=0;v->s[1]=1<<24;','v->s[0]=om_custom_env(t->p)?1:0;v->s[1]=v->s[0]&&t->p[P_ATK]?0:1<<24;')
edit('eng_omni.c','return v->s[1]<=0&&v->s[2]<=4;','return v->s[0]!=1&&v->s[1]<=0&&v->s[2]<=4;')
edit('eng_omni.c','    int32_t eq=e>>9, gain1=0','    int32_t old_e=e;\n    int32_t eq=e>>9, gain1=0')
edit('eng_omni.c','    int32_t target=e>>9;','''    if(om_custom_env(p)){
        // s[0] is the attack/decay state, no additional voice RAM.
        e=old_e;
        if(!v->gate){
            v->s[0]=3;e-=clamp(mulq16(e,t->esync_k[2]),1,1<<24);
            if(e<4096)e=0;
        }else if(v->s[0]==1){
            e=clamp(e+(int32_t)t->esync_k[0],0,1<<24);
            if(e==(1<<24))v->s[0]=2;
        }else{
            v->s[0]=2;
            int32_t sus=(int32_t)p[P_SUS]<<17;
            e+=mulq16(sus-e,t->esync_k[1]);
        }
        e=clamp(e,0,1<<24);
    }else v->s[0]=0;
    int32_t target=e>>9;''')
# Preserve independent notes already in destination step rather than overwriting with full-step tie.
edit('seq.c','''    s = &t->step[idx];
    t->rh_bak = *s;
    t->rh_last''','''    s = &t->step[idx];
    if(rec_poly(t) && s->time!=ST_TIE && (s->n||s->hit)){
        unsigned ti=trk_index(t);
        rec_mix[ti]=1;
        for(unsigned j=0;j<t->rh_n;j++)rec_n[ti][j]=t->rh_ties;
        rec_hold_mix(t,idx,len);
        return;
    }
    t->rh_bak = *s;
    t->rh_last''')
# Explicit same pitch onset is never a continuation of a previously tied note.
edit('seq.c','''        s->time = ST_NOTE;
        if (vel > 110)
            s->flags |= SF_ACCENT;
    }
    if (vel > s->vel)''','''        else if(!s->hit)s->acc &= (uint8_t)~(1u<<k);
        s->time = ST_NOTE;
        if (vel > 110)
            s->flags |= SF_ACCENT;
    }
    if (vel > s->vel)''')
# Do not turn an existing deliberate onset into a tie merely because a key is held.
edit('seq.c','''                if (idx != t->rh_start && !s->hit)
                    s->acc |= (uint8_t)(1u << x);''','''                // Preserve the existing onset (or existing tie) rather than
                // silently convert another recorded event into a continuation.''')
# Guard zero-sustain held voices against premature retirement; release still ends them.
edit('eng_omni.c','return v->s[0]!=1&&v->s[1]<=0&&v->s[2]<=4;','return v->s[0]!=1&&!(v->s[0]==2&&v->gate)&&v->s[1]<=0&&v->s[2]<=4;')
# Do not clear non-visible SEQ pages: chain section overview is a navigation page.
# Reset custom defaults as loaded by the normal browser, including factory aliases.
edit('upreset.c','static void oct_fx_reset(const page_t *p){','static unsigned custom_slot(unsigned,unsigned);\nstatic void oct_fx_reset(const page_t *p){')
edit('upreset.c','    int16_t base[P_COUNT];\n    for(unsigned j=0;j<P_COUNT;j++)base[j]=TP[j].def;','    int16_t base[P_COUNT];\n    if(u>=UP_SLOTS&&e<NENGINES&&pi<ENGINES[e]->npresets)u=custom_slot(e,pi);\n    for(unsigned j=0;j<P_COUNT;j++)base[j]=TP[j].def;')
# Factory reset stays accessible in PRO as before, not hidden when saves are enabled.
# Allow 2-second clear to win on release, before update countdown display takes over.
edit('main.c','fm1_ms - t0 > 2000u && fm1_ms - t0 < FG_OCT_UPDATE_MS','fm1_ms - t0 > 3000u && fm1_ms - t0 < FG_OCT_UPDATE_MS')
# Never mutate another project's bank record: check before keeping local dirty data.
edit('chain_simple.c','''    if(trk_keep(k)){ui_message("BANK WRITE BUSY");return 0;}
    for(unsigned e=0;e<12;e++)if(bank_used(k,e)){''','''    for(unsigned e=0;e<12;e++)if(bank_used(k,e)){''')
edit('chain_simple.c','''        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return 0;}
    }
    return 1;''','''        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return 0;}
    }
    if(trk_pid[k]&&proj_slot_refs(trk_pid[k]-1u)>proj_current_refs(trk_pid[k]-1u)){
        ui_message("SHARED PATTERN");return 0;
    }
    return 1;''')
# Full-cell ties sustain *every* preceding note. If the held set has changed
# (e.g. fingers lifted one at a time), use per-note ties for only live pitches.
edit('seq.c','''    if(rec_poly(t) && s->time!=ST_TIE && (s->n||s->hit)){
        unsigned ti=trk_index(t);''','''    unsigned different=0;
    if(rec_poly(t)){
        const step_t *prior=&t->step[t->rh_start];
        different=prior->n!=t->rh_n||prior->hit;
        for(unsigned j=0;j<prior->n&&!different;j++){
            unsigned a=0;
            while(a<t->rh_n&&t->rh_note[a]!=prior->note[j])a++;
            different=a==t->rh_n;
        }
    }
    if(rec_poly(t) && (different||(s->time!=ST_TIE&&(s->n||s->hit)))){
        unsigned ti=trk_index(t);
''')
# A simultaneous OCT chord is never an action-confirmation keypress.
edit('ui_input.c','''        oct_pair.chord=1;oct_pair.valid=0;oct_pair.kind=OCT_NONE;oct_pair.pending=0;
        return pressed;''','''        oct_pair.chord=1;oct_pair.valid=0;oct_pair.kind=OCT_NONE;oct_pair.pending=0;
        return pressed&~mask;''')
# Mixer and normal global/track/edit pages also reset their actual settings.
edit('ui_input.c','p->fam==FAM_GLO||\n       p->graph','p->fam==FAM_GLO||p->graph==GR_TRK||\n       p->graph')
edit('upreset.c','''    }else if(p->fam!=FAM_FX){
        // Only actual editable parameters''','''    }else if(p->graph==GR_TRK){
        static const uint8_t ids[]={P_LEVEL,P_PAN,P_REV,P_DLY};
        for(unsigned j=0;j<4;j++){
            unsigned id=ids[j];
            t->p[id]=motion_base[k][id]=j<2?TP[id].def:base[id];
        }
    }else if(p->fam!=FAM_FX){
        // Only actual editable parameters''')
# Do not claim a reset on a dedicated editor with no parameter descriptors.
edit('upreset.c','''        for(unsigned j=0;j<4;j++){
            int16_t *v=0;const param_desc_t *d=page_desc(p,j,&v);''','''        unsigned changed=0;
        for(unsigned j=0;j<4;j++){
            int16_t *v=0;const param_desc_t *d=page_desc(p,j,&v);''')
edit('upreset.c','''            if(!d||!v)continue;
            uintptr_t''','''            if(!d||!v)continue;
            changed=1;
            uintptr_t''')
edit('upreset.c','''        if(p->graph==GR_LANES)groove_punch[k][page_lane()]=0;
        if(p->fam==FAM_ARP)''','''        if(p->graph==GR_LANES)groove_punch[k][page_lane()]=0;
        if(!changed){motion_unguard(f);ui_message("NO PAGE SETTINGS");return;}
        if(p->fam==FAM_ARP)''')
