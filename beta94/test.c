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
 return 0;
}
