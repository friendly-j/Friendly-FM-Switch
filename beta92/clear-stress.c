#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 for(unsigned k=0;k<6;k++){
 track_t*t=&trk[k];t->p[P_SLEN]=64;t->p[P_SDIV]=2;t->p[P_LEVEL]=112;t->p[P_REV]=50+k;
 for(unsigned e=0;e<12;e++){
  for(unsigned i=0;i<64;i++){step_t*s=&t->step[i];step_clear(s);s->n=1;s->note[0]=48+k+e;s->time=ST_NOTE;s->vel=80;}
  unsigned id=pool_alloc();assert(id<NPAT&&bk_pack(bk_rec,t)&&!pat_keep_now(id,bk_rec));
  lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=e%2?0:REPS_CHAIN;
 }
 trk_pid[k]=0;for(unsigned i=0;i<NSTEP;i++)step_clear(&t->step[i]);assert(!ent_go(k,0));
 }
 assert(!project_save_as(0,"CLEAR STRESS"));bank_boot();project_load(0);frame();
 track_clear_project();printf("clear: %s\n",ui.msg);
 assert(!strcmp(ui.msg,"ALL TRACKS CLEARED"));
 for(unsigned k=0;k<6;k++){
  assert(seq_is_empty(trk+k));assert(trk[k].p[P_SLEN]==64&&trk[k].p[P_REV]==50+k);
  for(unsigned e=0;e<12;e++){
   unsigned id=ent_pat(k,e);assert(id<NPAT&&!pat_read(id,bk_rec));
   assert(bk_rec[2]==128);
   for(unsigned i=0;i<64;i++){step_t s;assert(step_get9(&s,bk_rec+BK_STEPS+9*i));assert(!s.n&&!s.hit);}
  }
 }
 puts("PASS full 6 x 6 x 128 clear preserves lengths and FX");
 return 0;
}
