#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(void){ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();track_select(0);track_t*t=&trk[0];assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,0);song.master_q12=4096;int32_t out[CTL*2],b[CTL];for(unsigned i=0;i<80;i++)mix_block(out,CTL);trk_note_on(t,60,100);unsigned max=0,sum=0;for(unsigned j=0;j<40;j++){for(unsigned i=0;i<60+j;i++)track_render(t,b,CTL);int32_t last=b[CTL-1];trk_note_on(t,60,100);track_render(t,b,CTL);unsigned d=abs(b[0]-last);sum+=d;if(d>max)max=d;}printf("retrigger 40: max %u mean %u\n",max,sum/40);assert(max<250);}
