# SPDX-License-Identifier: GPL-3.0-only
"""Host prototype. Apply once after groove/apply.py in disposable checkout."""
from pathlib import Path
src=Path("firmware/src")
def edit(f,a,b,end=None):
 p=src/f
 s=p.read_text()
 assert s.count(a)==1,a
 i=s.index(a)
 p.write_text(s[:i]+b+s[s.index(end,i+len(a)) if end else i+len(a):])
edit("core.h","#define NPAT 64u","""#if (!defined(GROOVE_HOST) || FELUCCA_FLASH) && !defined(FG_EMULATOR_TEST)
#error Section storage prototype requires an isolated simulator
#endif
#define NPAT 96u""")
f="bank.c"
for a,b in [("BK_PER 4u","BK_PER 6u"),("BK_MOT + MOTION_MAX * 4u","BK_MOT + 8u"),("BK_REC == 888u","BK_REC == 640u"),("0x31424B53u","0x36424746u"),("(r[7] & 127u) <= MOTION_MAX","(r[7] & 127u) <= 2u"),("(p[7] & 127u) > MOTION_MAX","(p[7] & 127u) > 2u"),("uint32_t id = np == P_COUNT || MOTION_ID(e)","if(n>=2)return 0;\n        uint32_t id = np == P_COUNT || MOTION_ID(e)"),("uint32_t automatic=lists.cur[k]<4u && ((chain_simple_mask>>k)&1u);","uint32_t automatic=1;"),("if (!lists.song && !chain_simple_mask)","if (0)"),("if (!lists.song && !automatic)","if (!lists.song && !blk)"),("for (last = automatic&&!lists.song?3u:NENT-1u;","for (last = NENT-1u;"),("if (blk && (cur < b1","if (blk && (!lists.song || cur < b1")]:edit(f,a,b)
edit("motion.c","if (i == MOTION_MAX) { motion_full","if (i == MOTION_MAX || (i==motion.count && motion_count(t)>=2)) { motion_full")
edit("ui.c","static uint8_t live_solo;","static char sections[6][8];\nstatic uint8_t live_solo;")
edit("ui_name.c","NK_PROJ_RENAME };","NK_PROJ_RENAME, NK_SECTION };")
edit("ui_name.c","    if (kind == NK_USER_SAVE || kind == NK_USER_RENAME) {", """    if(kind==NK_SECTION){
        str_cpy(nm.ph,"SECTION A",sizeof nm.ph);nm.ph[8]='A'+slot;
        memcpy(b,sections[slot],8);b[8]=0;
    }else if (kind == NK_USER_SAVE || kind == NK_USER_RENAME) {""")
edit("ui_name.c","    case NK_USER_SAVE:", """    case NK_SECTION:
        if(str_len(b)>8){ui_message("8 CHAR MAX");return;}
        memset(sections[nm.slot],0,8);memcpy(sections[nm.slot],b,str_len(b));break;
    case NK_USER_SAVE:""")
edit("ui_input.c","else{live_pick(-16);return 1;}","else{name_open(NK_SECTION,live_pattern(song.sel));return 1;}")
f="project.c"
for a,b in [('auto_eq[NTRK];','auto_eq[NTRK];char section[6][8];'),('memcpy(p->auto_eq,ae_mode,NTRK);','memcpy(p->auto_eq,ae_mode,NTRK);memcpy(p->section,sections,48);'),('memcpy(ae_mode,p->auto_eq,NTRK);','memcpy(ae_mode,p->auto_eq,NTRK);memcpy(sections,p->section,48);'),('if(ae_at+4+NTRK>PROJ_NAME_AT(f))return 0;', '''if(ae_at+64>PROJ_NAME_AT(f))return 0;
        memcpy(b+ae_at+12,"FG06",4);memcpy(b+ae_at+16,q->section,48);'''),('memset(q->auto_eq,0,NTRK);','''memset(q->auto_eq,0,NTRK);memset(q->section,0,48);
        if(ae_at+64<=end&&!memcmp(b+ae_at+12,"FG06",4))memcpy(q->section,b+ae_at+16,48);''')]:edit(f,a,b)
edit('ui_home.c','    char pat[4]',"""    unsigned slot=live_pattern(song.sel);
    char pat[9]={0};memcpy(pat,sections[slot],8);
    if(!pat[0])pat[0]='A'+slot;
    if(user_staged(song.sel)){pat[0]='A'+slot;pat[1]='>';pat[2]='A'+bank_next(song.sel)/2;pat[3]=0;}
""","    const char *values")
edit('ui_home.c','        cv_text_in(x,17+CAP_IN(M,21)',"""        if(i==2&&text_w(&AF_M,pat)>57)cv_text_fit(x+1,17+CAP_IN(S,21),&AF_S,pat,ink,bg,57);
        else cv_text_in(x,17+CAP_IN(M,21)""")
f='chain_simple.c'
edit(f,'static uint32_t live_pattern(uint32_t k){',"""static uint32_t live_pattern(uint32_t k){return (lists.cur[k]/2)%6;}
static void live_pick(int delta){
    unsigned k=song.sel,cur=live_pattern(k);
    int from=user_staged(k)?bank_next(k)/2:cur;
    int dest=clamp(from+delta,0,5);
    if(dest==cur){bank_cancel(k);return;}
    if(!bank_used(k,dest*2)){ui_message("EMPTY");return;}
    entry_ui(dest*2);ui.cursor=0;ui.force=1;
}
""","static int live_single")
edit(f,'static void groove_steps(int32_t delta){',"""static void groove_steps(int32_t delta){
    unsigned k=song.sel,a=2*live_pattern(k);
    if(transport_busy()){ui_message("STOP TO RESIZE");return;}
    int n=clamp(chain_summary_total(k)*1LL+delta,1,128);
    if(!bank_used(k,a)||!bank_used(k,a+1)||trk_keep(k)){ui_message("BANK BUSY");return;}
    if(ent_go(k,a))return;
    TSEL->p[P_SLEN]=n>64?64:n;motion_rebase(TSEL);
    if(trk_keep(k))return;
    lists.ent[k][a][1]=n>64?REPS_CHAIN:0;
    if(n>64){
        if(ent_go(k,a+1))return;
        TSEL->p[P_SLEN]=n-64;motion_rebase(TSEL);
        if(trk_keep(k)||ent_go(k,a))return;
    }
    ui.cursor=0;ui.force=1;
}
""","static void groove_length(")
edit(f,'static uint32_t chain_summary_total(uint32_t k){',"""static uint32_t chain_summary_total(uint32_t k){
    unsigned a=2*live_pattern(k);
    if(!bank_used(k,a))return trk[k].p[P_SLEN];
    return chain_part_len(k,a)+(ent_link(k,a)?chain_part_len(k,a+1):0);
}
""","/* Compact part strip")
edit("ui.c","static char sections[6][8];",'static char sections[6][8] __attribute__((section(".pool")));')
edit("project.c","static void project_new(void)\n{","static void project_new(void)\n{\n    memset(sections,0,48);")
edit("bank.c","    if (!lists.song && !((chain_simple_mask>>k)&1u))\n        return 0;","")
edit("chain_simple.c","static void live_pick(int delta){","""// Lazy allocation. Never overwrite another project's occupied slots.
static int section_prepare(unsigned k,unsigned a){
    if(bank_used(k,a)&&bank_used(k,a+1))return 1;
    if(transport_busy()||lists.song||trk_keep(k))return 0;
    for(unsigned e=a;e<=a+1;e++){
        if(bank_used(k,e))continue;
        if(lists.ent[k][e][0])return 0;
        unsigned id=pool_alloc();if(id==NPAT)return 0;
        memset(bk_rec,0,BK_REC);rec_empty(bk_rec,&trk[k]);
        bk_rec[2]=64+(e==a?16:64);
        if(pat_keep_now(id,bk_rec))return 0;
        lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=0;
    }
    return 1;
}
static void live_pick(int delta){""")
edit('chain_simple.c','if(!bank_used(k,dest*2)){ui_message("EMPTY");return;}', '''if(!section_prepare(k,cur*2)||!section_prepare(k,dest*2)){
        ui_message(transport_busy()?"STOP TO CREATE":"BANK BUSY");return;
    }''')
edit('chain_simple.c','if(!bank_used(k,a)||!bank_used(k,a+1)||trk_keep(k))','if(!section_prepare(k,a)||trk_keep(k))')
# Three songs x six visible tracks x six pairs of 64-step records.
edit('core.h','#define NPAT 96u','#define NPAT 216u')
edit('params.c','PD("SLOT", F_INT, 1, 4, 1)','PD("SLOT", F_INT, 1, 3, 1)')
edit('project.c','static int project_save_as(uint32_t slot, const char *name)\n{','static int project_save_as(uint32_t slot, const char *name)\n{\n    if(slot>=3)return 1;')
edit('project.c','static void project_load(uint32_t slot)\n{','static void project_load(uint32_t slot)\n{\n    if(slot>=3)return;')
edit('ui.c','if (i >= NTRK || i == song.sel)','if (i >= 6 || i == song.sel)')
edit('ui_graph.c','for(unsigned base=0;base<8;base+=4){','''for(unsigned base=0;base<6;base+=3){
            cv_begin(240,87,T_BG);track_rows(base,3,29);
            cv_blit(0,24+base*29);
        }
        cv_begin(240,2,T_BG);cv_blit(0,198);
        ''','live_controls();')
edit('ui_home.c','track_rows(0,8,17)','track_rows(0,6,22)')
for a,b in [('CAP_IN(V,21)','CAP_IN(V,h-1)'),('CAP_IN(M,21):CAP_IN(S,h-1)','CAP_IN(M,h-1):CAP_IN(S,h-1)'),('big?14:11','big?h-8:11')]:edit('ui_home.c',a,b)
f='bank.c'
edit(f,'#define BK_NSECT 20u','#define BK_NSECT 40u')
edit(f,'} bk;','} bk __attribute__((section(".pool")));')
edit(f,'0x36424746u','0x37424746u')
edit(f,'_Static_assert(FL_BANK_HI - FL_BANK_LO','''// Eleven spare data sectors and nine sectors from the end of USR1.
_Static_assert(FL_DATA_HI >= 0xBB000u && FL_SMP_HI == 0xEA000u,"Pro layout");
static uint32_t bk_sector(uint32_t i){
    return i<11 ? 0xB0000u+i*4096u : 0xCD000u+(i-11)*4096u;
}
''','#else')
edit(f,'return i < 2u ? 0xE7000u','return i>=20?0xC8000u+(i-20)*4096u:i < 2u ? 0xE7000u')
edit(f,'uint32_t i = (off - FL_BANK_LO) >> 12;', 'uint32_t i=off<0xCD000u?(off-0xB0000u)/4096u:11+(off-0xCD000u)/4096u;')
edit(f,'uint32_t i = off < 0xEA000u','uint32_t i=off<0xDC000u?20+(off-0xC8000u)/4096u:off < 0xEA000u')
edit(f,'uint32_t orig, uint64_t taken','uint32_t orig, const uint8_t *taken')
edit(f,'!((taken >> id) & 1u)','(!taken||!(taken[id/8] & (1u<<(id%8))))')
edit(f,'uint64_t taken = 0;','uint8_t taken[(NPAT+7)/8]={0};')
edit(f,'taken |= (uint64_t)1 << n;','taken[n/8]|=1u<<(n%8);')
edit(f,'    bk_hdr_t h[BK_NSECT];','    static bk_hdr_t h[BK_NSECT] __attribute__((section(".pool")));')
edit(f,'    uint8_t ok[BK_NSECT];','    uint8_t ok[BK_NSECT];')
f='eng_sample.c'
edit(f,'#define SMP_USER_SIZE 0x14000u','#define SMP_USER_SIZE (BOARD_SMK37?0xB000u:0x14000u)')
edit(f,'#define SMP_USER_HAS(k) 1','#define SMP_USER_HAS(k) ((unsigned)(k)<2u)')
edit(f,'#define SMP_SHOWN SMP_USER_SLOTS','#define SMP_SHOWN 2u')
edit(f,'#define SMP_PICK_MAX SMP_NALL - 1','#define SMP_PICK_MAX (SMP_NSETS+1)')
# Keep the eight-entry ABI for engine tables while limiting active tracks.
edit("core.h","    song.sel = (uint8_t)k;","    if(k>=6)return;\n    song.sel = (uint8_t)k;")
for unit,signature in [('voice.c','static void trk_note_on(track_t *t, uint32_t note, uint32_t vel)'),('voice.c','static void trk_note_go(track_t *t, uint32_t note, uint32_t vel)'),('seq.c','static void seq_tick(track_t *t, uint32_t n)')]:
 edit(unit,signature+'\n{',signature+'\n{\n    if(t==&trk[6]||t==&trk[7])return;')
edit('chain_simple.c','    if(bank_used(k,a)&&bank_used(k,a+1))return 1;', '''    if(k>=6||a>=12)return 0;
    if(bank_used(k,a)&&bank_used(k,a+1))return 1;''')
# Pending lengths are per logical section. Audio reads only this tiny table,
# never the flash driver or a record being rewritten by the UI.
edit("seq.c","static volatile uint8_t groove_total",'''static volatile uint8_t resize_to[8][6];
static volatile uint8_t groove_total''')
edit("launch.c","    if(groove_total[k]){",'''    groove_part[k]=q->slot&1u;
    groove_total[k]=q->slot<12?resize_to[k][q->slot/2]:0;
    if(groove_total[k])t->p[P_SLEN]=groove_len(k);
''','    else if(poly_live_len[k])' if '    else if(poly_live_len[k])' in (src/'launch.c').read_text() else 'else if(poly_live_len[k])')
edit('launch.c','launch_q[k].slot==1 && launch_q[k].adv','(launch_q[k].slot&1u) && launch_q[k].adv')
edit('bank.c','groove_total[k]<=64 && !cur','groove_total[k]<=64 && !(cur&1u)')
edit('project.c','    memset((void*)groove_total,0,sizeof groove_total);','    memset((void*)resize_to,0,sizeof resize_to);\n    memset((void*)groove_total,0,sizeof groove_total);')
edit('ui.c','  if(groove_total[k])groove_finish(k);','  groove_finish(k);')
f='chain_simple.c'
edit(f,'static int live_single(uint32_t);','''static void groove_finish(uint32_t k){
    for(unsigned s=0;s<6;s++){
        unsigned n=resize_to[k][s],a=2*s;
        if(!n)continue;
        // If stopped mid-shrink, leave the hidden half before unlinking it.
        if(n<=64 && lists.cur[k]==a+1 && ent_go(k,a))goto busy;
        for(unsigned i=0;i<(n>64?2u:1u);i++){
            unsigned len=i?n-64:n>64?64:n,id=ent_pat(k,a+i);
            if(id>=NPAT)goto busy;
            if(lists.cur[k]==a+i){
                trk[k].p[P_SLEN]=len;motion_rebase(&trk[k]);
                if(k==song.sel)ui.cursor%=len;
                if(trk_keep(k))goto busy;
            }else if(pool_len(id)!=len){
                if(pat_read(id,bk_rec))goto busy;
                bk_rec[2]=len+64;
                if(pat_keep_now(id,bk_rec))goto busy;
            }
        }
        lists.ent[k][a][1]=n>64?REPS_CHAIN:0;
        resize_to[k][s]=0;
        if(lists.cur[k]/2==s)groove_total[k]=0;
        ui.force=1;
    }
    return;
busy: ui_message("RESIZE PENDING");
}
''','static uint32_t live_pattern(')
edit(f,'static int live_single(uint32_t k){','','static void groove_steps(')
edit(f,'    if(transport_busy()){ui_message("STOP TO RESIZE");return;}', '''    if(song.playing){
        launch_t *q=&launch_q[k];
        if(lists.song||user_staged(k)||poly_pending_len[k]||poly_live_len[k]||q->done){
            ui_message("TIMING BUSY");return;
        }
        unsigned n=clamp((int)chain_summary_total(k)+delta,1,128);
        if(!bank_used(k,a)||!bank_used(k,a+1)){
            ui_message("STOP TO CREATE");return;
        }
        unsigned guard=motion_guard();
        if(!q->done && song.playing){
            unsigned part=lists.cur[k]&1u;
            groove_part[k]=part;
            resize_to[k][a/2]=groove_total[k]=n;
            lists.ent[k][a][1]=(part||n>64)?REPS_CHAIN:0;
            if(n<=64&&!part&&q->adv)q->armed=0;
            ui.force=1;
        }
        motion_unguard(guard);
        return;
    }
    if(transport_busy())return;''')
edit(f,'    if(!bank_used(k,a))return trk[k].p[P_SLEN];','''    if(resize_to[k][a/2])return resize_to[k][a/2];
    if(!bank_used(k,a))return trk[k].p[P_SLEN];''')
# Shift turns on the NOTES page. Copy only rhythm attributes; preserve
# destination step settings wherever another lane has already set them.
edit('ui_input.c','static void live_track(int delta){','''static struct {
    uint8_t size;
    struct {uint8_t hit,vel,probability,flags,cond;int8_t nudge;} step[64];
} rhythm __attribute__((section(".ramx")));
static void rhythm_turn(int d){
    track_t *t=TSEL;
    unsigned n=t->p[P_SLEN],l=ui.lane%NLANE;
    if(d<0){
        unsigned hits=0;
        for(unsigned i=0;i<n;i++){
            step_t *s=&t->step[i];
            rhythm.step[i].hit=(step_lanes(s)>>l)&1u;
            if(!rhythm.step[i].hit)continue;
            hits++;
            if((step_accents(s)>>l)&1u)rhythm.step[i].hit=2;
            rhythm.step[i].vel=s->vel;rhythm.step[i].probability=s->probability;
            rhythm.step[i].flags=s->flags&~SF_ACCENT;
            rhythm.step[i].cond=s->cond;rhythm.step[i].nudge=s->nudge;
        }
        rhythm.size=hits?n:0;
        ui_message(hits?"RHYTHM COPIED":"EMPTY LANE");return;
    }
    if(!rhythm.size){ui_message("COPY FIRST");return;}
    if(n<rhythm.size){ui_message("EXTEND STEPS");return;}
    unsigned i=0;
    for(;i<rhythm.size;i++)
        if(rhythm.step[i].hit && !(step_lanes(&t->step[i])&(1u<<l)))break;
    if(i==rhythm.size){ui_message("NO NEW HITS");return;}
    tl_undo_take(t,"RHYTHM");
    for(;i<rhythm.size;i++){
        step_t *s=&t->step[i];
        if(!rhythm.step[i].hit || (step_lanes(s)&(1u<<l)))continue;
        unsigned occupied=step_lanes(s);
        grid_hit(t,i,l,1);
        if(!occupied){
            s->vel=rhythm.step[i].vel;s->probability=rhythm.step[i].probability;
            s->flags=rhythm.step[i].flags;s->cond=rhythm.step[i].cond;
            s->nudge=rhythm.step[i].nudge;
        }
        grid_acc(t,i,l,rhythm.step[i].hit==2);
    }
    ui_message("RHYTHM MERGED");ui.force=1;
}
static void live_track(int delta){''')
edit('ui_input.c','        if(shift_held() && !mom_down() && groove_reset(pg,k)){','''        if(shift_held()&&!mom_down()&&!ui.home&&pg->graph==GR_ROLL&&
           (k==1||k==2||(k==3&&grid_on()))){
            shift_mark();home_long=0;
            if(transport_busy())ui_message("STOP TO EDIT");
            else if(k==2)undo_step(s>0);
            else if(k==3)rhythm_turn(s);
            else{
                unsigned a=2*live_pattern(song.sel);
                if(!ent_block(song.sel,a,&a,&held_end))ui_message("ONE PART");
                else if(!ent_go(song.sel,a+(s>0))){sel_drop();ui.cursor=0;ui.force=1;ui_message(s>0?"STEPS 65+":"STEPS 1-64");}
                else ui_message("BANK BUSY");
            }
            continue;
        }
        if(shift_held() && !mom_down() && groove_reset(pg,k)){'''.replace("unsigned a=2*live_pattern(song.sel);","unsigned held_end,a=2*live_pattern(song.sel);"))
# Remove the old four-part controls. Each section now owns exactly two records.
f="chain_simple.c"
edit(f,"static void groove_resize_part(","""static void chain_simple_knob(uint32_t slot,int32_t steps){
    if(slot==2)live_pick(steps);
    if(slot==3)groove_steps(steps);
}
""","static void groove_finish(")
edit(f,"static void chain_simple_edit(void) {","""static void chain_simple_edit(void){chain_simple_page(GR_ROLL);ui.cursor=0;}
static int chain_simple_navigate(uint32_t graph,int32_t dir){
    if(graph!=GR_CHAIN_SIMPLE||dir<0)return 0;
    chain_simple_edit();return 1;
}
""","static uint16_t chain_simple_color(")
edit(f,"static void chain_simple_draw(void) {","""static void chain_simple_draw(void){
    unsigned k=song.sel;
    cv_begin(240,60,T_BG);groove_seq_badge();
    cv_text_in(110,4,130,&AF_S,"SECTIONS",T_THEME,T_BG);
    cv_text_in(0,32,240,&AF_S,"K3 PATTERN    K4 STEPS",T_TEXT,T_BG);
    cv_blit(0,0);
    for(int half=0;half<2;half++){
        cv_begin(240,90,T_BG);
        for(int j=0;j<3;j++){
            int slot=half*3+j,a=slot*2,y=30*j;
            char name[9]={0},letter[2]={'A'+slot,0},len[9];
            memcpy(name,sections[slot],8);
            int sel=live_pattern(k)==slot;
            uint16_t bg=sel?T_TRK(k):T_SURF,ink=sel?0:T_TEXT;
            cv_rect(2,y,236,28,bg);
            cv_text_on(10,y+CAP_IN(M,28),&AF_M,letter,sel?0:T_TRK(k),bg);
            cv_text_on(44,y+CAP_IN(M,28),&AF_M,name,ink,bg);
            unsigned n=sel?chain_summary_total(k):resize_to[k][slot]?resize_to[k][slot]:
                chain_part_len(k,a)+(ent_link(k,a)?chain_part_len(k,a+1):0);
            fmt_int(len,n);
            cv_text_in(180,y+CAP_IN(M,28),52,&AF_M,n?len:"-",ink,bg);
        }
        cv_blit(0,60+half*90);
    }
    ui.force=0;
}
static void chain_simple_clear_parts(void){
    if(transport_busy()){ui_message("STOP FIRST");return;}
    tl_undo_take(TSEL,"CLEAR PART");
    track_defaults_steps(TSEL);ui.force=1;ui_message("PART CLEARED");
}
""","static uint32_t chain_summary_total(uint32_t k){")
edit('ui_layer.c','HOLD F5: ALL PARTS','HOLD F5: THIS PART')
edit('ui.c','static int chain_simple_unique(uint32_t,uint32_t);','')
edit('ui.c',' uint32_t cur=lists.cur[k],count=chain_simple_count(k);',''' trk[k].p[P_SLEN]=(int16_t)len;trk[k].p[P_SDIV]=(int16_t)div;motion_rebase(&trk[k]);
 if(k==song.sel)ui.cursor%=len;
 ui.force=1;return 1;
''','\n}')
edit('ui_input.c','    if(pg->graph==GR_STEPS && slot<=1u){','''    if(pg->graph==GR_STEPS&&slot==0u){groove_steps(steps);return;}
    if(pg->graph==GR_STEPS && slot==1u){''')
edit('ui_input.c','(k==1||k==2||(k==3&&grid_on()))','(k==1||k==2||grid_on())')
edit('ui_input.c','            else if(k==2)undo_step(s>0);','''            else if(!k){
                if(s>0){ui_message("LEFT TO CLEAR");continue;}
                unsigned i=0;
                while(i<TSEL->p[P_SLEN]&&!((step_lanes(&TSEL->step[i])>>ui.lane)&1u))i++;
                if(i<TSEL->p[P_SLEN]){
                    tl_undo_take(TSEL,"LINE");
                    for(;i<TSEL->p[P_SLEN];i++)grid_hit(TSEL,i,ui.lane,0);
                    ui.force=1;ui_message("LINE CLEARED");
                }
            }
            else if(k==2)undo_step(s>0);''')
edit('params.c','{"CHAIN", FAM_SEQ, SC_TRACK, GR_CHAIN_SIMPLE','{"SECTIONS", FAM_SEQ, SC_TRACK, GR_CHAIN_SIMPLE')
# One two-record edit fits inside an existing undo entry. Use the chunk
# scratch area above its first record; pat_keep_rec uses that first record.
edit("ui.c","static int undo_swap(undo_t *c)\n{","""static int section_swap(undo_t *);
static void section_edit(int);
static int undo_swap(undo_t *c)
{
    if(c->what==32)return section_swap(c);""")
edit('ui_input.c','(k==1||k==2||grid_on())','(k||s>0||grid_on()) && (k!=3||grid_on())')
edit('ui_input.c','                if(s>0){ui_message("LEFT TO CLEAR");continue;}','                if(s>0){section_edit(1);continue;}')
edit('ui_layer.c','HOLD F5: THIS PART','HOLD F5: SECTION')
edit('chain_simple.c','static void chain_simple_clear_parts(void){','''static void chain_simple_clear_parts(void){section_edit(0);}

#define SEC_BYTES (2u*BK_REC)
_Static_assert(__builtin_offsetof(undo_t,after)-__builtin_offsetof(undo_t,fm6)>=SEC_BYTES,"section undo fits");
static uint8_t *section_backup(undo_t *c){
    return (uint8_t*)c+__builtin_offsetof(undo_t,fm6);
}
// Read a consistent pair before modifying either half. Never evict queued
// edits unless the transport is stopped and the bank can flush them.
static int section_read(unsigned k,unsigned a){
    if(transport_busy()||user_staged(k)||trk_keep(k))return 0;
    while(pend_free()<2)if(pat_flush_one())return 0;
    bk_bufc=0;
    for(unsigned j=0;j<2;j++){
        unsigned id=ent_pat(k,a+j);
        if(id>=NPAT||pat_read(id,bk_buf+BK_REC*(1+j)))return 0;
    }
    return ent_pat(k,a)!=ent_pat(k,a+1);
}
static int section_apply(unsigned k,unsigned a,uint8_t *data,unsigned link){
    for(unsigned j=0;j<2;j++)
        if(pat_keep_rec(ent_pat(k,a+j),data+j*BK_REC))return 0;
    lists.ent[k][a][1]=link;
    lists.cur[k]=a;
    if(pat_load(&trk[k],ent_pat(k,a)))return 0;
    if(k==song.sel){ui.cursor=0;sel_drop();}
    ui.force=1;return 1;
}
static int section_swap(undo_t *c){
    unsigned k=c->trk-1,a=c->eng,old=lists.ent[k][a][1];
    if(k!=song.sel||2*live_pattern(k)!=a||c->pid!=lists.ent[k][a][0]||
       c->preset!=lists.ent[k][a+1][0]||!section_read(k,a)){
        ui_message("RETURN TO SECTION");return 0;
    }
    // pat_load uses bk_buf, so swap into the undo entry before reloading.
    uint8_t *saved=section_backup(c);
    memcpy(bk_buf+3*BK_REC,saved,SEC_BYTES);
    memcpy(saved,bk_buf+BK_REC,SEC_BYTES);
    unsigned link=c->user;c->user=old;
    return section_apply(k,a,bk_buf+3*BK_REC,link);
}
static void section_edit(int twice){
    unsigned k=song.sel,a=2*live_pattern(k),n=chain_summary_total(k);
    if(transport_busy()){ui_message("STOP TO EDIT");return;}
    if(twice&&n>64){ui_message("128 MAX");return;}
    if(!section_prepare(k,a)||!section_read(k,a)){ui_message("BANK BUSY");return;}
    uint8_t *src=bk_buf+BK_REC,*out=bk_buf+3*BK_REC;
    memcpy(out,src,SEC_BYTES);
    unsigned link=lists.ent[k][a][1];
    if(!twice){
        for(int j=0;j<2;j++){uint8_t *p=out+j*BK_REC;rec_empty(p,0);p[7]=0;}
    }else{
        link=2*n>64?REPS_CHAIN:0;
        for(unsigned j=0;j<(2*n>64?2:1);j++){
            uint8_t *p=out+j*BK_REC;
            unsigned len=2*n-j*64;if(len>64)len=64;
            memcpy(p,src,8);p[2]=64+len;
            for(unsigned i=0;i<len;i++){
                unsigned from=(64*j+i)%n;
                memcpy(p+BK_STEPS+i*9,src+BK_STEPS+from*9,9);
                step_t group[4];uint8_t *dest=p+BK_NUDGE+3*(i/4);
                nudge_unpack(group,src+BK_NUDGE+3*(from/4),4);
                int v=group[from%4].nudge;
                nudge_unpack(group,dest,4);group[i%4].nudge=v;nudge_pack(dest,group,4);
            }
            unsigned count=0;
            for(unsigned pass=0;pass<2;pass++)for(unsigned m=0;m<(src[7]&127);m++){
                uint8_t *ev=src+BK_MOT+m*4;
                unsigned pos=ev[0]&63;
                if(pos>=n){ui_message("HIDDEN LOCK");return;}
                pos+=pass*n;
                if(pos/64!=j)continue;
                if(count>=2){ui_message("LOCK LIMIT");return;}
                uint8_t *d=p+BK_MOT+4*count++;
                memcpy(d,ev,4);d[0]=(ev[0]&192)|(pos&63);
            }
            p[7]=(src[7]&128)|count;
        }
    }
    undo_label=twice?"DOUBLE":"CLEAR";
    undo_push(32);undo.trk=k+1;undo.what=32;undo.keep=0;
    undo.eng=a;undo.pid=lists.ent[k][a][0];undo.preset=lists.ent[k][a+1][0];
    undo.user=lists.ent[k][a][1];memcpy(section_backup(&undo),src,SEC_BYTES);
    if(!section_apply(k,a,out,link)){ui_message("EDIT FAILED");return;}
    ui_message(twice?"DOUBLED":"SECTION CLEARED");
}
''','static uint32_t chain_summary_total(uint32_t k){')
# Copy into unreferenced records first. Publish new IDs only after slot commit.
f='project.c'
edit(f,'static void project_clean(void);','''static void project_clean(void);
static int clone_patterns(project_t *);
static void clone_attach(project_t *);''')
edit(f,'    poly_live_flush();\n    if ((kr = keep_all()', '''    int clone=proj_cur<3 && slot!=proj_cur;
    if(slot!=proj_cur && project_used(slot)){ui_message("USE EMPTY SLOT");return 1;}
    poly_live_flush();
    if ((kr = keep_all()''')
edit(f,'    project_capture(p);\n    if (name)', '''    project_capture(p);
    if(clone && clone_patterns(p))return 2;
    if (name)''')
for indent in ('        ','    '):
 a='\n'+indent+'memcpy(&proj_slot[slot & 3u], &proj_wire, sizeof proj_wire);\n'+indent+'proj_name_get'
 edit(f,a,a.replace('proj_name_get','if(clone)clone_attach(p);\n'+indent+'proj_name_get'))
edit(f,'    if (keep_all() == 1) {\n        ui_way("PATTERNS FULL", WAY_PATTERNS);\n        return;\n    }\n    if (!project_restore_runtime','''    int err=keep_all();
    if(err){ui_message(err==1?"PATTERNS FULL":"SAVE ERROR");return;}
    if (!project_restore_runtime''')
edit('bank.c','static int keep_all(void)\n{','''static void clone_attach(project_t *p){
    memcpy(lists.ent,p->ent,sizeof lists.ent);
    for(unsigned k=0;k<NTRK;k++)trk_pid[k]=lists.ent[k][lists.cur[k]%NENT][0];
}
static int clone_patterns(project_t *p){
    unsigned need=0,room=0;
    for(unsigned i=0;i<NPAT;i++)room+=!pool_used(i);
    for(unsigned k=0;k<NTRK;k++)for(unsigned j=0;j<NENT;j++)
        need+=p->ent[k][j][0]!=0;
    if(need>room){ui_message("PATTERNS FULL");return 1;}
    for(unsigned k=0;k<NTRK;k++)for(unsigned j=0;j<NENT;j++){
        uint8_t *v=&p->ent[k][j][0];
        if(!*v)continue;
        unsigned id=pool_alloc();
        if(*v>NPAT||id>=NPAT||pat_read(*v-1,bk_rec)||pat_keep_now(id,bk_rec))goto fail;
        *v=id+1;
    }
    while(keep_waiting())if(pat_flush_one())goto fail;
    p->sum=proj_sum(p);
    return 0;
fail:ui_message("COPY ERROR");return 1;
}
static int keep_all(void)
{''')
# Simulator-only fault injection in the RAM backend.
edit('bank.c','static uint8_t bk_ram[BK_NSECT][0x1000];','''static uint8_t bk_ram[BK_NSECT][0x1000];
static int host_fail_program;''')
edit('bank.c','    uint8_t *p = bk_at(off);','''    if(host_fail_program && !--host_fail_program)return -1;
    uint8_t *p = bk_at(off);''')
# Keep the old four-part bar navigator from overwriting adjacent sections.
f='ui_input.c'
edit(f,'static void bar_edit_apply(track_t *t){','static void bar_edit_apply(track_t *t){bar_edit_current(t);}\n','static void edit_param(')
edit(f,'                if((chain_simple_mask>>song.sel)&1u){\n                    uint32_t at=ui.cursor/span,part,bar;', '                ', 'ui.cursor=(uint8_t)(span*clamp')
edit(f,'        uint32_t ck=song.sel%NTRK;\n        int parts=lists.cur[ck]', '        uint32_t cg=cur_page()->graph;\n', '        if(chain_simple_navigate(cg,d))')
edit(f,'        if(parts&&cur_page()->graph==GR_ROLL)page_step(d);','')
edit('bank.c','need+=p->ent[k][j][0]!=0;', 'need+=p->ent[k][j][0]!=0 && p->ent[k][j][0]!=PAT_REST;')
edit('bank.c','        if(!*v)continue;','        if(!*v||*v==PAT_REST)continue;')
edit('project.c','static int project_erase(uint32_t slot)\n{\n    slot &= 3u;','static int project_erase(uint32_t slot)\n{\n    if(slot>=3)return 1;')
# Never invoke the upstream erase-on-owner-change path. Reject foreign sector headers.
edit('project.c','static void persist_boot(void)                    /* before settings_init / panel_init */','''#if FELUCCA_FLASH
static int section_store_ok(void);
#endif
static void persist_boot(void)                    /* before settings_init / panel_init */''')
edit('project.c','    st_owner_check();                              /* never parse another firmware\'s store (storage.c) */','''    uint8_t tag[16],want[16];
    st_owner_tag(want);
    if(st_read(ST_OWNER_OFF,tag,16)){flash_ok=0;return;}
    if(memcmp(tag,want,16))for(unsigned i=0;i<16;i++)if(tag[i]!=255){flash_ok=0;return;}''')
edit('project.c','    fl_plain_window_init();','    if(!section_store_ok()){flash_ok=0;return;}\n    fl_plain_window_init();')
edit('bank.c','static int bk_newer(uint32_t a, uint32_t b)', '''// Spare bytes of the commit page identify our own unfinished writes.
static const uint32_t fg_pending[2]={0x35504746u,0xCAAFB8B9u};
static int section_store_ok(void){
    bk_bufc=0;
    for(unsigned i=0;i<BK_NSECT;i++){
        unsigned base=bk_sector(i);
        if(bk_read(base,bk_buf,256))return 0;
        bk_hdr_t h;
        memcpy(&h,bk_buf,sizeof h);
        if(h.magic==BK_MAGIC){
            if(bk_head(i,&h)||bk_body(i,&h))return 0;
            continue;
        }
        if(!memcmp(bk_buf+32,fg_pending,sizeof fg_pending))continue;
        for(unsigned j=0;j<256;j++)if(bk_buf[j]!=255)return 0;
        if(bk_read(base+256,bk_buf,BK_LEN))return 0;
        for(unsigned j=0;j<BK_LEN;j++)if(bk_buf[j]!=255)return 0;
    }
    return 1;
}
static int bk_newer(uint32_t a, uint32_t b)''')
edit('bank.c','    for (off = 0; off < BK_LEN; off += 256u)','''    if(bk_prog(base+32,fg_pending,sizeof fg_pending))return -1;
    for (off = 0; off < BK_LEN; off += 256u)''')
edit('bank.c','    return bk_read(bk_sector(bk.sect[c] - 1u) + 256u, bk_buf, BK_LEN) ? 2 : 0;', '''    unsigned i=bk.sect[c]-1u;
    bk_hdr_t h;
    return bk_head(i,&h)||h.chunk!=c||bk_body(i,&h)?2:0;''')
edit('bank.c','#define BK_ON 1\nstatic uint8_t bk_ram','static int host_storage=1;\n#define BK_ON host_storage\nstatic uint8_t bk_ram')
# In emulators without NOR, reuse boot headers and the otherwise idle write queue.
f='bank.c'
edit(f,'static void bank_boot(void)\n{\n    static bk_hdr_t h[BK_NSECT] __attribute__((section(".pool")));','''static union {
    bk_hdr_t headers[BK_NSECT];
    struct { uint8_t timing[BK_POOL][5],owner[PEND_N]; } ram;
} startup __attribute__((section(".pool")));
static void bank_boot(void)
{
    bk_hdr_t *h=startup.headers;
    memset(&startup,0,sizeof startup);''')
edit(f,'static int pat_read(uint32_t id, uint8_t *r)\n{','''static void rec_empty(uint8_t *,const track_t *);
static unsigned ram_slot(unsigned id){
    for(unsigned i=0;i<PEND_N;i++)if(startup.ram.owner[i]==id+1)return i;
    return PEND_N;
}
static int ram_put(unsigned id,const uint8_t *r){
    unsigned i=ram_slot(id);
    bk_bufc=0;
    rec_empty(bk_buf,0);
    if(bk_ver(r[0])&&((r[7]&127)||memcmp(r+8,bk_buf+8,BK_REC-8))){
        if(i==PEND_N){
            for(i=0;i<PEND_N&&startup.ram.owner[i];i++);
            if(i==PEND_N){ui_message("RAM FULL");return 1;}
        }
        startup.ram.owner[i]=id+1;
        memcpy(pend_rec[i],r,BK_REC);
    }else if(i<PEND_N)startup.ram.owner[i]=0;
    memcpy(startup.ram.timing[id],r+2,5);
    startup.ram.timing[id][0]=(r[2]-64)|(r[7]&128);
    bk.len[id]=bk_ver(r[0])?r[2]-64:0;
    bk.div[id]=r[3]-64;
    bk.gen++;
    return 0;
}
static int pat_read(uint32_t id, uint8_t *r)
{
    if(!BK_ON){
        if(id>=BK_POOL||!bk.len[id])return 1;
        unsigned i=ram_slot(id);
        if(i<PEND_N)memcpy(r,pend_rec[i],BK_REC);
        else {rec_empty(r,0);memcpy(r+2,startup.ram.timing[id],5);r[7]=r[2]&128;r[2]=64+bk.len[id];}
        return 0;
    }''')
edit(f,'static int pat_keep_rec(uint32_t id, const uint8_t *r)\n{','''static int pat_keep_rec(uint32_t id, const uint8_t *r)
{
    if(!BK_ON)return id>=BK_POOL||ram_put(id,r);''')
edit(f,'    if (!BK_ON)\n        return 0;\n    if (!trk_pid[k]', '    if (!trk_pid[k]')
edit(f,'    return pat_keep_rec(id, r) && (transport_busy()', '    return pat_keep_rec(id, r) && (!BK_ON || transport_busy()')
edit('chain_simple.c','    while(pend_free()<2)if(pat_flush_one())return 0;','''    if(!BK_ON){
        unsigned room=0;
        for(unsigned i=0;i<PEND_N;i++)room+=!startup.ram.owner[i];
        if(room<2)return 0;
    }
    while(pend_free()<2)if(pat_flush_one())return 0;''')
edit('bank.c','static int clone_patterns(project_t *p){','''static int clone_patterns(project_t *p){
    if(!BK_ON){ui_message("NO FLASH");return 1;}''')
edit('chain_simple.c','    entry_ui(dest*2);ui.cursor=0;ui.force=1;', '    if(!entry_go(k,dest*2)&&!BK_ON)ui_message("RAM ONLY");ui.cursor=0;ui.force=1;')
# E3. Track-local automation opt-in. Never persist an armed control.
f='motion.c'
edit(f,'static uint8_t motion_base_valid, motion_full;', '''static uint8_t motion_base_valid, motion_full;
static volatile uint8_t fx_auto;
static int fx_enabled(unsigned k){return (fx_auto>>k)&1u;}''')
edit(f,'    if (!rec_on(t) || t != TSEL) {','    if (!fx_enabled(k) || !rec_on(t) || t != TSEL) {')
edit(f,'        if (t == TSEL)\n            take_knob','        if (t == TSEL && fx_enabled(k))\n            take_knob')
edit(f,'        if (e->place != (k << 6 | step) || (e->lock && !play)) continue;', '''        if (e->place != (k << 6 | step) || (e->lock && !play)) continue;
        if(!fx_enabled(k) && !(e->lock && id==P_SGATE))continue;''')
edit(f,'static void motion_rebase(track_t *t)','''static void fx_arm(unsigned mask){
    unsigned f=motion_guard(),old=fx_auto;
    fx_auto=mask;
    for(unsigned k=0;k<6;k++)if((old&~mask)&(1u<<k))motion_restore(&trk[k]);
    motion_unguard(f);
}
static void motion_rebase(track_t *t)''')
edit('ui_input.c','groove_advanced^=1;theme_apply();','groove_advanced^=1;if(!groove_advanced)fx_arm(0);theme_apply();')
edit('ui_events.c','            motion_set_enabled(t, s > 0);','''            motion_set_enabled(t, s > 0);
        else if(slot==2u && groove_advanced){
            unsigned bit=1u<<song.sel;
            fx_arm(s>0?fx_auto|bit:fx_auto&~bit);
            ui.force=1;
        }''')
edit('ui.c','    ui.act2 = ui.ev_del = ui.ev_top = 0;','    ui.act2 = ui.ev_del = 0;ui.ev_top=pg->graph==GR_EVENTS;')
edit('ui_draw.c','            draw_column(2, "", "", "", VR_THEME, -1, ICON_NONE);\n            draw_act_column(3, "CLEAR", motion_count(t)', '''            draw_column(2, "FX AUTO",fx_enabled(song.sel)?"ON":"OFF","",VR_LIVE,-1,ICON_AUTO);
            draw_act_column(3, "CLEAR", motion_count(t)''')
edit('ui_draw.c','a[7] = (char)(\'1\' + k % NTRK);\n        break;\n    case CF_OVR_USER:', '''a[7] = (char)('1' + k % NTRK);
        str_cpy(b,"This half incl. locks",40);
        break;
    case CF_OVR_USER:''')
edit('project.c','    if (p != input) memcpy(p, input, sizeof *p);','    fx_arm(0);\n    if (p != input) memcpy(p, input, sizeof *p);')
edit('project.c','static void project_new(void)\n{','static void project_new(void)\n{\n    fx_arm(0);')
edit('motion.c','            if ((e->place >> 6) != k || MOTION_ID(e) != id || e->lock || s > (int32_t)step', '            if (!fx_enabled(k) || (e->place >> 6) != k || MOTION_ID(e) != id || e->lock || s > (int32_t)step')
# E4.1. Keep sample IDs 32..34, give the extra twenty chunks IDs 35..54.
# Legacy PUT assumes sixteen chunks and can leave projects pointing at stale IDs.
f="editor_backup.c"
edit(f,'static const uint8_t ED_BK_IDS[29]', '''static const uint8_t ED_BK_IDS[] = {
  0,1,2,3,4,6,7,9,32,33,34,
  16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,
  35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54
};
#define ED_BK_BANK(i) (((i)>=16u&&(i)<32u)||((i)>=35u&&(i)<=54u))
#define ED_CHUNK(i) ((i)-((i)<32u?16u:19u))
_Static_assert(BK_CHUNKS==36 && BK_LEN==3840,"USB backup layout");
''','#define ED_BK_N')
edit(f,'return bank_chunk(id - 16u, len);','return bank_chunk(ED_CHUNK(id), len);')
edit(f,'        const smp_user_hdr_t *h =','        if(!SMP_USER_HAS(k))return 0;\n        const smp_user_hdr_t *h =')
edit(f,'    if (ed_flash_stop()) return 3;\n    (void)keep_all();','''    ed_bk_valid=0;
    if(transport_busy())return 3;
    if(!BK_ON || keep_waiting())return 4;''')
edit(f,'static int ed_bk_panel_valid(', '', 'static int ed_backup_handle(')
edit(f,'        ed_b(1); ed_b(rc); ed_b(rc ? 0u : ED_BK_N);','        ed_b(BOARD_SMK37?3:2); ed_b(rc); ed_b(rc ? 0u : ED_BK_N);')
edit(f,'            ed_b(ED_BK_IDS[i]);','''            unsigned id=ED_BK_IDS[i];
            if(ED_BK_BANK(id)&&bk.sect[ED_CHUNK(id)]&&bk_bufc!=ED_CHUNK(id)+1u){
                ed_bk_valid=0;ed_n=6;ed_b(4);ed_b(0);return 1;
            }
            ed_b(ED_BK_IDS[i]);''')
edit(f,'        uint32_t rc = ed_bk_write(a, n);','        uint32_t rc = 1; /* export only */')
# Validate the committed header and payload before exposing a block.
edit("bank.c","        if (bk_read(bk_sector(bk.sect[c] - 1u) + 256u, bk_buf, BK_LEN))","""        bk_hdr_t header;
        unsigned sector=bk.sect[c]-1u;
        if(bk_head(sector,&header)||header.chunk!=c||bk_body(sector,&header))""")
edit("editor_backup.c","    ed_bk_valid=0;\n    if(transport_busy())","    ed_bk_valid=0;bk_bufc=0;\n    if(transport_busy())")
exec((Path(__file__).parent/'arrange.py').read_text())
# No implicit conversion of the factory storage layout, including on read failure.
edit('storage_hw.c','    int rc;\n#if BOARD_SMK37\n    if (!FL_STORE_OK(off, 0x1000u)', '''    int rc;
    if(!flash_ok || !FL_STORE_OK(off,0x1000u))return -8;
''','    f = irq_save();')
edit('storage.c','static void st_stock_release(void)              /* erase', 'static void st_stock_release(void) {}\n','static int st_in_usrflash(uint32_t off) {')
edit('storage_hw.c','    if (!FL_STORE_OK(off, n))','    if (!flash_ok || !FL_STORE_OK(off, n))')
edit('project.c','    st_owner_tag(want);','''    if(st_read(FL_STOCKTAG_OFF,tag,8)){flash_ok=0;return;}
    for(unsigned i=0;i<8;i++)if(tag[i]!=255){flash_ok=0;return;}
    st_owner_tag(want);''')
# The editor's legacy third slot overlaps the FM-1 bank. Reject before stopping audio.
for n in [1,5,2]:
 edit('editor.c',f'na < {n}u || a[0] >= SMP_USER_SLOTS || !flash_ok',f'na < {n}u || !SMP_USER_HAS(a[0]) || !flash_ok')
edit('slice_store.c','    if (!usr_nz[k])                                  /* emptied', '    if (!SMP_USER_HAS(k) || !usr_nz[k])              /* emptied')
