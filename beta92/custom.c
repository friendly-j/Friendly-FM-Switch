#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
int main(void){
 ui_power_on();frame();bank_boot();project_new();frame();go_home();track_select(0);
 track_t*t=TSEL;assert(!set_engine_of(t,ENGI_OMNI));apply_preset_to(t,0);
 t->p[P_ATK]=65;t->p[P_E5]=42;t->p[P_REV]=96;rack_knob[0][0]=44;custom_save();printf("%s\n",ui.msg);
 assert(custom_slot(ENGI_OMNI,0)<UP_SLOTS);
 track_select(1);t=TSEL;assert(!set_engine_of(t,ENGI_OMNI));assert(custom_load(ENGI_OMNI,0));
 assert(t->p[P_ATK]==65&&t->p[P_E5]==42&&t->p[P_REV]==96&&rack_knob[1][0]==44);
 puts("PASS custom preset save persists envelope, engine setting and FX across tracks");
 unsigned env=0;for(unsigned j=0;j<NPAGES;j++)if(PAGES[j].id[0]==P_ATK&&PAGES[j].fam==FAM_ENV)env=j;
 t->p[P_ATK]=99;oct_fx_reset(PAGES+env);assert(t->p[P_ATK]==65);
 custom_factory();assert(t->p[P_ATK]==0);puts("PASS restore saved default on current page and restore factory separately");
 return 0;
}
