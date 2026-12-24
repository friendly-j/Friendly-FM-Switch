# SPDX-License-Identifier: GPL-3.0-only
"""Apply only in a disposable E5.2 checkout. FM-1 volatile playback trial."""
from pathlib import Path
src=Path("firmware/src")
def change(name,a,b,end=None):
 p=src/name
 s=p.read_text()
 assert s.count(a)==1,(name,a)
 i=s.index(a)
 p.write_text(s[:i]+b+s[s.index(end,i+len(a)) if end else i+len(a):])
# Separate translation unit from the original package loader. Restrict even direct
# sample editor driver calls. Never enable the emulator configuration here.
change('felucca.c','#include "fm1_cc.h"','''#define FG_RAM_TRIAL 1
#include "fm1_cc.h"''')
change('core.h','#if (!defined(GROOVE_HOST) || FELUCCA_FLASH) && !defined(FG_EMULATOR_TEST)', '''#if defined(FG_RAM_TRIAL)
#if BOARD_SMK37 || !FELUCCA_FLASH || !FELUCCA_OTA || defined(FG_EMULATOR_TEST)
#error FM-1 RAM trial requires the FM-1 updater
#endif
#elif !defined(GROOVE_HOST) || FELUCCA_FLASH''')
change('../hal/fm1_flash_map.h','#define FL_GUARD(off, n) FL_RANGE_OK(off, n)', '''#ifdef FG_RAM_TRIAL
#define FL_GUARD(off, n) ((n)!=0 && FL_IN(off,n,FL_OTA_LO,FL_OTA_HI))
#else
#define FL_GUARD(off, n) FL_RANGE_OK(off, n)
#endif''')
change('storage_hw.c','static uint8_t flash_ok;', '''static const uint8_t flash_ok=0;
static uint8_t trial_update_ok;''')
change('project.c','    union { persist_t per; sks_t sks; } p;', '''    unsigned f=irq_save();
    uint32_t id=FL_FAR(fl_jedec_ram)();
    irq_restore(f);
    trial_update_ok=(id==0x856014u || id==0xB36014u);
''','#endif\n}\n\n/* a project there')
for call in ['ota_boot_cleanup','ota_session']:
 p=src/'main.c'
 import re
 s,n=re.subn(r'if \(flash_ok\)(\s+)'+call+r'\(\)',r'if (trial_update_ok)\1'+call+'()',p.read_text())
 assert n==1
 p.write_text(s)
change('ui_draw.c','    cv_blit(0,154);','''    cv_text_in(0,51-AF_S_CAP_Y,240,&AF_S,"E6.3 FM-1   RAM ONLY",blue,bg);
    cv_blit(0,154);''')
change('main.c','    kb_boot_hold = 0;','    kb_boot_hold = 0;\n    ui_message("RAM ONLY - NO SAVES");')
import shutil
trial=Path("trial")
trial.mkdir(exist_ok=True)
for name in ["demo.c","arrange_test.h","usb_test.h"]:
 shutil.copyfile(Path(__file__).resolve().parent.parent/"six"/name,trial/name)
# Use the same test inputs as E5 but remove persistence-dependent assertions.
change('../../trial/demo.c','    draw_splash();capture','    host_storage=0;bank_boot();draw_splash();capture')
change('../../trial/arrange_test.h','    project_new();transport_req=0;', '    host_storage=0;bank_boot();project_new();transport_req=0;')
change('../../trial/arrange_test.h','    assert(!project_save(0));memset(&form,0,sizeof form);\n    bank_boot();project_load(0);transport_req=0;frame();','','    assert(form.order[0]==2&&form.order[1]==17);')
change('../../trial/arrange_test.h','    for(int i=0;i<32;i++)form.order[i]=1+i*3;', '    assert(!BK_ON);puts("PASS RAM arrangement");\n','\n}')
# 3 sounding tracks (5 A + 3 B halves), 3 silent timing lanes. 8 RAM records total.
change('../../trial/arrange_test.h','            uint8_t note=40+k+12*j;', '            if(k>=3)continue;\n            uint8_t note=40+k+12*j;')
change('../../trial/arrange_test.h','&&trk[k].step[0].note[0]==40+k+(part==2?12:part*30)', '&&(k>=3?!trk[k].step[0].n:trk[k].step[0].note[0]==40+k+(part==2?12:part*30))')
shutil.copyfile(Path(__file__).with_name("live.h"),trial/"live.h")
change('../../trial/demo.c','int main(int argc,char**argv){','#include "live.h"\nint main(int argc,char**argv){')
change('../../trial/demo.c',' ui_power_on();frame();bank_boot();',' ui_power_on();frame();bank_boot();\n if(argc==3&&!strcmp(argv[2],"live")){live_test();return 0;}')
# LIVE owns every pixel below its header. Never clear the old card edges first.
change('ui_draw.c','static void draw_frame(void)\n{','static void draw_frame(void)\n{\n    if(live_rows())return;')
change('ui_graph.c','        cv_begin(240,2,T_BG);cv_blit(0,198);','')
change('ui_home.c','    cv_begin(240,40,T_BG);','    cv_begin(240,42,T_BG);')
change('ui_home.c','    cv_blit(0,200);','    cv_blit(0,198);')
f='chain_simple.c'
change(f,'    if(transport_busy()||lists.song||trk_keep(k))return 0;', '''    if(BK_ON||launch_q[k].done||trk_keep(k))return 0;''')
change(f,'        lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=0;', '''        lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=0;
        if(lists.cur[k]==e&&!trk_pid[k]){trk_pid[k]=id+1;trk_sig[k]=0;}''')
change(f,'    if(!entry_go(k,dest*2)&&!BK_ON)ui_message("RAM ONLY");ui.cursor=0;ui.force=1;', '''    if(song.playing){
        launch_t *q=&launch_q[k];
        unsigned g=motion_guard();
        q->armed=0;chain_go[k]=0;
        motion_unguard(g);
        bank_poll_trk(k);
        if(trk_keep(k)||stage_entry(k,dest*2,LAUNCH_NOW,0,0)==4){
            ui_message("RAM FULL");return;
        }
    }else if(entry_go(k,dest*2))return;
    ui.cursor=0;ui.force=1;''')
change(f,'        if(!bank_used(k,a)||!bank_used(k,a+1)){\n            ui_message("STOP TO CREATE");return;', '''        if(!section_prepare(k,a)){
            ui_message("RAM FULL");return;''')
change(f,'ui_message(transport_busy()?"STOP TO CREATE":"BANK BUSY");','ui_message("RAM FULL");')
# A manual selection lasts to the next arrangement pass. Other lanes keep their clocks.
change('seq.c','    uint32_t end,when;', '    uint32_t end,when,start[6];')
change('launch.c','            track_t *t=&trk[k];\n            launch_swap(t);','            track_t *t=&trk[k];\n            ar.start[k]=q->at;\n            launch_swap(t);')
change('bank.c','    uint32_t f, l, j;\n    k %= NTRK;', '''    uint32_t f, l, j;
    if(k<6&&e<12&&resize_to[k][e/2]&&bank_used(k,e)){
        unsigned n=resize_to[k][e/2];
        return ((e&1)?(n>64?n-64:0):(n>64?64:n))*DIV_48[pool_div(ent_pat(k,e))];
    }
    k %= NTRK;''')
change(f,'        ar.when=q->at+ent_len48(k,e);','        ar.when=ar.start[k]+ent_len48(k,e);')
change(f,'static void live_pick(int delta){\n    if(ar.run)return;', '''static void live_pick(int delta){
    bank_poll_trk(song.sel);
    if(ar.run&&ar.run!=1)return;''')
change(f,'    if(song.playing){\n        launch_t *q=&launch_q[k];\n        unsigned g=motion_guard();','''    if(song.playing){
        launch_t *q=&launch_q[k];
        if(trk_keep(k)){ui_message("RAM FULL");return;}
        unsigned g=motion_guard();
        unsigned arranged=ar.run;
        if(q->done||!song.playing||(arranged&&arranged!=1)){motion_unguard(g);return;}
        if(arranged)ar.run=4;''')
change(f,'        bank_poll_trk(k);\n        if(trk_keep(k)||stage_entry(k,dest*2,LAUNCH_NOW,0,0)==4){\n            ui_message("RAM FULL");return;\n        }','''        if(arranged){
            unsigned now=launch_steps*12u+launch_pos*12u/div_samples(2);
            ar.when=(now+24>=ar.end)?ar.end:(now/12+1)*12;
        }
        int rc=stage_entry(k,dest*2,LAUNCH_NOW,arranged?3:0,0);
        if(arranged){RING_PUBLISH();if(ar.run==4)ar.run=1;}
        if(rc==4||rc==1){ui_message("CHECK PATTERN");return;}''')
change(f,'static void groove_steps(int32_t delta){\n    if(ar.run)return;', '''static void groove_steps(int32_t delta){
    bank_poll_trk(song.sel);
    if(ar.run&&ar.run!=1)return;''')
change(f,'        if(lists.song||user_staged(k)||poly_pending_len[k]||poly_live_len[k]||q->done){','''        if(user_staged(k)&&q->slot<12&&!q->done){
            unsigned b=q->slot&~1u;
            int old=resize_to[k][b/2];
            if(!old)old=pool_len(ent_pat(k,b))+(ent_link(k,b)?pool_len(ent_pat(k,b+1)):0);
            unsigned n=clamp(old+delta,1,128),g=motion_guard();
            if(q->armed&&!q->done){
                resize_to[k][b/2]=n;lists.ent[k][b][1]=n>64?REPS_CHAIN:0;
                ui.force=1;
            }
            motion_unguard(g);return;
        }
        if(poly_pending_len[k]||poly_live_len[k]||q->done){''')
change(f,'            if(n<=64&&!part&&q->adv)q->armed=0;', '''            if(ar.run==1&&q->adv==3){
                unsigned now=launch_steps*12u+launch_pos*12u/div_samples(2);
                if(now+24<ar.end){
                    ar.run=4;q->armed=0;
                    if(part&&n<=64)ar.start[k]=now;
                }
            }else if(n<=64&&!part&&q->adv)q->armed=0;''')
change(f,'        motion_unguard(guard);\n        return;\n    }\n    if(transport_busy())return;', '''        motion_unguard(guard);
        if(ar.run==4){arr_poll();RING_PUBLISH();if(ar.run==4)ar.run=1;}
        return;
    }
    if(transport_busy())return;''')
change('ui_home.c','    fmt_int(steps,chain_summary_total(song.sel));','''    unsigned queued=bank_next(song.sel)/2;
    fmt_int(steps,user_staged(song.sel)&&queued<6&&resize_to[song.sel][queued]?
        resize_to[song.sel][queued]:chain_summary_total(song.sel));''')
change('../../trial/demo.c',' if(argc==3&&!strcmp(argv[2],"live"))', ' if(argc==3&&!strcmp(argv[2],"override")){arrange_live_test();return 0;}\n if(argc==3&&!strcmp(argv[2],"live"))')
# A queued manual override in ARRANGE is also a K3/K4 target until its step arrives.
change('bank.c','launch_q[k % NTRK].armed && !launch_q[k % NTRK].adv','launch_q[k % NTRK].armed && (!launch_q[k % NTRK].adv || (launch_q[k % NTRK].adv==3&&launch_q[k % NTRK].mode==LAUNCH_NOW))')
change(f,'    if(dest==cur){bank_cancel(k);return;}', '''    if(dest==cur){
        if(ar.run&&user_staged(k)){
            unsigned g=motion_guard();
            if(ar.run==1&&user_staged(k)){ar.run=4;launch_q[k].armed=0;}
            motion_unguard(g);
            if(ar.run==4){arr_poll();RING_PUBLISH();if(ar.run==4)ar.run=1;}
        }else bank_cancel(k);
        ui.force=1;return;
    }''')
change('../../trial/demo.c',' if(argc==3&&!strcmp(argv[2],"live"))', ' if(argc==3&&!strcmp(argv[2],"dense")){dense_test();return 0;}\n if(argc==3&&!strcmp(argv[2],"live"))')
# RAM-only trial. Reallocate three unused project images, without aliasing them.
p=src/'project.c'
s=p.read_text().replace('project_store_t proj_slot[4]', 'project_store_t proj_slot[1]').replace('slot>=3','slot>=1').replace('sl < 4u; sl++) {\n        const uint8_t *b = proj_slot','sl < 1u; sl++) {\n        const uint8_t *b = proj_slot')
s=s.replace('proj_slot[slot & 3u]','proj_slot[0]').replace('proj_slot[slot]','proj_slot[0]')
p.write_text(s)
change('project.c','    trial_update_ok=', '    memset(proj_slot,0,sizeof proj_slot);\n    trial_update_ok=')
change('project.c','static int project_used(uint32_t slot)\n{','static int project_used(uint32_t slot)\n{\n    if(slot)return 0;')
change('project.c','static int project_name(uint32_t slot, char *b)\n{','static int project_name(uint32_t slot, char *b)\n{\n    if(slot){b[0]=0;return 0;}')
change('project.c','static int project_rename(uint32_t slot, const char *name)\n{','static int project_rename(uint32_t slot, const char *name)\n{\n    if(slot)return 1;')
change('project.c','static int proj_old(uint32_t slot) { return !FELUCCA_LEGACY','static int proj_old(uint32_t slot) { return !slot && !FELUCCA_LEGACY')
change('editor_backup.c','if (id >= 2u && id <= 5u) {','if (id == 2u) {')
change('bank.c','if (o < 4u)','if (o < 1u)')
change('params.c','[G_SLOT] = PD("SLOT", F_INT, 1, 3, 1)','[G_SLOT] = PD("SLOT", F_INT, 1, 1, 1)')
change('bank.c','static unsigned ram_slot(unsigned id){','''#define RAM_HALVES 24u
static uint8_t extra_ram[RAM_HALVES-PEND_N][BK_REC] __attribute__((section(".noinit")));
_Static_assert(sizeof extra_ram<=3*sizeof(project_store_t),"trial storage budget");
static uint8_t *ram_record(unsigned i){
    return i<PEND_N?pend_rec[i]:extra_ram[i-PEND_N];
}
static unsigned ram_slot(unsigned id){''')
change('bank.c','owner[PEND_N]', 'owner[24]')
p=src/'bank.c';s=p.read_text()
a=s.index('static unsigned ram_slot(');b=s.index('    uint32_t i = pend_at(id), c = bk_chunk(id);',a)
s=s[:a]+s[a:b].replace('PEND_N','RAM_HALVES').replace('pend_rec[i]','ram_record(i)')+s[b:]
p.write_text(s)
change(f,'i<PEND_N;i++)room+=!startup.ram.owner[i];','i<RAM_HALVES;i++)room+=!startup.ram.owner[i];')
change('../../trial/demo.c','assert(trk_keep(0)&&TSEL->step[0].note[0]==90);','assert(!trk_keep(0)&&TSEL->step[0].note[0]==90);')
# Existing halves can be updated or cleared even at capacity.
change(f,'        if(room<2)return 0;', '''        for(unsigned j=0;j<2;j++){
            unsigned id=ent_pat(k,a+j);
            if(id<NPAT&&ram_slot(id)<RAM_HALVES)room++;
        }
        if(room<2)return 0;''')
change('project.c','static void project_new(void)\n{','static void bank_boot(void);\nstatic void project_new(void)\n{')
change('project.c','    lists_clear();\n    scene_forget();','    lists_clear();\n    if(!project_used(0))bank_boot();\n    scene_forget();')
change('../../trial/demo.c','hidden step 128 and capacity refusal','hidden step 128 and ninth record')
# A cleared step must compare equal to a fresh rest in ram_put.
change('ui.c','static void step_clear(step_t *st)\n{','static void step_clear(step_t *st)\n{\n    memset(st->note,0,sizeof st->note);')
# A NOW change in mid-pass must still take the upcoming 64/65 boundary.
change('launch.c','    take_p0[k] = take_pass[k];                     /* (phase 5)', '    take_p0[k] = (uint16_t)(take_pass[k] - (now && !ar.run && !launch_q[k].adv)); /* (phase 5)')
change(f,'        int rc=stage_entry(k,dest*2,LAUNCH_NOW,arranged?3:0,0);','''        unsigned target=dest*2;
        if(!arranged && !lists.song && trk[k].p[P_DIR]==DIR_FWD &&
           chain_summary_total(k)==128 && ent_link(k,target) &&
           (resize_to[k][dest]?resize_to[k][dest]==128:
            pool_len(ent_pat(k,target))==64&&pool_len(ent_pat(k,target+1))==64)){
            unsigned pos=(lists.cur[k]&1u)*64+trk[k].seq_idx;
            target+=((pos+1)&127u)>=64;
        }
        int rc=stage_entry(k,target,LAUNCH_NOW,arranged?3:0,0);''')
shutil.copyfile(Path(__file__).with_name('stress.h'),trial/'stress.h')
change('../../trial/demo.c','#include "live.h"','#include "live.h"\n#include "stress.h"')
change('../../trial/demo.c',' if(argc==3&&!strcmp(argv[2],"dense"))',' if(argc==3&&!strcmp(argv[2],"stress")){stress_test();return 0;}\n if(argc==3&&!strcmp(argv[2],"dense"))')
