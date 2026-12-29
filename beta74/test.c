/* SPDX-License-Identifier: GPL-3.0-only */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static void key(unsigned bits){fm1_in.notes=bits;blocks(3);}
static unsigned long long energy(unsigned n){unsigned long long sum=0;while(n--){mix_block(out,CTL);for(unsigned j=0;j<CTL*2;j++)sum+=(int64_t)out[j]*out[j];}return sum;}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;
 go_home();track_select(0);assert(fg_mix_trim);
 for(unsigned k=0;k<6;k++)assert(trk[k].p[P_LEVEL]==112);
 assert(LEVEL_Q12[112]==4096&&LEVEL_Q12[104]==2584);
 const char *names[]={"ANALOG","DRUM","DRUM-X","FM6","LOFI","NOISE","OMNI","PHASE","SAMPLE","SLICE","TRIO","VOICE","WAVETABLE"};
 assert(NENG_SHOWN==NELEM(names));
 go_page(GR_BROWSE);browse_eng[0]=0;
 for(unsigned i=0;i<NENG_SHOWN;i++){turn(EN_K4,1);assert(browse_eng[0]==i+1);assert(!strcmp(ENGINES[eng_vis(i)]->name,names[i]));assert(eng_rank(eng_vis(i))==i);}
 for(unsigned i=NENG_SHOWN;i;i--){turn(EN_K4,-1);assert(browse_eng[0]==i-1);}
 puts("PASS engine browser K4 ALL plus 13 alphabetically sorted stable engine IDs, backwards too");
 go_home();ui.home_scope=1;track_t*t=&trk[0];t->p[P_PAN]=0;
 turn(EN_K4,-1);assert(t->p[P_PAN]==-64);turn(EN_K4,1);assert(t->p[P_PAN]==0);turn(EN_K4,1);assert(t->p[P_PAN]==63);turn(EN_K4,1);assert(t->p[P_PAN]==63);turn(EN_K4,-1);assert(t->p[P_PAN]==0);
 puts("PASS Home PAN L/C/R detents");
 t->p[P_PAN]=17;t->p[P_LEVEL]=93;assert(!project_save_as(0,"NEW MIX"));
 fg_mix_trim=0;t->p[P_LEVEL]=104;assert(!project_save_as(1,"OLD MIX"));
 bank_boot();project_load(0);frame();assert(fg_mix_trim&&trk[0].p[P_PAN]==17&&trk[0].p[P_LEVEL]==93);
 project_load(1);frame();assert(!fg_mix_trim&&trk[0].p[P_LEVEL]==104);
 puts("PASS new project -4 dB internal gain and old song gain flag and saved pan/level round-trip");
 project_new();transport_req=0;go_home();track_select(0);song.master_q12=4096;
 for(unsigned j=1;j<6;j++)trk[j].p[P_MUTE]=1;
 unsigned es[]={ENGI_SAMPLE,ENGI_FM6,ENGI_OMNI,0};
 unsigned ps[]={0,0,1,0};
 for(unsigned j=0;j<4;j++){
  assert(!set_engine_of(t,es[j]));apply_preset_to(t,ps[j]);t->p[P_AHOLD]=1;t->p[P_AMODE]=0;t->p[P_AORDER]=0;t->p[P_CHRD]=0;t->p[P_REV]=t->p[P_DLY]=t->p[P_CHOR]=0;t->p[P_SPRD]=0;t->p[P_MUTE]=0;
  blocks(500);key(1u<<7);key(0);unsigned age=vage;blocks(5000);unsigned long long e=energy(1000);
  printf("engine %s HOLD energy %llu vage %u -> %u\n",ENGINES[es[j]]->name,e,age,vage);assert(e>100000&&age==vage&&kb_ped[7]);
  key(1u<<7);key(0);assert(!kb_ped[7]);blocks(5000);
 }
 puts("PASS piano, FM6, OMNI harp and analog HOLD sustain without retrigger");
 // Verify no hard-right dry signal leaks into left, even when spread is enabled.
 t->p[P_AHOLD]=0;t->p[P_MUTE]=0;t->p[P_REV]=t->p[P_DLY]=t->p[P_CHOR]=0;t->p[P_SPRD]=100;
 for(int pos=-1;pos<=1;pos++){
  t->p[P_PAN]=pos<0?-64:pos>0?63:0;trk_note_on(t,60,100);unsigned long long l=0,r=0;
  for(unsigned i=0;i<300;i++){mix_block(out,CTL);for(unsigned k=0;k<CTL;k++){l+=(int64_t)mix_l[k]*mix_l[k];r+=(int64_t)mix_r[k]*mix_r[k];}}
  printf("pan %d dry L/R %llu/%llu\n",pos,l,r);if(pos<0)assert(l>0&&!r);else if(pos>0)assert(r>0&&!l);else assert(l>0&&r>0);
  trk_note_off(t,60);blocks(4000);
 }
 puts("PASS hard pan endpoints and centre (dry signal, even with stereo spread)");

 return 0;
}
