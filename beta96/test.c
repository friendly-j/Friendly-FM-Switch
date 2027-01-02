#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#ifdef FG_SIM_TWO
/* Exercise split dispatch/merge and 16-voice allocation (synchronous worker; not a timing test). */
#define C1_ON() 1
#define C1_RUN(fn,arg) ((fn)(arg),1)
#define C1_WAIT() 0
#endif
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void mix(unsigned count){while(count--)mix_block(out,CTL);}
static unsigned held(unsigned k,unsigned note){
  for(unsigned i=0;i<NVOICE;i++)if(trk[k].v[i].active&&trk[k].v[i].gate&&trk[k].v[i].note==note)return 1;
  return 0;
}
static unsigned busy(unsigned k){
  unsigned n=0;for(unsigned i=0;i<NVOICE;i++)n+=trk[k].v[i].active!=0;return n;
}
int main(void){
 ui_power_on();frame();bank_boot();project_new();go_home();frame();
 for(unsigned k=0;k<NPART;k++){
  track_t*t=&trk[k];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,ENG_OMNI.preset_first);
  t->p[P_VOICE]=V_POLY;t->p[P_MUTE]=0;t->p[P_LEVEL]=112;
  t->p[P_DIST]=127;t->p[P_CHOR]=127;t->p[P_DLY]=127;t->p[P_REV]=127;
  t->p[P_ITYPE]=IT_JUNO;t->p[P_IMIX]=127;
  for(unsigned j=0;j<4;j++){rack_knob[k][j]=127;clean_knob[k][j]=127;}
 }
 mix(16);
 for(unsigned k=0;k<NPART;k++)trk_note_on(&trk[k],48+k,90);
 mix(16);
 assert(voices_busy()>=6);for(unsigned k=0;k<NPART;k++)assert(held(k,48+k));
 live_solo=perf_solo=1;mix(1);assert(!fg_solo_parked);
 assert(pf.mg[1]<32768&&pf.mg[1]>0);mix(16);
 assert(fg_solo_parked==62 && held(0,48) && voices_busy()==1);
 for(unsigned k=1;k<NPART;k++){assert(!busy(k)&&!pf.mg[k]);assert(fg_solo_notes[k].n==1);}
 uint32_t lfo=trk[2].lfo_ph, slpos=sl[2].pos;
 trk_note_off(&trk[2],50);trk_note_on(&trk[2],72,90);trk_note_on(&trk[3],77,90);trk_note_off(&trk[3],77);
 mix(16);assert(!busy(2)&&!busy(3)&&trk[2].lfo_ph!=lfo&&sl[2].pos!=slpos);
 /* Settings navigation used to clear the mute mask. */
 ui.menu=1;frame();assert(perf_kill);mix(4);assert((pf.mute&63)==62 && fg_solo_parked==62);
 ui.menu=3;frame();mix(4);assert((pf.mute&63)==62);
 voice_steals=42;menu_input(2);assert(!voice_steals);
 menu_input(1);assert(ui.menu==1);ui.menu=0;frame();assert((perf_solo&63)==1);mix(4);
 /* Rejoin with no stale or released notes. */
 live_solo=perf_solo=0;mix(1);assert(fg_solo_parked!=0);
 mix(16);assert(!fg_solo_parked&&!(pf.mute&63));
 assert(held(2,72)&&!held(2,50)&&!held(3,77)&&held(3,51));
 assert(voices_busy()==6);for(unsigned k=0;k<NPART;k++)assert(pf.mg[k]==32768);
 puts("PASS six-track full FX solo fade, voice/DSP parking, held-note recall, release while parked, clock continuity, Settings/Diagnostics and reset");
 /* Empty tracks must still settle gain; changing the solo target works repeatedly. */
 for(unsigned k=0;k<NPART;k++)trk_all_off(&trk[k]);
 mix(1024);for(unsigned k=0;k<NPART;k++){
  live_solo=perf_solo=1u<<k;mix(24);assert(fg_solo_parked==(63u&~(1u<<k)));
  for(unsigned j=0;j<NPART;j++)if(j!=k)assert(!busy(j));
 }
 live_solo=perf_solo=0;mix(24);assert(!fg_solo_parked);
 /* Long project title, dirty/saved state, every palette: header must never write row 24 or below. */
 seq_stop();frame();go_home();assert(!project_save_as(0,"LONGEST NAME"));ui.msg_t=0;
 for(unsigned mode=0;mode<2;mode++)for(unsigned pal=0;pal<NPALETTES;pal++){
  groove_advanced=mode;palette_set(pal);ui.force=1;
  for(unsigned state=0;state<2;state++){
   fg_save_status=state?1:0;song.g[G_BPM]=state?360:120;pj_at=0;
   for(unsigned i=H_HEAD*240;i<(H_HEAD+4)*240;i++)host_screen[i]=0x5aa5;
   draw_head();
   assert(cv_h==H_HEAD);
   for(unsigned i=H_HEAD*240;i<(H_HEAD+4)*240;i++)assert(host_screen[i]==0x5aa5);
  }
 }
 puts("PASS header draw never crosses into track rows across LIVE/PRO and palettes");
 live_solo=perf_solo=1;mix(24);assert(fg_solo_parked);project_new();assert(!fg_solo_parked&&!perf_solo&&!live_solo);
 puts("PASS project NEW clears transient solo and all parked notes");
#ifdef FG_SIM_TWO
 assert(c1_blocks>0);printf("PASS simulated dual-core dispatch/merge: %u split blocks\n",c1_blocks);
#endif
 return 0;
}
