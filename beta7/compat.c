#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static void dry(const track_t*t,unsigned k){
 assert(t->p[P_LEVEL]==TP[P_LEVEL].def&&t->p[P_PAN]==TP[P_PAN].def&&t->p[P_SGATE]==TP[P_SGATE].def&&!t->p[P_MUTE]);
 for(unsigned j=0;j<4;j++)assert(!t->p[P_DIST+j]&&!t->p[P_EQ_G0+j]&&!rack_knob[k][j]&&!fx3_knob[k][j]&&!clean_knob[k][j]);
 assert(!t->p[P_ITYPE]&&!t->p[P_SLCR]&&!ae_mode[k]);
}
int main(int argc,char **argv){
 ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 assert(argc==2);FILE*f=fopen(argv[1],"rb");assert(f);
 assert(fread(proj_slot,sizeof proj_slot,1,f)==1&&fread(bk_ram,sizeof bk_ram,1,f)==1);fclose(f);
 bank_boot();assert(project_used(0));project_load(0);frame();
 assert(trk[0].p[P_E0]==DK_STD&&drum_kit_plays(trk[0].p[P_E0])==DK_STD);
 unsigned old_ids[NPAT]={0};uint32_t old_hash[NPAT]={0};
 for(unsigned k=0;k<6;k++)for(unsigned e=0;e<12;e++){
  unsigned id=ent_pat(k,e);assert(id<NPAT&&!old_ids[id]++&&!pat_read(id,bk_rec));old_hash[id]=fnv(2166136261u,bk_rec,BK_REC);
 }
 project_store_t old_slot=proj_slot[0];
 project_new();frame();
 assert(stress_song_import(0)==1);
 int rc=stress_song_import(1);printf("clean import rc=%d msg=%s\n",rc,ui.msg);fflush(stdout);assert(!rc);
 assert(project_used(0)&&project_used(1)&&!project_used(2));
 assert(!memcmp(&old_slot,&proj_slot[0],sizeof old_slot));
 bank_boot();project_load(1);frame();assert(song.g[G_BPM]==120&&arr_count()==6&&!song.g[G_MASTER_ON]);
 unsigned ids[NPAT]={0};
 for(unsigned k=0;k<6;k++){
  printf("track %u %s %s\n",k+1,ENGINES[trk[k].eng_req]->name,preset_get(ENGINES[trk[k].eng_req],trk[k].preset)->name);
  for(unsigned e=0;e<12;e++){
   unsigned id=ent_pat(k,e);assert(bank_used(k,e)&&id<NPAT&&!ids[id]++&&!old_ids[id]&&pool_len(id)==64);
   assert(!ent_go(k,e));unsigned notes=0;for(unsigned i=0;i<64;i++)notes+=trk[k].step[i].n||trk[k].step[i].hit;assert(notes>=4);dry(&trk[k],k);
  }
  assert(!ent_go(k,0));
 }
 puts("PASS clean 72 distinct parts, 36 x 128 steps, 6 tracks, factory mix, no FX");
 for(unsigned id=0;id<NPAT;id++)if(old_ids[id]){assert(!pat_read(id,bk_rec));assert(old_hash[id]==fnv(2166136261u,bk_rec,BK_REC));}
 puts("PASS original 72 pattern records and project bytes unchanged; two slots occupied, third free");
 unsigned seen=0,active=0,blocks=0,clip=0,peak=0;int32_t buf[CTL*2];
 FILE *raw=0;
 song.master_q12=4096;arr_play();frame();
 while(seen!=63 || ar.row!=0){
  mix_block(buf,CTL);if(++blocks%16==0)frame();
  if(ar.run&&song.playing){seen|=1u<<ar.row;for(unsigned k=0;k<6;k++)if(trk[k].peak)active|=1u<<k;}
  for(unsigned j=0;j<CTL*2;j++){unsigned a=buf[j]<0?-buf[j]:buf[j];if(a>peak)peak=a;if(a>=32767)clip++;}
  if(raw&&blocks<=20000)for(unsigned j=0;j<CTL*2;j++){int16_t v=clamp(buf[j],-32768,32767);fwrite(&v,2,1,raw);}
  assert(blocks<180000&&ar.run);
 }
 if(raw)fclose(raw);
 seq_stop();frame();assert(active==63);
 printf("PASS six arrangement sections, all tracks active: %u audio blocks; peak %u, clipped samples %u\n",blocks,peak,clip);
 assert(peak>0&&clip==0);
 project_load(0);frame();assert(trk[0].p[P_DIST]==100&&fx3_knob[0][3]==100);
 project_load(1);frame();dry(&trk[0],0);
 puts("PASS original stacked song and dry song load independently");return 0;
}
