/* Write a genuine Beta 6.2 stress project and pattern pool before applying Beta 7. */
#include <assert.h>
static int update_ok=1;static int fg_format_store(void){return 0;}static void fm1_reboot(void){}
#define FG_AUTOSAVE_TEST 1
#include "host_ui.inc"
#include "chain_simple.c"
#define stress_song_import old_stress_song_import
#include "../stress61/stress_song.inc"
#undef stress_song_import
int main(int argc,char **argv){
 assert(argc==2);ui_power_on();frame();bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;
 assert(NENGINES==16&&!old_stress_song_import(0)&&project_used(0));
 FILE*f=fopen(argv[1],"wb");assert(f);assert(fwrite(proj_slot,sizeof proj_slot,1,f)==1&&fwrite(bk_ram,sizeof bk_ram,1,f)==1);fclose(f);
 puts("PASS actual Beta 6.2 stress project saved for compatibility test");return 0;
}
