#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(void){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 song.g[G_BPM]=145;song.master_q12=4096;
 for(unsigned k=0;k<6;k++){
 track_t*t=&trk[k];assert(!set_engine_of(t,k==0?ENGI_OMNI:ENGI_MINI));apply_preset_to(t,k==0?0:k%4);
 t->p[P_SLEN]=64;t->p[P_SDIV]=2;t->p[P_SGATE]=90;t->p[P_LEVEL]=112;t->p[P_MUTE]=0;t->p[P_PAN]=(int[]){-64,FG_PAN_CENTER,63,FG_PAN_KEY,FG_PAN_RAND,FG_PAN_ALT}[k];t->p[P_SPRD]=127;
 t->p[P_DIST]=127;t->p[P_CHOR]=127;t->p[P_DLY]=127;t->p[P_REV]=127;
 for(unsigned j=0;j<4;j++){rack_knob[k][j]=127;clean_knob[k][j]=127;}
 t->p[P_ITYPE]=IT_JUNO;t->p[P_IMIX]=127;t->p[P_SLCR]=SL_GATE;t->p[P_SLDEPTH]=127;
 t->p[P_EQ_G0]=3;t->p[P_EQ_G1]=-2;t->p[P_EQ_G2]=4;t->p[P_EQ_G3]=2;ae_mode[k]=1+k%3;
 for(unsigned e=0;e<12;e++){
   for(unsigned i=0;i<64;i++){step_t*s=&t->step[i];step_clear(s);s->n=1;s->note[0]=48+3*k+e%3;if(k==0){s->n=3;s->note[1]=s->note[0]+4;s->note[2]=s->note[0]+7;}s->time=ST_NOTE;s->vel=80;}
   unsigned id=pool_alloc();assert(id<NPAT&&bk_pack(bk_rec,t)&&!pat_keep_now(id,bk_rec));
   lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=e%2?0:REPS_CHAIN;
 }
 trk_pid[k]=0;for(unsigned i=0;i<NSTEP;i++)step_clear(&t->step[i]);assert(!ent_go(k,0));
 }
 for(unsigned k=0;k<6;k++)form.order[k]=16*k+1;form.loop=1;lists.song=SONG_OFF;
 assert(!project_save_as(0,"MINI STRESS"));bank_boot();project_load(0);frame();
 unsigned seen=0,blocks=0,peak=0,clip=0,active=0;int32_t out[CTL*2];arr_play();frame();
 while(seen!=63||ar.row!=0){
 if(blocks%997==0){perf_solo=(blocks/997)%3==0?1:0;perf_cut=(blocks/997)%3==1?2:0;trk[0].p[P_E0]=(blocks/997)%4;}
 mix_block(out,CTL);if(++blocks%16==0)frame();if(ar.run&&song.playing){seen|=1u<<ar.row;for(unsigned k=0;k<6;k++)if(trk[k].peak)active|=1u<<k;}
 for(unsigned j=0;j<CTL*2;j++){unsigned a=out[j]<0?-out[j]:out[j];if(a>peak)peak=a;if(a>=32767)clip++;}
 assert(blocks<180000&&ar.run);
 }
 seq_stop();frame();assert(seen==63&&active==63&&!clip);
 printf("PASS one S-OMNI polyphonic track plus five MINI tracks with repeated mute/solo and voice changes across all six pan modes x 6 patterns x 128 steps, six arrangement transitions, full stacked FX, %u blocks, peak %u, saturated samples %u, activity mask %u\n",blocks,peak,clip,active);
 return 0;
}
