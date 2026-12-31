#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(void){
 ui_power_on();frame();bank_boot();project_new();go_home();frame();
 assert(!set_engine_of(TSEL,ENGI_OMNI));unsigned bass=0;while(bass<ENG_OMNI.npresets&&strcmp(preset_get(&ENG_OMNI,bass)->name,"OMNI BASS"))bass++;assert(bass<ENG_OMNI.npresets);apply_preset_to(TSEL,bass);
 assert(preset_get(ENGINES[ENGI_OMNI],bass)->tag==PT_BASS);
 TSEL->p[P_REV]=42;rack_knob[0][0]=22;
 int rc=up_store(0,"J BASS");assert(rc==0||rc==3);
 assert(up_category(0)==PT_BASS&&up_bank[0].fx[0].origin==255);
 assert(custom_slot(ENGI_OMNI,bass)==UP_SLOTS);
 ui.preset_lists[0]=CAT_EDITS+1;assert(preset_in_list(NENGINES,0)&&!preset_in_list(ENGI_OMNI,bass));
 ui.preset_lists[0]=PT_BASS+2;assert(preset_in_list(NENGINES,0)&&preset_in_list(ENGI_OMNI,bass));
 rc=up_set_category(0,PT_KEYS);assert(rc==0||rc==3);
 assert(!preset_in_list(NENGINES,0));ui.preset_lists[0]=PT_KEYS+2;assert(preset_in_list(NENGINES,0));
 assert(!up_load(0)&&TSEL->p[P_REV]==42&&rack_knob[0][0]==22);
 ui.preset_lists[0]=2;cat_turn(1,0);assert(list_mode()==CAT_EDITS);cat_turn(1,0);assert(list_mode()==2);
 puts("PASS categories, named copy, factory unchanged, FX recall, reclassification");
 for(unsigned i=0;i<8;i++){menu_put(MI_USB,i);assert(menu_get(MI_USB)==i);assert(fx_usb_fixed==(i!=0));}
 menu_put(MI_USB,5);sks_t state={0};settings_export(&state);assert(state.room[3]==0xD5);
 puts("PASS all eight USB level options and persistent metadata");
 char label[16];fg_project_label(label);assert(!strcmp(label,"NEW"));
 assert(!project_save_as(0,"TEST SONG"));fg_project_label(label);assert(!strcmp(label,"A TEST SONG"));
 assert(!project_changed());TSEL->p[P_REV]=TSEL->p[P_REV]+1;assert(project_changed());
 assert(project_save_as(3,"BAD"));assert(fg_project_status()==3);
 project_new();assert(fg_save_status==0);puts("PASS project label, save, dirty and failure status");
 pf.busy=0;pf.act=0;perf_held=perf_latched=perf_cut=0;perf_solo=1;perf_k[0]=perf_k[1]=perf_k[2]=0;perf_kill=0;
 assert(!perf_begin(CTL));assert((pf.mute&63)==62);
 int32_t b[CTL];for(unsigned i=0;i<CTL;i++)b[i]=10000;pf.mg[1]=32768;
 perf_mute(1,b,CTL);assert(b[CTL-1]<b[0]&&b[CTL-1]>0);
 perf_solo=0;assert(!perf_begin(CTL));assert(!pf.mute);
 puts("PASS solo bypass, smooth ramp, mute cleared on release");
    project_new();go_home();track_select(0);frame();
    track_t*t2=TSEL;assert(!set_engine_of(t2,ENGI_OMNI));
    for(unsigned k=0;k<UP_SLOTS;k++){
        apply_preset_to(t2,ENG_OMNI.preset_first);
        char name[13];snprintf(name,sizeof name,"EDIT %02u",k+1);
        t2->p[P_REV]=k;int rc=up_store(k,name);assert(rc==0||rc==3);
    }
    for(unsigned k=0;k<UP_SLOTS;k++){
        char name[13],expected[13];snprintf(expected,sizeof expected,"EDIT %02u",k+1);
        up_name(k,name);assert(!strcmp(name,expected));assert(!up_load(k));assert(t2->p[P_REV]==k);
    }
    puts("PASS all 32 user slots independently stored and recalled");
    project_new();go_home();track_select(0);frame();t2=TSEL;
    undo_clear();t2->p[P_SLEN]=64;t2->step[0].n=1;t2->step[0].time=ST_NOTE;t2->step[0].vel=80;t2->step[0].note[0]=48;
    for(unsigned i=0;i<UNDO_N;i++){tl_undo_take(t2,"TEST");t2->step[0].note[0]++;}
    assert(undo_n==UNDO_N);
    for(unsigned i=0;i<UNDO_N;i++){undo_step(0);assert(t2->step[0].note[0]==48+UNDO_N-i-1);}
    for(unsigned i=0;i<UNDO_N;i++){undo_step(1);assert(t2->step[0].note[0]==49+i);}
    puts("PASS all six undo and redo levels");
    for(unsigned k=0;k<NTRK;k++){trk[k].p[P_FOLLOW]=0;trk_all_off(&trk[k]);}
    trk[0].p[P_FOLLOW]=6;trk[6].p[P_FOLLOW]=2;trk[7].p[P_FOLLOW]=1;
    unsigned ord=fol_order(), seen=0;assert((ord&15)==5);
    for(unsigned k=0;k<NPART;k++,ord>>=4){unsigned i=ord&15;assert(i<NPART);seen|=1u<<i;}
    assert(seen==63);assert(sizeof sq/sizeof sq[0]==NPART);
    for(unsigned k=NPART;k<NTRK;k++){strum_drop(&trk[k],60);trk_note_off(&trk[k],60);trk_all_off(&trk[k]);}
    seq_go();strum_tick(CTL);strum_flush();seq_stop();
    puts("PASS six playable-track ordering and legacy-track cleanup under sanitizer");
    return 0;
}
