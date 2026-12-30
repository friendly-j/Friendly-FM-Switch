#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static void held(unsigned b,unsigned ms){btn_down(b);frame();frames(ms);btn_up(b);frame();}
int main(void){
 ui_power_on();frame();bank_boot();project_new();go_home();frame();
 unsigned count=0;
 for(unsigned i=0;i<NENG_SHOWN;i++){const engine_t*e=ENGINES[eng_vis(i)];if(i)assert(strcmp(ENGINES[eng_vis(i-1)]->name,e->name)<0);for(unsigned j=0;j<e->npresets;j++)count+=preset_available(e,j);}
 assert(!strcmp(ENG_MINI.name,"MINI-M")&&!strcmp(ENG_OMNI.name,"S-OMNI"));
 assert(preset_shown(ENGI_OMNI)==12&&count+UP_SLOTS<=BROWSE_CAP);
 printf("PASS %u active factory presets; stable OMNI IDs; engine order\n",count);
 for(unsigned j=0;j<NPAGES;j++)assert(strcmp(PAGES[j].title,"FX 3"));
 unsigned old=groove_advanced;held(B_LFO,1600);assert(groove_advanced!=old);
 held(B_HOME,900);assert(ui.menu);old=groove_advanced;held(B_LFO,1600);assert(ui.menu&&groove_advanced!=old);press(B_HOME);go_home();frame();
 old=groove_advanced;shift_lock(B_GLO);assert(ui.lock==LAYER_GLO);held(B_LFO,1600);assert(ui.lock==LAYER_GLO&&groove_advanced!=old);held(B_LFO,1600);assert(ui.lock==LAYER_GLO&&groove_advanced==old);press(B_HOME);go_home();frame();
 held(B_REC,1600);assert(ui.lock==LAYER_REC&&rec_grid_page);assert(!song.rec);
 turn(EN_K1,1);assert(rec_prefs_for(song.sel)&15);turn(EN_K3,1);assert(fg_rec_start==FG_REC_INSTANT);
 press(B_REC);assert(!ui.lock);puts("PASS long REC settings without arming, LFO mode switches in MENU");
 track_t*t=TSEL;assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,3);
 t->p[P_AMODE]=1;t->p[P_ARATE]=10;t->p[P_ASWING]=0;t->p[P_APROB]=100;t->p[P_AOCT]=3;
 t->nheld=1;t->held[0]=60;t->arp_idx=0;t->arp_pos=0;
 unsigned duration=div_samples(3)/2, total=0;
 for(unsigned i=0;i<12000;i++){arp_step(t,CTL,CTL);total+=CTL;}
 assert(t->arp_idx==total/duration && t->arp_pos==total%duration);
 puts("PASS ARP 1/64 preserves fractional clock through 12000 blocks");
 t->p[P_ARATE]=11;t->arp_idx=t->arp_pos=0;duration=div_samples(3)/4;total=0;
 for(unsigned i=0;i<12000;i++){arp_step(t,CTL,CTL);total+=CTL;}
 assert(t->arp_idx==total/duration&&t->arp_pos==total%duration);
 fg_arp_sync[0]=1;assert(!project_save_as(0,"SYNC"));fg_arp_sync[0]=0;bank_boot();project_load(0);frame();assert(fg_arp_sync[0]&&TSEL->p[P_ARATE]==11);
 puts("PASS ARP 1/128 remainder and sync settings persistence");
 // All five decoded sustain zones stay active through two seconds and release.
 project_new();go_home();track_select(0);t=TSEL;
 assert(!set_engine_of(t,ENGI_SAMPLE));apply_preset_to(t,ENG_SAMPLE.preset_first);t->p[P_AMODE]=0;t->p[P_AHOLD]=1;
 int32_t out[CTL*2];
 for(unsigned zone=0;zone<5;zone++){
  unsigned note=36+zone*12;fg_hold_track=0;fg_hold_notes[note>>5]|=1u<<(note&31u);
  voice_t v={0};v.note=note;v.gate=1;v.active=1;sample_note_on(t,&v);
  assert(v.s[4]==zone);
  for(unsigned i=0;i<12000;i++)sample_next(&FG_PIANO_HOLD[zone],&v,1);
  assert(v.ph[0]>=FG_PIANO_HOLD[zone].ls&&v.ph[0]<=FG_PIANO_HOLD[zone].le);
  fg_hold_notes[note>>5]=0;
 }
 puts("PASS all five longer piano sustain loops decode repeatedly");
 return 0;
}
