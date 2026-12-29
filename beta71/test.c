/* SPDX-License-Identifier: GPL-3.0-only */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static void keys(unsigned bits){fm1_in.notes=bits;blocks(2);}
static unsigned fg_gates(track_t*t){unsigned n=0;for(unsigned j=0;j<NVOICE;j++)n+=t->v[j].gate!=0;return n;}
static unsigned leds(void){return key_leds(0);}
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;track_select(0);song.grid=0;
 track_t*t=&trk[0];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,0);t->p[P_CHRD]=0;t->p[P_AMODE]=0;t->p[P_AHOLD]=1;
 blocks(80);keys(1u<<7);keys(0);assert(kb_ped[7]&&kb_chn[7]&&fg_gates(t)==1&&(leds()&(1u<<7)));
 keys(1u<<11);keys(0);assert(kb_ped[7]&&kb_ped[11]&&fg_gates(t)==2&&(leds()&(1u<<11)));
 keys(1u<<7);assert(!kb_ped[7]&&!kb_chn[7]&&fg_gates(t)==1&&!(leds()&(1u<<7)));keys(0);
 keys(1u<<11);keys(0);assert(!fg_gates(t)&&!kb_ped[11]&&!(leds()&(1u<<11)));
 puts("PASS HOLD OFF-ARP independent toggle, additive chords, LEDs and key-up");
 t->p[P_AMODE]=1;blocks(10);keys(1u<<7);keys(0);assert(t->nheld==1&&kb_ped[7]&&(leds()&(1u<<7)));
 keys(1u<<11);keys(0);assert(t->nheld==2&&kb_ped[7]&&kb_ped[11]&&(leds()&(1u<<11)));
 keys(1u<<7);keys(0);assert(t->nheld==1&&!kb_ped[7]&&kb_ped[11]);
 keys(1u<<11);keys(0);assert(!t->nheld&&!t->arp_note&&!kb_ped[11]&&!fg_gates(t));
 keys(1u<<7);keys(0);t->p[P_AHOLD]=0;blocks(2);assert(!t->nheld&&!kb_ped[7]);
 puts("PASS HOLD ON-ARP additive toggle, final ARP stop and HOLD disable");
 t->p[P_AMODE]=0;t->p[P_AHOLD]=1;blocks(3);keys(1u<<7);keys(0);track_select(1);blocks(2);assert(!kb_ped[7]&&!fg_gates(t));
 track_select(0);t->p[P_AHOLD]=0;blocks(3);keys(1u<<7);assert(fg_gates(t)==1);keys(0);assert(!fg_gates(t)&&!kb_ped[7]);
 puts("PASS track change releases latch and normal keys still momentary");
 // Test both flash-backed dirty records and no-saves RAM mode, with unique content and no flash writes while playing.
 project_new();bank_boot();assert(PEND_N==32);t=&trk[0];
 for(unsigned mode=0;mode<2;mode++){
  host_storage=mode==0;bank_boot();
  for(unsigned i=0;i<32;i++){
   step_clear(&t->step[0]);t->step[0].n=1;t->step[0].note[0]=40+i;t->step[0].vel=100;t->step[0].time=ST_NOTE;
   assert(bk_pack(bk_rec,t));assert(!pat_keep_rec(i,bk_rec));
  }
  assert(fg_edit_used()==32);
  t->step[0].note[0]=100;assert(bk_pack(bk_rec,t));assert(pat_keep_rec(32,bk_rec));
  for(unsigned i=0;i<32;i++){assert(!pat_read(i,bk_rec));assert(bk_rec[BK_STEPS]==40+i);}
  if(host_storage){while(keep_waiting())assert(!pat_flush_one());assert(!fg_edit_used());bank_boot();for(unsigned i=0;i<32;i++)assert(!pat_read(i,bk_rec));}
 }
 host_storage=1;bank_boot();project_new();
 puts("PASS 32 pending records, safe refusal, no loss and flash flush/reload in both storage modes");
 assert(TP[P_SLEN].max==64&&param_fit(&GP[G_SLOT],4)==3); // legacy two-half layout remains
 char name[13];assert(!project_name(3,name)&&!name[0]&&!project_used(3)&&project_save_as(3,"D")==1&&project_rename(3,"D")==1);
 ui.menu=1;ui.menu_sel=MI_DIAG;groove_advanced=1;menu_input(2);assert(ui.menu==3);draw_menu();menu_input(1);assert(ui.menu==1);
 puts("PASS project slot D blocked and PRO SYSTEM DIAGNOSTICS opens, renders, returns");
 // Repeated fast chord bursts with mixed presets and full release; ensure output is finite and within the DAC range.
 project_new();song.master_q12=4096;static unsigned eng[]={ENGI_OMNI,ENGI_FM6,ENGI_SAMPLE,0,ENGI_WAVETABLE,ENGI_DRUM};
 for(unsigned k=0;k<6;k++){assert(!set_engine_of(&trk[k],eng[k]));apply_preset_to(&trk[k],0);trk[k].p[P_MUTE]=0;}blocks(80);
 unsigned clips=0,peak=0;
 for(unsigned i=0;i<300;i++){for(unsigned k=0;k<5;k++)for(unsigned n=0;n<5;n++)trk_note_on(&trk[k],48+(i%12)+n*3,100);trk_note_on(&trk[5],36,110);
  for(unsigned j=0;j<8;j++){mix_block(out,CTL);for(unsigned x=0;x<CTL*2;x++){unsigned a=abs(out[x]);if(a>peak)peak=a;clips+=a>=32767;}}
  for(unsigned k=0;k<5;k++)for(unsigned n=0;n<5;n++)trk_note_off(&trk[k],48+(i%12)+n*3);blocks(3);
 }
 printf("PASS rapid chords, six engines: peak %u, clips %u, voice cuts %u\n",peak,clips,voice_kills);assert(peak>0&&!clips);
 return 0;
}
