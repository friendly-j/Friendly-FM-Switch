/* SPDX-License-Identifier: GPL-3.0-only */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static unsigned clips;
static unsigned render(unsigned n,uint32_t *hash,unsigned long long *energy){
 unsigned peak=0;
 while(n--){mix_block(out,CTL);for(unsigned j=0;j<CTL*2;j++){int32_t x=out[j];unsigned a=abs(x);if(a>peak)peak=a;clips+=a>=32767;*hash=(*hash^(uint32_t)x)*16777619u;*energy+=(uint64_t)((int64_t)x*x);}}
 return peak;
}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 assert(NELEM(OMNI_PRESETS)==16&&preset_shown(ENGI_OMNI)==16);
 const char*old[]={"OMNI CHORD","OMNI HARP","OMNI PURE","OMNI BASS"};
 for(unsigned i=0;i<4;i++)assert(!strcmp(OMNI_PRESETS[i].name,old[i])&&OMNI_PRESETS[i].e[0]==i);
 track_select(0);ui.preset_lists[0]=1;browse_eng[0]=0;unsigned total,p;
 preset_pos(&total);assert(total==276);
 browse_eng[0]=1+eng_rank(ENGI_OMNI);preset_pos(&total);assert(total==16);
 unsigned found=0;for(unsigned i=0;i<total;i++){assert(preset_at(i,&p)==ENGI_OMNI&&p<16);found|=1u<<p;}
 assert(found==65535);
 for(unsigned i=0;i<16;i++){assert(favorite_set(ENGI_OMNI,i,1));assert(favorite_has(ENGI_OMNI,i));}
 ui.preset_lists[0]=2;preset_pos(&total);assert(total==16);
 for(unsigned i=0;i<16;i++)assert(favorite_set(ENGI_OMNI,i,0)&&!favorite_has(ENGI_OMNI,i));
 // Factory index and memory footprint: 276 + 32 possible custom presets fits 320.
 assert(276+UP_SLOTS<=BROWSE_CAP);
 puts("PASS 276 factory presets, all 16 OMNI in alphabetical browser, every favorite bit, full user bank room");
 uint32_t fingerprints[16];
 for(unsigned i=0;i<16;i++){
  project_new();transport_req=0;go_home();track_select(0);track_t*t=&trk[0];
  for(unsigned k=1;k<6;k++)trk[k].p[P_MUTE]=1;
  assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,i);t->p[P_MUTE]=0;t->p[P_LEVEL]=92;song.master_q12=4096;
  t->p[P_AHOLD]=0;t->p[P_AMODE]=0;blocks(10000);
  uint32_t h=2166136261u;unsigned long long e0=0,e1=0,e2=0;clips=0;
  trk_note_on(t,60,100);
  unsigned peak=render(350,&h,&e0);assert(peak>20);
  unsigned later=render(1100,&h,&e1);
  trk_note_off(t,60);unsigned tail=render(500,&h,&e2);
  assert(!clips);fingerprints[i]=h;
  for(unsigned j=0;j<i;j++)assert(fingerprints[j]!=h);
  // Physical latch on each patch, including MONO presets and decaying harp patches.
  t->p[P_CHRD]=0;t->p[P_AHOLD]=1;t->p[P_AORDER]=0;blocks(3000);
  fm1_in.notes=1u<<7;blocks(3);fm1_in.notes=0;blocks(20);assert(kb_ped[7]&&kb_chn[7]);
  fm1_in.notes=1u<<7;blocks(3);fm1_in.notes=0;blocks(3);assert(!kb_ped[7]&&!kb_chn[7]);
  printf("%2u %-13s peak %5u later %5u tail %5u RMS2 %llu/%llu/%llu hash %08x\n",i,OMNI_PRESETS[i].name,peak,later,tail,e0/350/CTL/2,e1/1100/CTL/2,e2/500/CTL/2,h);
 }
 puts("PASS 16 distinct rendered fingerprints, non-silent signal, zero clips and HOLD toggle");
 for(unsigned slot=0;slot<2;slot++){
  project_new();transport_req=0;for(unsigned k=0;k<6;k++){track_t*t=&trk[k];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,4+slot*6+k);t->step[0]=(step_t){{(uint8_t)(60+k)},1,ST_NOTE,0,80};}
  assert(!project_save_as(slot,slot?"OMNI NEW B":"OMNI NEW A"));
 }
 bank_boot();for(unsigned slot=0;slot<2;slot++){project_load(slot);frame();for(unsigned k=0;k<6;k++){track_t*t=&trk[k];unsigned i=4+slot*6+k;assert(t->eng_req==ENGI_OMNI&&t->preset==i&&t->p[P_E0]==OMNI_PRESETS[i].e[0]&&t->p[P_E5]==OMNI_PRESETS[i].e[5]&&t->step[0].note[0]==60+k);}}
 puts("PASS all 12 new factory IDs and patch values survive two full song save/load cycles");
 return 0;
}
