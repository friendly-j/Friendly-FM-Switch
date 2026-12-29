/* SPDX-License-Identifier: GPL-3.0-only */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static void key(unsigned b){fm1_in.notes=b;blocks(3);}
static unsigned fg_test_gates(track_t*t){unsigned n=0;for(unsigned v=0;v<NVOICE;v++)n+=t->v[v].gate!=0;return n;}
static unsigned long long energy(unsigned n){unsigned long long e=0;while(n--){mix_block(out,CTL);for(unsigned j=0;j<2*CTL;j++)e+=(int64_t)out[j]*out[j];}return e;}
static void lr(track_t*t,unsigned note,unsigned long long *l,unsigned long long *r){
 trk_note_on(t,note,100);*l=*r=0;
 for(unsigned j=0;j<250;j++){mix_block(out,CTL);for(unsigned k=0;k<CTL;k++){*l+=(int64_t)mix_l[k]*mix_l[k];*r+=(int64_t)mix_r[k]*mix_r[k];}}
 trk_note_off(t,note);blocks(5000);
}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;
 go_home();track_select(0);track_t*t=&trk[0];assert(fg_mix_trim);
 for(unsigned k=0;k<6;k++)assert(trk[k].p[P_LEVEL]==112&&trk[k].p[P_PAN]==FG_PAN_CENTER);
 assert(NENG_SHOWN==14);
 for(unsigned i=1;i<NENG_SHOWN;i++)assert(strcmp(ENGINES[eng_vis(i-1)]->name,ENGINES[eng_vis(i)]->name)<0);
 ui.home_scope=1;
 int pan[]={-64,FG_PAN_CENTER,63,FG_PAN_KEY,FG_PAN_RAND,FG_PAN_ALT};
 const char*label[]={"L","C","R","S","?","L/R"};
 turn(EN_K4,-1);
 for(unsigned i=0;i<6;i++){assert(t->p[P_PAN]==pan[i]);char val[12];const char*u;param_format(&TP[P_PAN],t->p[P_PAN],val,&u);if(i==1||i>=3)assert(!strcmp(val,label[i]));if(i<5)turn(EN_K4,1);}
 turn(EN_K4,1);assert(t->p[P_PAN]==FG_PAN_ALT);
 for(int i=4;i>=0;i--){turn(EN_K4,-1);assert(t->p[P_PAN]==pan[i]);}
 puts("PASS six Home PAN detents in both directions, alphabetic engines, default 0dB/C and trim");
 for(unsigned k=0;k<6;k++){trk[k].p[P_PAN]=pan[k];trk[k].p[P_AORDER]=k%4;}
 assert(!project_save_as(0,"PAN MODES"));bank_boot();project_load(0);frame();
 for(unsigned k=0;k<6;k++)assert(trk[k].p[P_PAN]==pan[k]&&trk[k].p[P_AORDER]==k%4);
 assert(fg_mix_trim);puts("PASS all pan and key modes persisted in unchanged project layout");
 fg_mix_trim=0;t->p[P_PAN]=0;t->p[P_LEVEL]=104;t->p[P_SPRD]=76;
 assert(!project_save_as(1,"LEGACY MIX"));bank_boot();project_load(1);frame();
 assert(!fg_mix_trim&&t->p[P_PAN]==0&&t->p[P_LEVEL]==104&&t->p[P_SPRD]==76);
 puts("PASS legacy numeric centre, existing spread and gain preserved");

 project_new();transport_req=0;go_home();track_select(0);song.master_q12=4096;
 for(unsigned k=1;k<6;k++)trk[k].p[P_MUTE]=1;
 assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,0);t->p[P_MUTE]=0;
 t->p[P_CHRD]=0;t->p[P_REV]=t->p[P_DLY]=t->p[P_CHOR]=0;t->p[P_SPRD]=90;t->p[P_AORDER]=0;t->p[P_AHOLD]=0;t->p[P_AMODE]=0;
 unsigned long long l,r;blocks(400);
 t->p[P_PAN]=-64;lr(t,48,&l,&r);assert(l>0&&!r);
 t->p[P_PAN]=FG_PAN_CENTER;lr(t,48,&l,&r);assert(l>0&&l==r);
 t->p[P_PAN]=63;lr(t,48,&l,&r);assert(r>0&&!l);
 t->p[P_PAN]=FG_PAN_KEY;lr(t,48,&l,&r);printf("S low %llu %llu\n",l,r);assert(l>r&&r>0);
 lr(t,60,&l,&r);assert(l==r&&l>0);
 lr(t,72,&l,&r);printf("S high %llu %llu\n",l,r);assert(r>l&&l>0);
 t->p[P_PAN]=FG_PAN_ALT;lr(t,60,&l,&r);assert(l!=r&&l&&r);int left=l>r;
 lr(t,60,&l,&r);assert(l&&r&&left!=(l>r));
 t->p[P_PAN]=FG_PAN_RAND;int a=0,b=0;for(unsigned i=0;i<20;i++){lr(t,60,&l,&r);a+=l>r;b+=r>l;}
 assert(a&&b);puts("PASS real dry stereo signal: L/C/R, pitch pan, alternating and random");
 // SUS and SUSAL are always latched, bypassing ARP even when its MODE is UP.
 t->p[P_PAN]=FG_PAN_CENTER;t->p[P_AORDER]=0;t->p[P_AHOLD]=0;t->p[P_AMODE]=1;
 go_page(GR_ARP2);turn(EN_K4,1);assert(t->p[P_AORDER]==1);turn(EN_K4,1);assert(t->p[P_AORDER]==2);
 go_home();blocks(10);
 key(1u<<7);key(0);assert(kb_ped[7]&&fg_test_gates(t)==1&&t->nheld==0&&(key_leds(0)&(1u<<7)));
 unsigned age=vage;blocks(4000);assert(energy(1000)>100000&&vage==age);
 key(1u<<11);key(0);assert(!kb_ped[7]&&kb_ped[11]&&fg_test_gates(t)==1);
 key(1u<<11);key(0);assert(!kb_ped[11]&&!fg_test_gates(t));
 t->p[P_AORDER]=3;blocks(5);
 for(unsigned i=0;i<9;i++){key(1u<<i);key(0);}
 unsigned held=0;for(unsigned i=0;i<KB_N;i++)held+=kb_ped[i]!=0;
 assert(held==8&&!kb_ped[8]&&!t->nheld);
 key(1u);key(0);assert(!kb_ped[0]);
 key(1u<<8);key(0);assert(kb_ped[8]);
 t->p[P_AORDER]=0;blocks(10);assert(!fg_test_gates(t));for(unsigned i=0;i<KB_N;i++)assert(!kb_ped[i]);
 puts("PASS SUS toggle/replace, SUSAL eight-key cap, LEDs and ARP override, releases on mode change");
 // Pitched engines that previously died naturally sustain audibly in SUS.
 unsigned es[]={ENGI_SAMPLE,ENGI_FM6,ENGI_OMNI,0},ps[]={0,0,1,0};
 for(unsigned i=0;i<4;i++){
  assert(!set_engine_of(t,es[i]));apply_preset_to(t,ps[i]);t->p[P_AORDER]=2;t->p[P_AHOLD]=0;t->p[P_AMODE]=1;t->p[P_CHRD]=0;t->p[P_MUTE]=0;
  t->p[P_REV]=t->p[P_DLY]=t->p[P_CHOR]=0;blocks(500);key(1u<<7);key(0);age=vage;
  blocks(5000);assert(energy(1000)>100000&&vage==age&&kb_ped[7]);
  key(1u<<7);key(0);assert(!kb_ped[7]);blocks(5000);
 }
 puts("PASS SUS continuous piano/FM6/OMNI harp/analog without retrigger");
 return 0;
}
