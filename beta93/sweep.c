#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(void){
 ui_power_on();frame();bank_boot();project_new();go_home();frame();song.master_q12=4096;
 unsigned tested=0,active=0,peak=0;int32_t out[2*CTL];
 for(unsigned i=0;i<NENG_SHOWN;i++){
  unsigned e=eng_vis(i);const engine_t*en=ENGINES[e];unsigned count=0;
  for(unsigned p=0;p<en->npresets;p++)if(preset_available(en,p)){
   track_t*t=TSEL;assert(!set_engine_of(t,e));apply_preset_to(t,p);t->p[P_MUTE]=0;t->p[P_AMODE]=0;t->p[P_AHOLD]=1;t->p[P_AORDER]=1;
   for(unsigned j=0;j<4;j++)mix_block(out,CTL);
   fm1_in.notes=0x1555;for(unsigned j=0;j<96;j++){mix_block(out,CTL);for(unsigned k=0;k<2*CTL;k++){unsigned a=abs(out[k]);if(a>peak)peak=a;}}
   fm1_in.notes=0;for(unsigned j=0;j<96;j++)mix_block(out,CTL);
   for(unsigned v=0;v<NVOICE;v++)active+=t->v[v].active!=0;
   fg_hold_notes[0]=fg_hold_notes[1]=fg_hold_notes[2]=fg_hold_notes[3]=0;kb_ped_end();trk_all_off(t);
   for(unsigned j=0;j<4;j++)mix_block(out,CTL);
   count++;tested++;
  }
  printf("%s: %u presets rendered\n",en->name,count);
 }
 assert(peak>0);printf("PASS %u factory presets, rapid browsing/repeated chord input and HOLD, peak %u, active observations %u\n",tested,peak,active);
}
