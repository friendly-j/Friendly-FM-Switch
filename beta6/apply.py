from pathlib import Path
src=Path('firmware/src')
def edit(f,a,b):
 p=src/f;s=p.read_text()
 if a not in s: raise SystemExit(f'{f}: missing {a[:100]}')
 p.write_text(s.replace(a,b,1))
# Preserve the save ABI / all eight legacy descriptors; only six tracks are audible.
edit('fx.c','#define RV_LEN 1024u','#define RV_LEN 512u\nstatic int16_t reverse_grain[6][2][RV_LEN] __attribute__((section(".pool")));')
edit('fx.c','int16_t grain[2][RV_LEN];uint16_t pos','uint16_t pos')
edit('fx.c','    fx3_t *s=fx3+k;','    if(k>=6)return;\n    int16_t (*grain)[RV_LEN]=reverse_grain[k];\n    fx3_t *s=fx3+k;')
edit('fx.c','s->grain[s->bank]','grain[s->bank]')
edit('fx.c','s->grain[1-s->bank]','grain[1-s->bank]')
edit('fx.c','#define DLY_LEN 63232u           /* 1.434 s, reserving 4608 bytes for the rack */','#define DLY_LEN 49152u           /* bounded delay memory (1.115 s mono at 44.1kHz) */')
# Preserve 93ms reverse window duration at reduced bandwidth rather than halve the duration.
edit('fx.c','if(++s->phase==4)','if(++s->phase==8)')
# More nonempty pending slots, while blank timing changes use only five bytes per ID.
edit('bank.c','#define PEND_N NTRK','#define PEND_N 16u')
edit('bank.c','static int ram_put(unsigned id,const uint8_t *r){','''static int record_blank(const uint8_t *r){
    step_t e;uint8_t bytes[9];
    if(r[0]!=BK_VER||r[1]!=PROJ_NP||r[7])return 0;
    memset(&e,0,sizeof e);step_clear(&e);step_put9(bytes,&e);
    for(unsigned j=0;j<NSTEP;j++)if(memcmp(r+BK_STEPS+j*9,bytes,9))return 0;
    for(unsigned j=BK_NUDGE;j<BK_REC;j++)if(r[j])return 0;
    return 1;
}
static int ram_put(unsigned id,const uint8_t *r){''')
edit('bank.c','    if (i == PEND_N)\n        for (i = 0; i < PEND_N && pend_id[i] != PAT_NONE; i++)','''    if(record_blank(r)){
        if(i<PEND_N)pend_id[i]=PAT_NONE;
        memcpy(startup.ram.timing[id%BK_POOL],r+2,5);
        bk.len[id%BK_POOL]=r[2]-64;bk.div[id%BK_POOL]=r[3]-64;bk.gen++;
        return 0;
    }
    if (i == PEND_N)
        for (i = 0; i < PEND_N && pend_id[i] != PAT_NONE; i++)''')
# Autosave must flush compressed blanks even when the full-record queue is empty.
p=src/'bank.c';s=p.read_text();s=s.replace('while (pend_free() < PEND_N)','while (keep_waiting())').replace('while (!rc && pend_free() < PEND_N)','while (!rc && keep_waiting())');p.write_text(s)
# Older code wrongly considered a valid blank record free of work in keep_all.
# Reclaim only unreferenced *blank* patterns, not orphaned music, if all IDs consumed.
edit('chain_simple.c','unsigned id=pool_alloc();if(id==NPAT)return 0;','''unsigned id=pool_alloc();
        if(id==NPAT){
            for(unsigned q=0;q<NPAT;q++)if(!pool_refs(q)&&!pat_read(q,bk_rec)&&record_blank(bk_rec)){id=q;break;}
            if(id==NPAT){ui_message("PATTERN POOL FULL");return 0;}
        }''')
edit('chain_simple.c','if(!section_prepare(k,a)||!section_read(k,a)){ui_message("BANK BUSY");return;}','''if(!twice && !bank_used(k,a) && !bank_used(k,a+1) && !trk_pid[k] &&
       seq_is_empty(TSEL) && !motion_count(TSEL)){ui_message("ALREADY EMPTY");return;}
    if(!section_prepare(k,a)||!section_read(k,a)){ui_message("BANK WRITE BUSY");return;}''')
# Make steps/pattern errors accurately distinguish out-of-space from write/stage issues.
p=src/'chain_simple.c';s=p.read_text().replace('ui_message("RAM FULL");return;', 'ui_message("PATTERN BANK BUSY");return;').replace('ui_message("BANK BUSY");return;', 'ui_message("PATTERN BANK BUSY");return;');p.write_text(s)
# A clear must be allowed to release records even when the RAM-only queue is full.
edit('chain_simple.c','static int section_read(unsigned k,unsigned a){','static int section_read(unsigned k,unsigned a,int writing_notes){')
edit('chain_simple.c','    if(!BK_ON){\n        unsigned room=0;','    if(!BK_ON && writing_notes){\n        unsigned room=0;')
edit('chain_simple.c','!section_read(k,a)){\n        ui_message("RETURN TO SECTION")','!section_read(k,a,1)){\n        ui_message("RETURN TO SECTION")')
edit('chain_simple.c','!section_read(k,a)){ui_message("BANK WRITE BUSY");return;}','!section_read(k,a,twice)){ui_message("BANK WRITE BUSY");return;}')
# Keep the exact root cause visible. Pattern pool full is distinct from pending-write pressure.
edit('chain_simple.c','static int section_prepare(unsigned k,unsigned a){','static const char *section_error;\nstatic int section_prepare(unsigned k,unsigned a){\n    section_error="PATTERN BANK BUSY";')
edit('chain_simple.c','if(id==NPAT){ui_message("PATTERN POOL FULL");return 0;}','if(id==NPAT){section_error="PATTERN POOL FULL";return 0;}')
edit('chain_simple.c','if(lists.ent[k][e][0])return 0;','if(lists.ent[k][e][0]){section_error="PATTERN DATA MISSING";return 0;}')
edit('chain_simple.c','if(!section_prepare(k,cur*2)||!section_prepare(k,dest*2)){\n        ui_message("PATTERN BANK BUSY");','if(!section_prepare(k,cur*2)||!section_prepare(k,dest*2)){\n        ui_message(section_error);')
edit('chain_simple.c','if(!section_prepare(k,a)){\n            ui_message("PATTERN BANK BUSY");','if(!section_prepare(k,a)){\n            ui_message(section_error);')
edit('chain_simple.c','if(!section_prepare(k,a)||trk_keep(k)){ui_message("PATTERN BANK BUSY");return;}','if(!section_prepare(k,a)){ui_message(section_error);return;}\n    if(trk_keep(k)){ui_message("PATTERN WRITE BUSY");return;}')
# Clear all six patterns on one track, preserving timing & sounds, disallow shared references.
edit('chain_simple.c','static void chain_simple_clear_parts(void){section_edit(0);}','''static void chain_simple_clear_parts(void){section_edit(0);}
static void track_clear_all(unsigned k){
    if(k>=6||transport_busy()){ui_message("STOP TO CLEAR");return;}
    if(trk_keep(k)){ui_message("BANK WRITE BUSY");return;}
    for(unsigned e=0;e<12;e++)if(bank_used(k,e)){
        unsigned id=ent_pat(k,e);
        // The current saved song may reference these IDs. Do not alter other saved songs silently.
        if(pat_refs(id,k,e)>proj_current_refs(id)){ui_message("SHARED PATTERN");return;}
        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return;}
    }
    for(unsigned e=0;e<12;e++)if(bank_used(k,e)){
        unsigned id=ent_pat(k,e);
        if(pat_read(id,bk_rec)){ui_message("PATTERN READ ERROR");return;}
        rec_empty(bk_rec,0);
        if(pat_keep_now(id,bk_rec)){ui_message("BANK WRITE BUSY");return;}
    }
    track_defaults_steps(trk+k);
    if(trk_pid[k])trk_sig[k]=trk_rec(k)?proj_hash(bk_rec,BK_REC):0;
    undo_clear();autosave_soon();ui.force=1;ui_message("TRACK CLEARED");
}''')
# Only exclude the current project's saved references from the clear protection.
edit('project.c','static uint32_t proj_slot_refs(uint32_t id)\n{','static uint32_t proj_refs_ex(uint32_t id,int only)\n{')
edit('project.c','    for (sl = 0; sl < 4u; sl++) {\n        const uint8_t *b = proj_slot[sl].raw;','    for (sl = 0; sl < 4u; sl++) {\n        if(only>=0 && sl!=(unsigned)only)continue;\n        const uint8_t *b = proj_slot[sl].raw;')
edit('project.c','/* an SKF2 or SKF3 record','static uint32_t proj_slot_refs(uint32_t id){return proj_refs_ex(id,-1);}\n/* an SKF2 or SKF3 record')
edit('project.c','static uint8_t proj_cur = PROJ_NO_SLOT;', 'static uint8_t proj_cur = PROJ_NO_SLOT;\nstatic uint32_t proj_current_refs(uint32_t id){return proj_cur<3?proj_refs_ex(id,proj_cur):0;}\n')
# New preset FX extension lives alongside the original 192-byte records. Upgrade old banks without losing slots.
edit('upreset.c','    up_rec_t r[UP_PER_BANK];','''    up_rec_t r[UP_PER_BANK];
    struct { uint8_t tag,origin;int8_t rack[4];uint8_t clean[4],fx3[4],eq; } fx[UP_PER_BANK];''')
edit('upreset.c','    if (len != (int)sizeof *bk || bk->magic','''    if(len==(int)__builtin_offsetof(up_bank_t,fx))memset(bk->fx,0,sizeof bk->fx);
    if ((len != (int)sizeof *bk && len != (int)__builtin_offsetof(up_bank_t,fx)) || bk->magic''')
# up_put: keep the FX metadata atomic, and clear it for replaced/imported legacy records.
edit('upreset.c','static int up_put(uint32_t k, const up_rec_t *r)','''static int up_put_ex(uint32_t k, const up_rec_t *r,const void *fxmeta)''')
edit('upreset.c','    bk = &up_bank[k / UP_PER_BANK];\n#if FELUCCA_FLASH','''    bk = &up_bank[k / UP_PER_BANK];
    unsigned ix=k%UP_PER_BANK;
#if FELUCCA_FLASH
    uint8_t oldfx[sizeof bk->fx[0]];memcpy(oldfx,&bk->fx[ix],sizeof oldfx);''')
edit('upreset.c','    if (r)\n        *up_rec(k) = *r;','''    if(fxmeta)memcpy(&bk->fx[ix],fxmeta,sizeof bk->fx[ix]);
    else memset(&bk->fx[ix],0,sizeof bk->fx[ix]);
    if (r)
        *up_rec(k) = *r;''')
edit('upreset.c','        *up_rec(k) = old;','        *up_rec(k) = old;memcpy(&bk->fx[ix],oldfx,sizeof oldfx);')
edit('upreset.c','static void up_slot_label(char *b, uint32_t k)','''static int up_put(uint32_t k,const up_rec_t *r){return up_put_ex(k,r,0);}
static void up_slot_label(char *b, uint32_t k)''')
edit('upreset.c','static int up_store(uint32_t k, const char *name)','static int up_store_ex(uint32_t k, const char *name,unsigned origin)')
edit('upreset.c','        int rc = up_put(k, &r);','''        __typeof__(up_bank[0].fx[0]) meta={0};
        meta.tag=0xD6;meta.origin=origin;
        memcpy(meta.rack,rack_knob[song.sel],4);memcpy(meta.clean,clean_knob[song.sel],4);
        memcpy(meta.fx3,fx3_knob[song.sel],4);meta.eq=ae_mode[song.sel];
        int rc = up_put_ex(k, &r,&meta);''')
edit('upreset.c','static int up_rename(uint32_t k, const char *name)','''static int up_store(uint32_t k,const char *name){
    unsigned origin=user_of(TSEL)==k&&up_used(k)&&up_rec(k)->engine==TSEL->eng_req&&up_bank[k/UP_PER_BANK].fx[k%UP_PER_BANK].tag==0xD6?up_bank[k/UP_PER_BANK].fx[k%UP_PER_BANK].origin:255;
    return up_store_ex(k,name,origin);
}
static int up_rename(uint32_t k, const char *name)''')
edit('upreset.c','    return up_put(k, &r);\n}', '''    __typeof__(up_bank[0].fx[0]) meta=up_bank[k/UP_PER_BANK].fx[k%UP_PER_BANK];
    return up_put_ex(k,&r,&meta);
}''')
edit('upreset.c','    t->user = (uint8_t)(k + 1u);\n    load_end(t);','''    const __typeof__(up_bank[0].fx[0]) *m=&up_bank[k/UP_PER_BANK].fx[k%UP_PER_BANK];
    if(m->tag==0xD6){
        unsigned guard=motion_guard();
        for(unsigned j=0;j<4;j++){
            rack_knob[song.sel][j]=clamp(m->rack[j],j==2?-127:0,127);
            clean_knob[song.sel][j]=m->clean[j]&127;fx3_knob[song.sel][j]=m->fx3[j]&127;
        }
        ae_mode[song.sel]=m->eq<AE_COUNT?m->eq:0;
        // Custom sound FX deliberately include its sends, regardless of KEEP SENDS.
        t->p[P_CHOR]=v[P_CHOR];t->p[P_DLY]=v[P_DLY];t->p[P_REV]=v[P_REV];
        motion_unguard(guard);
    }
    t->user = (uint8_t)(k + 1u);
    load_end(t);''')
edit('upreset.c','/* the engine a used slot\'s sound plays on','''static unsigned custom_slot(unsigned e,unsigned p){
    for(unsigned k=0;k<UP_SLOTS;k++){
        const __typeof__(up_bank[0].fx[0]) *m=&up_bank[k/UP_PER_BANK].fx[k%UP_PER_BANK];
        if(up_used(k)&&up_rec(k)->engine==e&&m->tag==0xD6&&m->origin==p)return k;
    }
    return UP_SLOTS;
}
static int custom_load(unsigned e,unsigned p){
    unsigned k=custom_slot(e,p);
    if(k>=UP_SLOTS||up_load(k))return 0;
    TSEL->preset=p;TSEL->user=0;return 1;
}
static void custom_save(void){
    unsigned e=TSEL->eng_req,p=TSEL->preset,u=user_of(TSEL),k=u;
    char name[13];
    if(transport_busy()){ui_message("STOP TO SAVE");return;}
    if(u<UP_SLOTS){up_name(u,name);p=up_bank[u/UP_PER_BANK].fx[u%UP_PER_BANK].tag==0xD6?up_bank[u/UP_PER_BANK].fx[u%UP_PER_BANK].origin:255;}
    else {
        if(e>=NENGINES||p>=ENGINES[e]->npresets){ui_message("NO FACTORY PRESET");return;}
        str_cpy(name,preset_get(ENGINES[e],p)->name,sizeof name);
        k=custom_slot(e,p);
        if(k==UP_SLOTS)for(k=0;k<UP_SLOTS&&(up_rec(k)->used||up_old(k));k++);
        if(k>=UP_SLOTS){ui_message("USER SLOTS FULL");return;}
    }
    int rc=up_store_ex(k,name,p);
    if(!rc||rc==3){if(u>=UP_SLOTS){TSEL->preset=p;TSEL->user=0;}ui_message(rc==3?"RAM ONLY PRESET":"PRESET SAVED");}
    else ui_message("PRESET SAVE FAILED");
}
static void custom_factory(void){
    unsigned u=user_of(TSEL),e=TSEL->eng_req,p=TSEL->preset;
    if(u<UP_SLOTS){
        const __typeof__(up_bank[0].fx[0]) *m=&up_bank[u/UP_PER_BANK].fx[u%UP_PER_BANK];
        if(m->tag!=0xD6||m->origin==255){ui_message("NO FACTORY SOURCE");return;}
        p=m->origin;
    }
    if(e>=NENGINES||p>=ENGINES[e]->npresets){ui_message("NO FACTORY PRESET");return;}
    apply_preset_to(TSEL,p);
    unsigned g=motion_guard();
    memset(rack_knob[song.sel],0,4);memset(clean_knob[song.sel],0,4);memset(fx3_knob[song.sel],0,4);ae_mode[song.sel]=0;
    // KEEP SENDS must not prevent an explicit factory reset.
    const preset_t *pr=preset_get(ENGINES[e],p);
    static const uint8_t fallback[4]={0,24,28,36};
    for(unsigned j=1;j<4;j++)TSEL->p[P_DIST+j]=pr->fx[j]?pr->fx[j]-1:fallback[j];
    for(unsigned j=0;j<NELEM(pr->more)&&pr->more[j].id;j++)
        if(pr->more[j].id==P_CHOR||pr->more[j].id==P_DLY||pr->more[j].id==P_REV)
            TSEL->p[pr->more[j].id]=pr->more[j].v;
    motion_unguard(g);ui.force=1;ui_message("FACTORY DEFAULT");
}
/* the engine a used slot's sound plays on''')
# Front-panel shortcuts; other factory browse paths get overrides too.
edit('ui.c','static int up_load(uint32_t k);','''static int up_load(uint32_t k);
static int custom_load(unsigned,unsigned);
static void custom_save(void);
static void custom_factory(void);
static void track_clear_all(unsigned);''')
edit('ui.c','static void apply_preset(uint32_t pi) { apply_preset_to(TSEL, pi); }','static void apply_preset(uint32_t pi) { if(!custom_load(TSEL->eng_req,pi))apply_preset_to(TSEL, pi); }')
edit('ui.c','else if(engine_preset(TSEL,e,k))return;','else if(!custom_load(e,k)&&engine_preset(TSEL,e,k))return;')
edit('ui.c','CF_INIT_STORE, CF_COUNT','CF_INIT_STORE, CF_CLEAR_TRACK, CF_COUNT')
edit('ui_input.c','    if(!ui.home && p->graph==GR_BROWSE && !k){','''    if(ui.home && k==3){confirm_open(CF_CLEAR_TRACK,song.sel);return 1;}
    if(!ui.home && p->graph==GR_BROWSE && k==1){custom_factory();return 1;}
    if(!ui.home && p->graph==GR_BROWSE && k==2){custom_save();return 1;}
    if(!ui.home && p->graph==GR_BROWSE && !k){''')
edit('ui_input.c','            } else if (kind == CF_CLEAR_TRKS) {','            } else if(kind==CF_CLEAR_TRACK){\n                track_clear_all(ui.confirm_trk);\n            } else if (kind == CF_CLEAR_TRKS) {')
edit('ui_draw.c','    case CF_CLEAR_TRKS:','    case CF_CLEAR_TRACK:\n        str_cpy(a,"CLEAR THIS TRACK?",24);\n        str_cpy(b,"all A-F notes; no undo",40);\n        break;\n    case CF_CLEAR_TRKS:')
edit('ui_blocks.c','[CF_CLEAR_TRKS] = "CLEAR"','[CF_CLEAR_TRACK] = "CLEAR", [CF_CLEAR_TRKS] = "CLEAR"')
edit('ui_draw.c','#define FG_VERSION "BETA 5"','#define FG_VERSION "BETA 6"')
print('Beta 6 memory, bank, clear, custom sound patches')
