#include <assert.h>
static int update_ok=1,formats,reboots,format_result=1;
static int fg_format_store(void){formats++;return format_result;}
static void fm1_reboot(void){reboots++;}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
static int32_t out[CTL*2];
static void blocks(unsigned n){while(n--)mix_block(out,CTL);}
static unsigned page(unsigned fam,unsigned id){for(unsigned i=0;i<NPAGES;i++)if(PAGES[i].fam==fam&&PAGES[i].id[0]==id)return i;assert(0);return 0;}
static void visit(unsigned p){ui.home=0;ui.page=p;page_entered();frame();}
static void chord(unsigned ms){btn_down(B_OCTDN);btn_down(B_OCTUP);frame();frames(ms);btn_up(B_OCTDN);frame();btn_up(B_OCTUP);frame();}
static void mode(void){btn_down(B_LFO);frame();frames(1600);btn_up(B_LFO);frame();}
static void note(step_t*s,unsigned n){step_clear(s);s->n=1;s->note[0]=n;s->vel=100;s->time=ST_NOTE;}
int main(void){
 ui_power_on();frame();bank_boot();project_new();blocks(30);
 for(unsigned k=0;k<NPART;k++)assert(LEVEL_DB_X10(trk[k].p[P_LEVEL])==0);
 assert(fg_mix_trim);puts("PASS new project six 0 dB faders with internal trim");
 track_select(0);track_t*t=TSEL;assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,0);blocks(30);
 unsigned en=page(FAM_ENV,P_ATK);groove_advanced=0;assert(page_visible(en));visit(en);
 t->p[P_ATK]=80;t->p[P_REL]=20;chord(64);assert(t->p[P_ATK]==0&&t->p[P_REL]==110);puts("PASS OMNI ENV1 page reset");
 t->p[P_ATK]=60;t->p[P_DEC]=0;t->p[P_SUS]=64;t->p[P_REL]=20;
 input_on(t,60,100);blocks(1);voice_t*v=0;for(unsigned j=0;j<NVOICE;j++)if(t->v[j].active&&t->v[j].note==60)v=&t->v[j];
 assert(v&&v->s[1]<(1<<24));int32_t e=v->s[1];blocks(10);assert(v->s[1]>e);input_off(t,60);blocks(3000);assert(!v->active);puts("PASS OMNI custom ADSR attack and release");
 groove_advanced=1;unsigned pro=NPAGES;for(unsigned i=0;i<NPAGES;i++)if(page_visible(i)&&!groove_visible(&PAGES[i])&&PAGES[i].fam==FAM_EDIT){pro=i;break;}assert(pro<NPAGES);
 visit(pro);assert(ui.page==pro);mode();assert(!groove_advanced&&!ui.home&&ui.page==pro);mode();assert(groove_advanced&&!ui.home&&ui.page==pro);puts("PASS LFO retains PRO-only page through LIVE and PRO");
 visit(page(FAM_ARP,P_AMODE));t->p[P_AMODE]=1;t->p[P_AHOLD]=1;chord(64);assert(t->p[P_AMODE]==TP[P_AMODE].def&&t->p[P_AHOLD]==1);visit(page(FAM_ARP,P_ASWING));chord(64);assert(t->p[P_AHOLD]==TP[P_AHOLD].def);puts("PASS ARP page default values");
 go_home();groove_advanced=0;ui.home_scope=0;frame();
 t->p[P_SLEN]=64;for(unsigned j=0;j<64;j++)note(t->step+j,60);
 chord(64);unsigned n=0;for(unsigned j=0;j<64;j++)n+=t->step[j].n;assert(n==48);
 chord(4100);unsigned nn=0;for(unsigned j=0;j<64;j++)nn+=t->step[j].n;assert(n==nn);
 chord(2100);assert(seq_is_empty(t));assert(t->p[P_SLEN]==64);puts("PASS OCT short, 2 s all track, 4 s no destructive action");
 // Clear-all with other tracks populated, preserve mixer and sound.
 for(unsigned k=0;k<NPART;k++){note(trk[k].step,60+k);trk[k].p[P_SLEN]=32;trk[k].p[P_LEVEL]=100+k;}
 track_clear_project();printf("clear result %s\n",ui.msg);for(unsigned k=0;k<NPART;k++){assert(seq_is_empty(trk+k));assert(trk[k].p[P_SLEN]==32);assert(trk[k].p[P_LEVEL]==100+k);}
 puts("PASS all tracks clear without resetting levels or lengths");
 // A held subset of a recorded chord must not keep released pitches alive.
 track_select(0);t=TSEL;t->p[P_SLEN]=64;t->p[P_DIR]=DIR_FWD;t->p[P_VOICE]=V_POLY;t->p[P_AMODE]=0;
 track_defaults_steps(t);note(t->step,60);t->step[0].n=3;t->step[0].note[1]=64;t->step[0].note[2]=67;
 t->rh_n=1;t->rh_note[0]=67;t->rh_start=0;t->rh_ties=0;rec_mix[0]=0;song.rec=1;
 rec_hold(t,1,64);assert(t->step[1].n==1&&t->step[1].note[0]==67&&step_ties(t->step+1)==1);
 song.rec=0;t->rh_n=0;puts("PASS partial chord release only ties the still-held pitch");
 flash_ok=1;fg_reset_storage();assert(formats==1&&reboots==1);update_ok=0;fg_reset_storage();assert(formats==1);puts("PASS factory reset available with saves enabled, unknown flash rejected");
 return 0;
}
