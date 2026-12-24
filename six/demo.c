// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#define audio_peak_us 0
#include "host.inc"
#include "chain_simple.c"
#include "usb_test.h"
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
#include "arrange_test.h"
#ifdef FG_PERSIST_TEST
#include "e7_test.h"
#endif
int main(int argc,char**argv){
 ui_power_on();frame();bank_boot();
#ifdef FG_PERSIST_TEST
 if(argc==3&&!strcmp(argv[2],"blanklive")){blank_live_test();return 0;}
#endif
 if(argc==3&&!strcmp(argv[2],"arrange")){arrangement_test(argv[1]);return 0;}
 if(argc==3&&!strcmp(argv[2],"sweep")){
    for(unsigned i=0;i<BK_NSECT;i++){
      unsigned off=bk_sector(i);
      for(unsigned k=0;k<256;k++){
        assert(!!SMP_USER_HAS(k)==(k<(BOARD_SMK37?1u:2u)));
        if(!SMP_USER_HAS(k))continue;
        unsigned base=SMP_USER_BASE+k*SMP_USER_SIZE;
        assert(off+4096<=base||off>=base+SMP_USER_SIZE);
      }
      assert(!(off%4096)&&off<0x100000&&bk_at(off)==bk_ram[i]);
      for(unsigned j=0;j<i;j++)assert(off!=bk_sector(j));
#if BOARD_SMK37
      assert((off>=0xb0000&&off<0xbb000)||(off>=0xcd000&&off<0xea000));
#else
      assert((off>=0xc8000&&off<0xdc000)||(off>=0xe7000&&off<0xe9000)||(off>=0xea000&&off<0xfc000));
#endif
    }
    memset(bk_ram,255,sizeof bk_ram);
    assert(section_store_ok());
    for(unsigned i=0;i<BK_NSECT;i++){
        bk_ram[i][4095]=42;assert(!section_store_ok());assert(bk_ram[i][4095]==42);
        bk_ram[i][4095]=255;
        memcpy(bk_ram[i],"FGB7",4);assert(!section_store_ok());
        memset(bk_ram[i],255,4);
    }
    bank_boot();assert(!bk_load(0));assert(!bk_write(0));
    unsigned first=bk.sect[0]-1;
    memset(bk_ram[first]+32,255,8);assert(section_store_ok());
    bk_ram[first][4095]^=1;
    assert(!section_store_ok()&&bk_load(0)==2);
    bk_ram[first][4095]^=1;
    for(int cut=1;cut<=17;cut++){
        assert(!bk_load(0));host_fail_program=cut;
        assert(bk_write(0)&&!host_fail_program);
        assert(section_store_ok());bank_boot();assert(bk.sect[0]==first+1);
    }
    puts("PASS sample boundaries, blank, unknown tails, forged headers, legacy bank, damaged payload and 17 interrupted write points");
    memset(bk_ram,255,sizeof bk_ram);bank_boot();
    draw_splash();capture(argv[1],"boot");go_home();ui.home_scope=0;frame();
    for(unsigned k=0;k<6;k++){
      uint8_t note=48+k;
      for(int j=0;j<16;j+=2)put_step(&trk[k],j,1,&note,ST_NOTE,0);
      trk[k].p[P_MUTE]=0;
      for(int j=0;j<4;j++)rack_knob[k][j]=36;
      ae_mode[k]=1;
      trk[k].p[P_CHOR]=40;trk[k].p[P_DLY]=32;trk[k].p[P_REV]=42;
    }
    seq_start();song.master_q12=4096;song.g[G_BPM]=185;
    int32_t buf[CTL*2];unsigned total=0,changed=0,sound=0;
    preset_pos(&total);assert(total>20);
    for(unsigned i=0;i<8*total+48;i++){
      unsigned old=TSEL->preset,eng=TSEL->eng_req;
      dial(EN_PRESET,i%(2*total+12)<total+6?1:-1);
      changed+=old!=TSEL->preset||eng!=TSEL->eng_req;
      for(int k=0;k<6;k++)trk_note_on(&trk[k],48+k+i%12,105);
      for(unsigned j=0;j<=i%12;j++){
        mix_block(buf,CTL);
        for(unsigned z=0;z<2*CTL;z++)sound|=buf[z]!=0;
      }
    }
    printf("sweep %u changes, %u presets, audio %u\n",changed,total,sound);fflush(stdout);
    assert(sound&&changed>=total&&song.playing);return 0;
 }
 if(argc==3&&!strcmp(argv[2],"fx")){
    project_new();transport_req=0;go_home();ui.home_scope=0;track_select(0);frame();
    dial(EN_K4,112);assert(!fx_auto);
    track_t *t=TSEL;uint8_t pitch=55;
    put_step(t,0,1,&pitch,ST_NOTE,0);
    assert(!motion_set_event(t,0,P_REV,20)&&!motion_set_lock(t,1,P_ATK,3));
    seq_start();song.rec=1;
    for(int i=0;i<40;i++){
        t->p[P_REV]=60+i;t->p[P_ATK]=10+i;
        assert(!motion_capture(t,P_REV,60+i)&&!motion_capture(t,P_ATK,10+i));
        motion_step(t,i%2,&motion,1);
        assert(t->p[P_REV]==60+i&&t->p[P_ATK]==10+i&&!motion_full);
    }
    seq_stop();song.rec=0;
    assert(t->p[P_REV]==99&&t->p[P_ATK]==49);
    for(int j=0;j<12;j++){
        assert(section_prepare(0,j&~1)&&!ent_go(0,j));
        assert(t->p[P_REV]==99&&t->p[P_ATK]==49);
    }
    assert(!ent_go(0,0));
    groove_advanced=1;ui.home=0;chain_simple_page(GR_EVENTS);frame();
    assert(ui.ev_top&&cur_page()->graph==GR_EVENTS);
    dial(EN_K3,1);assert(fx_auto==1);
    seq_start();motion_step(t,0,&motion,1);assert(t->p[P_REV]==20);
    unsigned key=1u<<panel.btn[B_LFO];
    fm1_in.buttons|=key;host_pressed|=key;frame();frames(1552);fm1_in.buttons&=~key;frame();
    assert(!groove_advanced&&!fx_auto&&t->p[P_REV]==99);
    seq_stop();song.rec=0;groove_advanced=1;ui.home=0;chain_simple_page(GR_EVENTS);frame();
    dial(EN_K4,1);press(B_OCTUP);assert(ui.confirm==CF_CLEAR_MOTION);
    press(B_OCTUP);assert(!ui.confirm&&t->step[0].note[0]==pitch&&!motion_count(t));
    dial(EN_K3,1);seq_start();song.rec=1;
    t->p[P_REV]=15;assert(!motion_capture(t,P_REV,15)&&motion_count(t)==1);
    seq_stop();song.rec=0;dial(EN_K3,-1);assert(!fx_auto);
    puts("PASS FX and envelope manual through A-F, opt-in recording and playback, restore, clear");return 0;
 }
 if(argc==3&&!strcmp(argv[2],"volatile")){
    host_storage=0;bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;frame();
    for(int k=0;k<6;k++){
      track_select(k);frame();
      for(int j=0;j<6;j++){
        if(j)dial(EN_K3,1);
        assert(live_pattern(k)==j);
      }
      for(int j=5;j>=0;j--){
        if(j<5)dial(EN_K3,-1);
        assert(live_pattern(k)==j);
        for(int n=17;n<=128;n++){
          dial(EN_K4,1);
          if(chain_summary_total(k)!=n)fprintf(stderr,"track %d section %d expected %d got %u\n",k,j,n,chain_summary_total(k));
          assert(chain_summary_total(k)==n);
        }
        for(int n=127;n>=1;n--){dial(EN_K4,-1);assert(chain_summary_total(k)==n);}
        dial(EN_K4,79);assert(chain_summary_total(k)==80);
      }
    }
    track_select(0);frame();
    for(int j=0;j<6;j++){
      if(j)dial(EN_K3,1);
      assert(live_pattern(0)==j&&chain_summary_total(0)==80);
      uint8_t n=60+j;put_step(TSEL,0,1,&n,ST_NOTE,0);
      dial(EN_K4,48);assert(chain_summary_total(0)==128);
      if(j<2){assert(!ent_go(0,2*j+1));put_step(TSEL,63,1,&n,ST_NOTE,0);}
    }
    for(int j=5;j>=0;j--){
      if(j<5)dial(EN_K3,-1);
      assert(live_pattern(0)==j&&chain_summary_total(0)==128);
      assert(TSEL->step[0].note[0]==60+j);
      if(j<2){assert(!ent_go(0,2*j+1));assert(TSEL->step[63].note[0]==60+j);}
      dial(EN_K4,-48);assert(chain_summary_total(0)==80);
      dial(EN_K4,-1);assert(chain_summary_total(0)==79);
    }
    assert(!ent_go(0,1)&&TSEL->step[63].note[0]==60);
    assert(!ent_go(0,5));uint8_t x=90;put_step(TSEL,0,1,&x,ST_NOTE,0);
    assert(trk_keep(0)&&TSEL->step[0].note[0]==90);
    assert(!pat_read(ent_pat(0,0),bk_rec));
    puts("PASS RAM notes on A-F, hidden step 128 and capacity refusal");
    puts("PASS no flash A-F-A, all six tracks, 128 down to 1, 80");return 0;
 }
 if(argc==4&&!strcmp(argv[2],"restore")){
      FILE *in=fopen(argv[3],"rb");assert(in);
      assert(fread(proj_slot,sizeof proj_slot,1,in)==1);
      assert(fread(bk_ram,sizeof bk_ram,1,in)==1);
      assert(fgetc(in)==EOF&&!ferror(in));fclose(in);
      bank_boot();assert(pool_alloc()==NPAT);
      for(int i=0;i<3;i++){
        project_load(i);transport_req=0;frame();assert(proj_cur==i);
        for(int k=0;k<6;k++)for(int j=0;j<12;j++){
          assert(!ent_go(k,j));
          int want=i&&k==5&&j==11?100+i:12+k*6+j/2;
          assert(trk[k].step[j%2?63:0].note[0]==want);
        }
      }
      assert(!pool_unused() && project_erase(3));
      assert(!project_erase(1)&&pool_unused()==72);
      pool_clear_unused();bank_boot();
      assert(!pool_unused()&&pool_alloc()<NPAT);
      assert(!project_save_as(1,"RECYCLED"));
      bank_boot();assert(pool_alloc()==NPAT);
      for(int i=0;i<3;i++){
        project_load(i);transport_req=0;frame();
        assert(!ent_go(5,11)&&trk[5].step[63].note[0]==(i?102:47));
      }
      puts("PASS reclaimed and reused 72 deleted records with other songs intact");
      puts("PASS fresh process restores all three songs");return 0;
 }
 if(argc>=3&&argv[2][0]=='u'){
  for(int slot=0;slot<3;slot++){
    project_new();transport_req=0;go_home();ui.home_scope=0;frame();
    for(int k=0;k<6;k++){
      track_select(k);frame();
      for(int j=0;j<6;j++){
        if(j)dial(EN_K3,1);
        assert(live_pattern(k)==j);
        dial(EN_K4,112);assert(chain_summary_total(k)==128);
        uint8_t note=12+slot*36+k*6+j;
        put_step(TSEL,0,1,&note,ST_NOTE,0);
        assert(!ent_go(k,j*2+1));put_step(TSEL,63,1,&note,ST_NOTE,0);
      }
    }
    assert(!project_save(slot));
    if(!slot && argv[2][1]=='f'){
      host_fail_program=20;
      assert(project_save(1)&&!host_fail_program&&proj_cur==0&&!project_used(1));
      bank_boot();project_load(0);transport_req=0;frame();
      assert(!ent_go(5,11)&&trk[5].step[63].note[0]==47);
      puts("PASS interrupted copy leaves destination empty and source readable");return 0;
    }
    if(!slot && argv[2][1]=='c'&&argc==5){
      for(int dst=1;dst<=2;dst++){
        assert(!project_save_as(dst,dst==1?"COPY B":"COPY C"));
        assert(proj_cur==dst);
        assert(!ent_go(5,11));
        uint8_t n=100+dst;
        put_step(&trk[5],63,1,&n,ST_NOTE,0);
        assert(!project_save(dst));
      }
      assert(project_save(0)&&proj_cur==2);
      wire_capture(argv[4]);
      FILE *out=fopen(argv[3],"wb");assert(out);
      assert(fwrite(proj_slot,sizeof proj_slot,1,out)==1);
      assert(fwrite(bk_ram,sizeof bk_ram,1,out)==1);
      assert(!fclose(out));
      puts("PASS independent Save As across all 216 records");return 0;
    }
  }
  bank_boot();assert(pool_alloc()==NPAT);
  for(int slot=2;slot>=0;slot--){
    project_load(slot);transport_req=0;frame();
    for(int k=0;k<6;k++)for(int j=0;j<12;j++){
       assert(!ent_go(k,j));assert(chain_summary_total(k)==128);
       if(trk[k].step[j%2?63:0].note[0]!=12+slot*36+k*6+j/2)fprintf(stderr,"slot %d k %d half %d got %d want %d pid %u\n",slot,k,j,trk[k].step[j%2?63:0].note[0],12+slot*36+k*6+j/2,trk_pid[k]);
       assert(trk[k].step[j%2?63:0].note[0]==12+slot*36+k*6+j/2);
    }
  }
  project_load(1);transport_req=0;frame();track_select(5);assert(!ent_go(5,11));
  uint8_t changed=121;put_step(TSEL,63,1,&changed,ST_NOTE,0);
  assert(!project_save(1));bank_boot();
  for(int slot=0;slot<3;slot++){
    project_load(slot);transport_req=0;frame();
    for(int k=0;k<6;k++)for(int j=0;j<12;j++){
       assert(!ent_go(k,j));
       int expected=(slot==1 && k==5 && j==11)?121:12+slot*36+k*6+j/2;
       assert(trk[k].step[j%2?63:0].note[0]==expected);
    }
  }
  track_select(5);track_select(6);assert(song.sel==5);
  assert(!section_prepare(6,0));assert(!section_prepare(0,12));
  // Exercise every sector, discard the newest header as if power failed
  // before commit, and require the earlier valid copy after a rescan.
  for(unsigned c=0;c<BK_CHUNKS;c++){
    unsigned old=bk.sect[c];assert(!bk_load(c));
    bk_buf[8]^=1;assert(!bk_write(c));assert(bk.sect[c]!=old);
    memset(bk_ram[bk.sect[c]-1],255,256);
    bank_boot();assert(bk.sect[c]==old);assert(pool_alloc()==NPAT);
  }
  puts("PASS simulated interrupted commit recovery across 36 chunks");
  puts("PASS full bank update isolated to song 2 track 6 pattern F step 128");
  puts("PASS three songs created via K3/K4 with 108 distinct first and last notes");return 0;
 }
 if(argc==3&&strcmp(argv[2],"allfx")){
    dial(EN_K3,1);assert(live_pattern(0)==1);
    dial(EN_K4,112);assert(chain_summary_total(0)==128);
    groove_shift_dial(EN_K3,1);assert(nm.kind==NK_SECTION && nm.slot==1);
    name_close();go_home();frame();
    track_select(0);host_preset(TSEL,ENGI_DRUM,0);frame();
    go_page(GR_ROLL);ui.lane=2;frame();assert(grid_on());
    groove_shift_dial(EN_K2,1);assert(lists.cur[0]==3);
    grid_hit(TSEL,63,2,1);grid_acc(TSEL,63,2,1);grid_hit(TSEL,2,2,1);
    TSEL->step[63].vel=111;TSEL->step[63].nudge=3;TSEL->step[63].probability=68;
    groove_shift_dial(EN_K4,-1);assert(rhythm.size==64);
    groove_shift_dial(EN_K2,-1);assert(lists.cur[0]==2);
    go_home();track_select(1);host_preset(TSEL,ENGI_DRUMX,0);frame();
    dial(EN_K4,112);go_page(GR_ROLL);ui.lane=4;frame();
    groove_shift_dial(EN_K2,1);assert(lists.cur[1]==1);ui.lane=4;
    grid_hit(TSEL,2,1,1);TSEL->step[2].vel=40;
    groove_shift_dial(EN_K4,1);
    assert(TSEL->step[2].vel==40 && TSEL->step[2].hit==18);
    assert(TSEL->step[63].hit==16 && TSEL->step[63].acc==16);
    assert(TSEL->step[63].vel==111 && TSEL->step[63].nudge==3 && TSEL->step[63].probability==68);
    groove_shift_dial(EN_K3,-1);assert(TSEL->step[2].hit==2 && !TSEL->step[63].hit);
    groove_shift_dial(EN_K3,1);assert(TSEL->step[63].hit==16);
    groove_shift_dial(EN_K1,-1);assert(TSEL->step[2].hit==2&&!TSEL->step[63].hit);
    groove_shift_dial(EN_K3,-1);assert(TSEL->step[2].hit==18&&TSEL->step[63].hit==16);
    chain_simple_clear_parts();assert(!TSEL->step[2].hit);
    groove_shift_dial(EN_K3,-1);groove_shift_dial(EN_K2,1);assert(TSEL->step[2].hit==18);
    go_home();track_select(2);frame();dial(EN_K4,1);assert(chain_summary_total(2)==17);
    uint8_t pitch=67;put_step(TSEL,16,1,&pitch,ST_NOTE,0);TSEL->step[16].nudge=-5;
    assert(!motion_set_lock(TSEL,12,P_PAN,3));
    go_page(GR_ROLL);frame();groove_shift_dial(EN_K1,1);
    assert(chain_summary_total(2)==34 && TSEL->step[33].note[0]==67 && TSEL->step[33].nudge==-5 && motion_count(TSEL)==2);
    groove_shift_dial(EN_K1,1);assert(chain_summary_total(2)==34);
    groove_shift_dial(EN_K3,-1);assert(chain_summary_total(2)==17 && motion_count(TSEL)==1);
    groove_shift_dial(EN_K3,1);assert(chain_summary_total(2)==34);
    motion_clear(TSEL);groove_shift_dial(EN_K1,1);
    assert(chain_summary_total(2)==68);groove_shift_dial(EN_K2,1);
    assert(TSEL->step[3].note[0]==67&&TSEL->step[3].nudge==-5);
    groove_shift_dial(EN_K3,-1);assert(chain_summary_total(2)==34);
    go_home();frame();dial(EN_K4,30);assert(chain_summary_total(2)==64);
    put_step(TSEL,63,1,&pitch,ST_NOTE,0);assert(!motion_set_lock(TSEL,63,P_PAN,7));
    go_page(GR_ROLL);frame();groove_shift_dial(EN_K1,1);
    assert(chain_summary_total(2)==128);
    groove_shift_dial(EN_K2,1);assert(TSEL->step[63].note[0]==67&&motion_count(TSEL)==1);
    groove_shift_dial(EN_K3,-1);assert(chain_summary_total(2)==64);
    groove_shift_dial(EN_K3,1);assert(chain_summary_total(2)==128);
    puts("PASS double 17/34, 34/68 and 64/128, microtiming, lock limit, undo and redo");
    puts("PASS clear drum line and part with undo");
    puts("PASS DRUM to DRUM-X rhythm merge, step 128, undo and redo");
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
 sections[5][7]=48+songno;form.order[0]=1+16*songno;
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
 project_load(songno);transport_req=0;frame();assert(sections[5][7]==48+songno);assert(form.order[0]==1+16*songno);
 for(int k=0;k<6;k++){
    track_select(k);
    for(int j=0;j<12;j++){
       assert(!ent_go(k,j));assert(chain_summary_total(k)==128);
       for(int i=0;i<64;i++){step_t *s=&TSEL->step[i];assert(s->n==4&&s->note[0]==24+k&&s->note[1]==40+j&&s->note[2]==60+i&&s->note[3]==125+songno);}
       assert(motion_count(TSEL)==2);
    }
    dial(EN_K3,-8);assert(live_pattern(k)==0);
 }
#ifdef FG_PERSIST_TEST
 if(argc==3&&!strcmp(argv[2],"allfx"))full_live_test(songno);
#endif
 }
#ifdef FG_PERSIST_TEST
 if(argc==3&&!strcmp(argv[2],"allfx"))return 0;
#endif
 assert(project_save(3));
 for(int i=0;i<6;i++)assert(!memcmp(sections[i],names[i],strlen(names[i])));
 track_select(0);go_home();ui.home_scope=0;frame();
 dial(EN_K3,2);assert(live_pattern(0)==2);
 frames(2400);capture(argv[1],"chorus");chain_simple_draw();capture(argv[1],"sections");ui.force=1;frame();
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
 lists.song=SONG_OFF;track_select(4);go_home();ui.home_scope=0;frame();dial(EN_K3,5);assert(live_pattern(4)==5);
 seq_start();frame();
 uint32_t before=bk.top;
 dial(EN_K4,-64);assert(chain_summary_total(4)==64);
 seq_tick(TSEL,div_samples(2));frame();
 dial(EN_K4,1);assert(chain_summary_total(4)==65);
 for(int i=0;i<68&&lists.cur[4]!=11;i++){seq_tick(TSEL,div_samples(2));frame();}
 assert(lists.cur[4]==11 && TSEL->p[P_SLEN]==1);
 dial(EN_K4,-2);seq_tick(TSEL,div_samples(2));frame();
 assert(lists.cur[4]==10 && TSEL->p[P_SLEN]==63);
 dial(EN_K4,-62);seq_tick(TSEL,div_samples(2));frame();
 assert(TSEL->p[P_SLEN]==1);
 dial(EN_K4,127);seq_tick(TSEL,div_samples(2));frame();
 assert(chain_summary_total(4)==128);
 dial(EN_K4,-27);seq_tick(TSEL,div_samples(2));frame();
 track_select(1);dial(EN_K4,-100);seq_tick(TSEL,div_samples(2));frame();
 assert(chain_summary_total(1)==28 && chain_summary_total(4)==101);
 assert(bk.top==before);seq_stop();frame();
 assert(!project_save(0));bank_boot();project_load(0);transport_req=0;frame();
 assert(chain_summary_total(1)==28 && chain_summary_total(4)==101);
 track_select(4);dial(EN_K4,27);assert(!ent_go(4,11)&&TSEL->step[63].note[1]==51);
 puts("PASS K4 playback 64/65, 1/128, background resize, persistence and hidden notes");
 printf("PASS linked playback and queued launch\n");
 printf("PASS %s 3 songs, 13824 steps, 55296 notes, 432 locks, names and resizing\n",argv[1]);
}
