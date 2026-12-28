#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(int argc,char **argv){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 int rc=stress_song_import(0);printf("import rc=%d msg=%s\n",rc,ui.msg);fflush(stdout);assert(!rc);
 assert(project_used(0));assert(stress_song_import(0)==1);bank_boot();project_load(0);frame();
 assert(song.g[G_BPM]==128 && arr_count()==6);
 unsigned ids[NPAT]={0};
 for(unsigned k=0;k<6;k++){
  printf("track %u %s %s\n",k+1,ENGINES[trk[k].eng_req]->name,preset_get(ENGINES[trk[k].eng_req],trk[k].preset)->name);
  for(unsigned e=0;e<12;e++){
   assert(bank_used(k,e));unsigned id=ent_pat(k,e);assert(id<NPAT&&!ids[id]++&&pool_len(id)==64);
   assert(!ent_go(k,e));unsigned notes=0;for(unsigned i=0;i<64;i++)notes+=trk[k].step[i].n||trk[k].step[i].hit;assert(notes>=16);
   assert(trk[k].p[P_DIST]==100&&fx3_knob[k][3]==100&&rack_knob[k][0]==55&&ae_mode[k]);
  }
  assert(!ent_go(k,0));
 }
 assert(!project_save(0));
 if(argc>1){FILE*f=fopen(argv[1],"wb");assert(f);assert(fwrite(proj_slot,sizeof proj_slot,1,f)==1);assert(fwrite(bk_ram,sizeof bk_ram,1,f)==1);fclose(f);}
 puts("PASS 72 distinct parts, 36 x 128 steps, six engines and stacked effects persisted");
 unsigned seen=0, active=0, blocks=0;int32_t buf[CTL*2];
 song.master_q12=4096;arr_play();frame();
 while(seen!=63 || ar.row!=0){
  mix_block(buf,CTL);if(++blocks%16==0)frame();
  if(ar.run&&song.playing){seen|=1u<<ar.row;for(unsigned k=0;k<6;k++)if(trk[k].peak&&rack[k].running)active|=1u<<k;}
  assert(blocks<180000 && ar.run);
 }
 seq_stop();frame();assert(active==63);printf("PASS all six arrangement sections and all six active racks over %u audio blocks\n",blocks);
 return 0;
}
