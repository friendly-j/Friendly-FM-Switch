/* SPDX-License-Identifier: GPL-3.0-only */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();track_select(0);
 assert(NENG_SHOWN==14 && ENG_MINI.npresets==16 && preset_shown(ENGI_SAMPLE)==1);
 for(unsigned n=1;n<NENG_SHOWN;n++)assert(strcmp(ENGINES[eng_vis(n-1)]->name,ENGINES[eng_vis(n)]->name)<0);
 track_t*t=&trk[0];song.master_q12=4096;
 for(unsigned k=1;k<6;k++)trk[k].p[P_MUTE]=1;
 for(unsigned i=0;i<16;i++){
  assert(!set_engine_of(t,ENGI_MINI));apply_preset_to(t,i);assert(t->p[P_E7]==i);t->p[P_MUTE]=0;
  t->p[P_DIST]=t->p[P_CHOR]=t->p[P_DLY]=t->p[P_REV]=0;t->p[P_AMODE]=0;t->p[P_AHOLD]=0;t->p[P_AORDER]=0;t->p[P_CHRD]=0;
  blocks(300);trk_note_on(t,60,100);unsigned peak=0;unsigned long long en=0;
  for(unsigned j=0;j<4000;j++){mix_block(out,CTL);for(unsigned k=0;k<2*CTL;k++){unsigned a=abs(out[k]);if(a>peak)peak=a;en+=(int64_t)out[k]*out[k];}}
  printf("%02u %-12s peak=%u energy=%llu\n",i,ENG_MINI.presets[i].name,peak,en);assert(peak>20&&peak<=32767);
  trk_note_off(t,60);blocks(4000);
  assert(favorite_set(ENGI_MINI,i,1)&&favorite_has(ENGI_MINI,i));
 }
 assert(!favorite_has(ENGI_OMNI,0));assert(favorite_set(ENGI_OMNI,0,1));assert(favorite_has(ENGI_MINI,0));
 for(unsigned k=0;k<6;k++){track_t*v=&trk[k];assert(!set_engine_of(v,ENGI_MINI));apply_preset_to(v,k+10);v->p[P_MUTE]=0;v->p[P_E0]=k*20;}
 assert(!project_save_as(0,"MINI"));bank_boot();project_load(0);frame();
 for(unsigned k=0;k<6;k++)assert(trk[k].eng_req==ENGI_MINI&&trk[k].p[P_E7]==k+10&&trk[k].p[P_E0]==k*20);
 puts("PASS all sixteen factory sounds, 14 engines, SAMPLE prune, favourites isolation and six-track project roundtrip");
 return 0;
}
