#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static void key(unsigned mask){fm1_in.notes=mask;blocks(3);}
static void fresh(void){
 seq_stop();project_new();transport_req=0;song.rec=0;go_home();track_select(0);key(0);frame();blocks(4);
}
int main(void){
 ui_power_on();frame();bank_boot();fresh();
 assert(menu_get(MI_COUNTIN)==FG_REC_KEY);
 track_t *t=&trk[0];t->p[P_CHRD]=0;t->p[P_AMODE]=0;t->p[P_SDIV]=2;
 assert(!song.playing);press(B_REC);assert(song.rec==1&&fg_rec_wait&&!song.playing);
 blocks(2000);assert(!song.playing&&!t->step[0].n);
 key(1u<<7);assert(song.playing&&!fg_rec_wait&&t->step[0].n==1&&t->seq_idx==0);key(0);
 printf("PASS KEY waits for first key and records it at step 1\n");
 // Playback must continue uninterrupted when REC is armed during a song.
 rec_tap();assert(!song.rec);blocks(2000);unsigned tick=song.tick;unsigned pos=t->seq_idx;
 rec_tap();assert(song.playing&&!fg_rec_wait);key(1u<<8);key(0);assert(song.tick>tick&&t->seq_idx>=pos);
 puts("PASS live overdub does not restart transport");
 fresh();rec_tap();assert(fg_rec_wait);rec_tap();key(1u<<7);assert(!song.playing&&!song.rec);key(0);
 fresh();rec_tap();assert(fg_rec_wait);play_press();blocks(4);assert(song.playing&&!fg_rec_wait);
 puts("PASS REC cancellation and explicit PLAY");
 fresh();t->p[P_VOICE]=V_POLY;rec_tap();input_on(t,60,100);input_on(t,64,100);input_on(t,67,100);blocks(1);assert(song.playing&&t->step[0].n==3);input_off(t,60);input_off(t,64);input_off(t,67);
 puts("PASS MIDI/input chord start");
 fresh();menu_put(MI_COUNTIN,FG_REC_INSTANT);rec_tap();blocks(4);assert(song.playing&&!fg_rec_wait);
 fresh();menu_put(MI_COUNTIN,FG_REC_COUNT);rec_tap();blocks(1);assert(!song.playing&&cin_left==4);
 unsigned b=click_beat_len();blocks((4*b+CTL-1)/CTL+2);assert(song.playing&&!cin_left);
 puts("PASS INSTANT and four-beat COUNT-IN");
 // Mode is stored in the existing preferences record, no additional bytes.
 sks_t s={0};settings_export(&s);fg_rec_start=0;assert(settings_import(&s,sizeof s)&&fg_rec_start==FG_REC_COUNT);
 assert(TP[P_AORDER].max==1);
 fresh();menu_put(MI_COUNTIN,FG_REC_KEY);
 t->p[P_AHOLD]=1;t->p[P_AORDER]=0;t->p[P_AMODE]=0;blocks(2);key(1u<<7);key(0);assert(kb_ped[7]);key(1u<<7);key(0);assert(!kb_ped[7]);
 t->p[P_AORDER]=1;blocks(2);key(1u<<7);key(0);key(1u<<8);key(0);assert(kb_ped[7]&&kb_ped[8]);
 puts("PASS REC START persistence and SOLO/ALL HOLD");
 for(unsigned ri=0;ri<5;ri++){
   unsigned rate=(unsigned[]){8000,11025,16000,22050,44100}[ri];
   uint32_t q=(rate*65536u+22050u)/44100u;
   for(unsigned r=256;r<524288;r+=137)
     assert(smp_stepq(r,q)==(uint32_t)(((uint64_t)r*q)>>16));
 }
 puts("PASS SAMPLE/DRUM/SLICE variable-rate Q16 step math");
 return 0;
}
