// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#define audio_peak_us 0
#include "host.inc"
#include "chain_simple.c"
static void dial(unsigned role,int s){
    host_enc[panel.enc[role]]+=s*panel.dir[role];
    frame();
}
static void capture(const char *board,const char *view){
    if(!getenv("GROOVE_CAPTURE"))return;
    char file[80];
    snprintf(file,sizeof file,"%s-%s.rgb565",board,view);
    FILE *f=fopen(file,"wb");assert(f);
    assert(fwrite(host_screen,1,sizeof host_screen,f)==sizeof host_screen);
    fclose(f);
}
static void groove_shift_dial(int role,int steps){
    unsigned b=1u<<panel.btn[B_HOME];
    fm1_in.buttons|=b;host_pressed|=b;frame();dial(role,steps);
    fm1_in.buttons&=~b;frame();assert(!ui.menu);
}
int main(int argc,char**argv){
 ui_power_on();frame();bank_boot();
 if(argc==3){
    dial(EN_K3,1);assert(live_pattern(0)==1);
    dial(EN_K4,112);assert(chain_summary_total(0)==128);
    groove_shift_dial(EN_K3,1);assert(nm.kind==NK_SECTION && nm.slot==1);
    puts("PASS empty project, K3, K4 and Shift + K3");return 0;
 }
 for(unsigned i=0;i<BK_NSECT;i++){
    unsigned off=bk_sector(i);
    assert(bk_at(off)==bk_ram[i] && !(off%4096));
    assert(off>=SMP_USER_BASE+SMP_SHOWN*SMP_USER_SIZE || off+4096<=SMP_USER_BASE);
    for(unsigned j=0;j<i;j++)assert(off!=bk_sector(j));
 }
 const char *names[]={"INTRO","VERSE","CHORUS","MIDDLE 8","SOLO","OUTRO"};
 for(int songno=0;songno<3;songno++){
 if(songno){project_new();transport_req=0;frame();}
 for(int j=0;j<6;j++){
    name_open(NK_SECTION,j);str_cpy(nm.s,names[j],sizeof nm.s);nm.len=nm.cur=str_len(nm.s);name_ok();
    assert(!memcmp(sections[j],names[j],strlen(names[j])));
 }
 sections[5][7]=48+songno;
 for(int k=0;k<6;k++){
   track_select(k);
   for(int j=0;j<12;j++){
     TSEL->p[P_SLEN]=64;
     for(int i=0;i<64;i++){
       uint8_t n[4]={24+k,40+j,60+i,125+songno};
       put_step(TSEL,i,4,n,ST_NOTE,0);
     }
     assert(!motion_set_lock(TSEL,1,P_PAN,1));
     assert(!motion_set_lock(TSEL,2,P_PAN,2));
     assert(motion_set_lock(TSEL,3,P_PAN,3)==2);
     assert(trk_rec(k));int id=songno*72+k*12+j;
     assert(!pat_keep_now(id,bk_rec));lists.ent[k][j][0]=id+1;lists.ent[k][j][1]=(j&1)?0:REPS_CHAIN;
   }
   trk_pid[k]=0;track_defaults_steps(TSEL);motion_clear(TSEL);
 }
 while(keep_waiting())assert(!pat_flush_one());
 for(int k=0;k<6;k++)assert(!ent_go(k,0));
 assert(!project_save(songno));
 }
 bank_boot();assert(pool_alloc()==NPAT);
 for(int songno=2;songno>=0;songno--){
 project_load(songno);transport_req=0;frame();assert(sections[5][7]==48+songno);
 for(int k=0;k<6;k++){
    track_select(k);
    for(int j=0;j<12;j++){
       assert(!ent_go(k,j));assert(chain_summary_total(k)==128);
       for(int i=0;i<64;i++){step_t *s=&TSEL->step[i];assert(s->n==4&&s->note[0]==24+k&&s->note[1]==40+j&&s->note[2]==60+i&&s->note[3]==125+songno);}
       assert(motion_count(TSEL)==2);
    }
    dial(EN_K3,-8);assert(live_pattern(k)==0);
 }
 }
 assert(project_save(3));
 for(int i=0;i<6;i++)assert(!memcmp(sections[i],names[i],strlen(names[i])));
 track_select(0);go_home();ui.home_scope=0;frame();
 dial(EN_K3,2);assert(live_pattern(0)==2);
 frames(2400);capture(argv[1],"chorus");
 dial(EN_K4,-64);assert(chain_summary_total(0)==64);
 dial(EN_K4,64);assert(chain_summary_total(0)==128);assert(!ent_go(0,5)&&TSEL->step[63].note[1]==45);
 dial(EN_K3,-2);seq_start();
 for(int i=0;i<300;i++){
   for(int k=0;k<6;k++)seq_tick(&trk[k],div_samples(2));
   frame();
   for(int k=0;k<6;k++)assert(live_pattern(k)==0);
   if(i==80)assert(lists.cur[0]==1);
   if(i==145)assert(lists.cur[0]==0);
 }
 dial(EN_K3,3);
 for(int i=0;i<260;i++){
   for(int k=0;k<6;k++)seq_tick(&trk[k],div_samples(2));
   frame();
 }
 assert(live_pattern(0)==3 && !live_pattern(1));
 seq_stop();frame();
 for(int k=0;k<6;k++)assert(!ent_go(k,4));
 scene_store(2);
 for(int k=0;k<6;k++)assert(!ent_go(k,0));
 assert(!scene_recall(2));
 for(int k=0;k<6;k++)assert(live_pattern(k)==2);
 lists.song=SONG_ON;seq_start();frame();
 for(int i=0;i<790;i++){
    for(int k=0;k<6;k++)seq_tick(&trk[k],div_samples(2));
    frame();
    if(i%128==20)for(int k=0;k<6;k++)assert(live_pattern(k)==(2+i/128)%6);
 }
 seq_stop();frame();
 puts("PASS scene recall and six-section song loop on all six tracks");
 printf("PASS linked playback and queued launch\n");
 printf("PASS %s 3 songs, 13824 steps, 55296 notes, 432 locks, names and resizing\n",argv[1]);
}
