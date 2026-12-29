#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static void key(unsigned mask){fm1_in.notes=mask;blocks(3);}
static track_t *fresh(unsigned arp,unsigned hold){
 key(0);seq_stop();project_new();transport_req=0;song.rec=0;go_home();track_select(0);frame();
 track_t*t=&trk[0];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,3);blocks(20);
 t->p[P_AMODE]=arp;t->p[P_AHOLD]=hold;t->p[P_AORDER]=0;t->p[P_CHRD]=0;t->p[P_SDIV]=2;song.g[G_BPM]=120;
 rec_track_prefs[0]=0x80;blocks(4);return t;
}
int main(void){ui_power_on();frame();bank_boot();menu_put(MI_COUNTIN,FG_REC_KEY);
 for(unsigned hold=0;hold<2;hold++)for(unsigned arp=0;arp<2;arp++){
  track_t*t=fresh(arp,hold);rec_tap();
  for(unsigned i=0;i<5;i++){key(1u<<(7+i));blocks(15);key(0);blocks(15);}
  seq_stop();assert(t->step[0].n==1&&t->step[0].note[0]==62);assert(t->step[1].n==1&&t->step[1].note[0]==64);
  song.rec=0;seq_start();blocks(1);assert(t->seq_n==1&&t->seq_notes[0]==62);
  printf("PASS OMNI BASS five rapid notes, HOLD=%u ARP=%u, two steps, playback single pitch\n",hold,arp);
 }
 track_t*t=fresh(0,0);rec_tap();key((1u<<7)|(1u<<11)|(1u<<14));assert(t->step[0].n==3);key(0);seq_stop();puts("PASS genuine three-key chord retained");
 t=fresh(0,1);t->p[P_AORDER]=1;rec_tap();key(1u<<7);key(0);key(1u<<11);key(0);key(1u<<14);key(0);assert(t->step[0].n==3);seq_stop();puts("PASS intentional KEY ALL latch retains three pitches");
 t=fresh(0,0);t->step[0].n=1;t->step[0].time=ST_NOTE;t->step[0].note[0]=48;t->step[0].vel=90;rec_tap();key(1u<<7);key(0);key(1u<<11);key(0);assert(t->step[0].n==2&&t->step[0].note[0]==48&&t->step[0].note[1]==64);seq_stop();puts("PASS existing overdub preserved; only newer same-pass gesture replaced");
 t=fresh(0,0);rec_tap();input_on(t,60,100);input_on(t,64,100);input_on(t,67,100);blocks(1);assert(t->step[0].n==3);input_off(t,60);input_off(t,64);input_off(t,67);seq_stop();puts("PASS MIDI chord pickup retained");
 t=fresh(0,0);rec_tap();key(1u<<7);key(0);blocks(350);key(1u<<8);key(0);blocks(350);key(1u<<9);key(0);seq_stop();unsigned ct=0;for(unsigned i=0;i<NSTEP;i++)if(t->step[i].n){assert(t->step[i].n==1);ct++;}assert(ct==3);puts("PASS distinct steps keep all three notes");
 return 0;}
