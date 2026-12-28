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
  for(unsigned j=0;j<CTL*2;j++){unsigned a=out[j]<0?-out[j]:out[j];if(a>peak)peak=a;if(a>=32767)(*clips)++;}
 }return peak;
}
static unsigned om_gates(track_t*t){unsigned n=0;for(unsigned i=0;i<NVOICE;i++)n+=t->v[i].gate!=0;return n;}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 assert(NENGINES==17&&ENGINES[ENGI_OMNI]==&ENG_OMNI&&SMP_STUDIO_COUNT==0&&sizeof SMP_DATA==47236&&NELEM(SMP_ZONES)==11);
 assert(eng_pickable(ENGI_OMNI)&&eng_vis(eng_rank(ENGI_OMNI))==ENGI_OMNI);
 assert(preset_orig(&ENG_DRUM,13)==0&&preset_orig(&ENG_DRUM,28)==0&&preset_orig(&ENG_DRUM,14)==14);
 assert(preset_get(&ENG_DRUM,13)==&DRUM_PRESETS[0]&&preset_get(&ENG_DRUM,28)==&DRUM_PRESETS[0]);
 assert(param_fit(&ENG_DRUM.edit[0],DK_STUDIO_DRY)==DK_STD);
 fg_room_slots=1;assert(drum_kit_plays(DK_USR1)==DK_STD);fg_room_slots=0;assert(drum_kit_plays(DK_USR1)==DK_USR1);
 assert(!strcmp(preset_get(&ENG_DRUM,14)->name,"VA DISCO TIG"));
 assert(preset_shown(ENGI_WAVETABLE)==6&&preset_shown(ENGI_OMNI)==4);
 track_select(0);ui.preset_lists[0]=1;browse_eng[0]=0;
 unsigned total,found=0;preset_pos(&total);printf("browser %u\n",total);assert(total==264);
 browse_eng[0]=1+eng_rank(ENGI_OMNI);preset_pos(&total);assert(total==4);
 for(unsigned i=0;i<total;i++){unsigned p;assert(preset_at(i,&p)==ENGI_OMNI);found|=1u<<p;}
 assert(found==15);
 assert(favorite_set(ENGI_OMNI,1,1)&&favorite_has(ENGI_OMNI,1)&&!favorite_has(ENGI_OMNI,0));
 puts("PASS built-in acoustic samples removed, legacy drums fall back, OMNI browser and favorites");
 song.master_q12=4096;
 for(unsigned k=0;k<6;k++)trk[k].p[P_MUTE]=1;
 for(unsigned i=0;i<4;i++){
  track_t*t=&trk[0];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,i);t->p[P_MUTE]=0;
  for(unsigned j=0;j<4;j++)t->p[P_DIST+j]=0;
  unsigned clips=0;measure(100,&clips);
  for(unsigned j=0;j<3;j++)trk_note_on(t,55+((unsigned[]){0,4,7})[j],93);
  unsigned peak=measure(300,&clips);assert(peak>100&&clips==0);
  for(unsigned j=0;j<3;j++)trk_note_off(t,55+((unsigned[]){0,4,7})[j]);
  unsigned tail=measure(120,&clips);assert(tail>0&&clips==0);
  measure(6000,&clips);assert(!clips);
  for(unsigned j=0;j<NVOICE;j++)assert(!t->v[j].active);
  for(unsigned note=36;note<=96;note+=12){trk_note_on(t,note,88);assert(measure(80,&clips)>20);trk_note_off(t,note);measure(200,&clips);}
  printf("PASS %s dry polyphony, range, release, peak %u tail %u\n",OMNI_PRESETS[i].name,peak,tail);
  t->p[P_MUTE]=1;measure(100,&clips);
 }
 project_new();transport_req=0;
 for(unsigned k=0;k<6;k++){
  track_t*t=&trk[k];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,k%4);t->p[P_MUTE]=0;
  t->step[0]=(step_t){{(uint8_t)(60+k)},1,ST_NOTE,0,80};
 }
 assert(!project_save_as(0,"OMNI CHECK"));bank_boot();project_load(0);frame();
 for(unsigned k=0;k<6;k++)assert(trk[k].eng_req==ENGI_OMNI&&trk[k].preset==k%4&&trk[k].p[P_E0]==k%4&&trk[k].step[0].note[0]==60+k);
 unsigned clips=0;measure(100,&clips);for(unsigned k=0;k<6;k++)trk_note_on(&trk[k],60+k,70);
 assert(measure(250,&clips)>100&&!clips);
 for(unsigned k=0;k<6;k++)trk_note_off(&trk[k],60+k);
 puts("PASS six simultaneous Omni tracks, save and reload, no clipping");
 // Exercise actual inherited physical key bookkeeping, not sequencer steps.
 track_select(0);track_t*t=&trk[0];t->p[P_AMODE]=0;t->p[P_AHOLD]=1;
 measure(5000,&clips);
 unsigned key=7;kb_trk[key]=0;kb_note[key]=60;key_on(key,t);
 measure(40,&clips);assert(om_gates(t)>0);kb_up(key);measure(200,&clips);assert(kb_ped[key]&&om_gates(t)>0);
 t->p[P_AHOLD]=0;measure(200,&clips);assert(!kb_ped[key]&&!om_gates(t));
 puts("PASS keyboard HOLD with ARP OFF, held chord released when HOLD disabled");
 return 0;
}
