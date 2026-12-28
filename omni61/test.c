/* SPDX-License-Identifier: GPL-3.0-only */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static unsigned measure(unsigned blocks,unsigned *clips){
 int32_t out[CTL*2];unsigned peak=0;
 for(unsigned b=0;b<blocks;b++){
  mix_block(out,CTL);if(!(b%16))frame();
  for(unsigned j=0;j<CTL*2;j++){
   unsigned a=out[j]<0?-out[j]:out[j];if(a>peak)peak=a;if(a>=32767)(*clips)++;
  }
 }return peak;
}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 assert(WT_NBANKS==7&&ENG_WAVETABLE.npresets==9);
 static const char *const old[]={"WT MORPH PAD","WT DIGI BASS","WT SILK LEAD","WT BELL PICK","WT VOX PAD","WT INIT"};
 for(unsigned i=0;i<6;i++)assert(!strcmp(WT_PRESETS[i].name,old[i]));
 for(unsigned n=0;n<4;n++){
  assert(!memcmp(WT_FRAMES[5][0],WT_FRAMES[5][n],sizeof WT_FRAMES[5][n]));
  if(n)assert(memcmp(WT_FRAMES[6][n-1],WT_FRAMES[6][n],sizeof WT_FRAMES[6][n]));
 }
 // All factory preset browser entries including the new ones, alphabetical in existing engine.
 track_select(0);ui.preset_lists[0]=1;browse_eng[0]=0;
 unsigned total,found=0; preset_pos(&total);assert(total==270);
 browse_eng[0]=1+eng_rank(ENGI_WAVETABLE);preset_pos(&total);assert(total==9);
 for(unsigned i=0;i<total;i++){unsigned p;assert(preset_at(i,&p)==ENGI_WAVETABLE);if(p>=6)found|=1u<<(p-6);}
 assert(found==7);
 for(unsigned i=0;i<3;i++){
  unsigned tag=i?PT_PLUCK:PT_KEYS;assert(WT_PRESETS[i+6].tag==tag);
 }
 puts("PASS all 3 new presets visible, category tags correct, previous wavetable IDs stable");
 // Sound, polyphony, range and tails; master at full. No effect sends on new presets.
 song.master_q12=4096;
 for(unsigned k=0;k<6;k++)trk[k].p[P_MUTE]=1;
 for(unsigned i=0;i<3;i++){
  track_t*t=&trk[0];assert(!set_engine_of(t,ENGI_WAVETABLE));apply_preset_to(t,6+i);t->p[P_MUTE]=0;
  for(unsigned j=0;j<4;j++)assert(!t->p[P_DIST+j]);
  unsigned clips=0;measure(100,&clips);
  for(unsigned j=0;j<3;j++)trk_note_on(t,55+((unsigned[]){0,4,7})[j],93);
  unsigned peak=measure(300,&clips);assert(peak>100&&clips==0);
  for(unsigned j=0;j<3;j++)trk_note_off(t,55+((unsigned[]){0,4,7})[j]);
  unsigned tail=measure(120,&clips);assert(tail>0&&clips==0);
  measure(12000,&clips);assert(!clips);
  for(unsigned note=36;note<=96;note+=12){trk_note_on(t,note,88);assert(measure(80,&clips)>20);trk_note_off(t,note);measure(200,&clips);}
  printf("PASS %s polyphony, dry sound, note range, release, peak %u and tail %u\n",WT_PRESETS[6+i].name,peak,tail);
  t->p[P_MUTE]=1;measure(100,&clips);
 }
 // New presets on all six tracks, saved and recalled with their bank IDs intact.
 project_new();transport_req=0;
 for(unsigned k=0;k<6;k++){
  track_t*t=&trk[k];assert(!set_engine_of(t,ENGI_WAVETABLE));apply_preset_to(t,6+k%3);t->p[P_MUTE]=0;
  t->step[0]=(step_t){{(uint8_t)(60+k)},1,ST_NOTE,0,80};
 }
 assert(!project_save_as(0,"OMNI CHECK"));bank_boot();project_load(0);frame();
 for(unsigned k=0;k<6;k++)assert(trk[k].eng_req==ENGI_WAVETABLE&&trk[k].preset==6+k%3&&trk[k].p[P_E0]==(k%3?6:5)&&trk[k].step[0].note[0]==60+k);
 unsigned clips=0;measure(100,&clips);for(unsigned k=0;k<6;k++)trk_note_on(&trk[k],60+k,70);
 assert(measure(250,&clips)>100&&!clips);
 for(unsigned k=0;k<6;k++)trk_note_off(&trk[k],60+k);
 puts("PASS six simultaneous Omni tracks, save and reload, no clipping");
 return 0;
}
