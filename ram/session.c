// SPDX-License-Identifier: GPL-3.0-only
#include "fm1_host.h"
extern int friendly_tick(void);
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
extern int friendly_marker(uint32_t,uint8_t *);
enum { WHITE=0xffff, GREEN=0x5ff3, AMBER=0xfd60, CANCELLED=40, TIMER_FAILED=41 };
static void say(unsigned row,uint16_t color,const char *s){
    unsigned n=0;
    while(n<20 && s[n])++n;
    friendly_line(row,color,s,n);
}
static int hold_result(int rc){
    say(13,WHITE,"END IN 10 SECONDS");
    for(unsigned i=0;i<1000;i++)if(friendly_tick()<0)return TIMER_FAILED;
    return rc;
}
#ifndef SMK_PREVIEW
static void status(unsigned row,const char *s){say(row+2,WHITE,s);}
static struct probe volume;
static uint8_t scratch[PROBE_SIZE] __attribute__((aligned(4)));
#ifndef HOST_TEST
#include "fm1_time.h"
#include "fm1_usb.h"
static uint32_t start;
static uint32_t elapsed(void){return (fm1_ticks()-start)/(1000u*FM1_TICKS_PER_US);}
#else
static uint32_t elapsed(void){return 0;}
#endif
static int scan(uint32_t id){
#ifndef HOST_TEST
    uint32_t saved_clock=FM1_CLK_CON1;
    // Never take over a running timer with an incompatible configuration.
    if((FM1_T4_CON&1u) && ((FM1_T4_CON&255u)!=9u || FM1_T4_PRD!=0xffffffffu))
        return TIMER_FAILED;
    uint32_t con=FM1_T4_CON,cnt=FM1_T4_CNT,prd=FM1_T4_PRD;
    fm1_time_init();
    start=fm1_ticks();
#endif
    int r=friendly_fm1_usb(&volume,scratch,id,friendly_marker,status,elapsed);
#ifndef HOST_TEST
    FM1_CLK_CON1=(FM1_CLK_CON1&~3u)|(saved_clock&3u);
    if(!(con&1u)){FM1_T4_CON=0;FM1_T4_PRD=prd;FM1_T4_CNT=cnt;FM1_T4_CON=con;}
#endif
    return r;
}
#endif
int friendly_session(uint32_t id){
    for(unsigned i=0;i<15;i++)say(i,WHITE,"");
    say(0,GREEN,"FRIENDLY FM SWITCH");
    say(1,WHITE,"0.7 RAM TEST");
#ifdef SMK_PREVIEW
    (void)id;
    say(3,GREEN,"SMK-37 FAMILY");
    say(5,WHITE,"DISPLAY TEST ONLY");
    say(7,AMBER,"USB HOST OFF");
    return hold_result(0);
#else
    say(3,WHITE,"FM-1 ON BATTERY");
    say(5,WHITE,"DISCONNECT MAC");
    say(6,WHITE,"FIT POWERED USB");
    say(8,GREEN,"HOLD PLAY 1 SEC");
    say(9,AMBER,"REC TO CANCEL");
    say(11,WHITE,"60 SEC TIMEOUT");
    unsigned released=0,held=0;
    for(unsigned t=0;t<6000;t++){
        int k=friendly_tick();
        if(k<0)return TIMER_FAILED;
        if(k&8)return CANCELLED;
        if(released<20){released=k?0:released+1;continue;}
        if(k!=4){held=0;if(k)released=0;continue;}
        if(++held<100)continue;
        for(unsigned i=3;i<13;i++)say(i,WHITE,"");
        int result=scan(id);
        say(11,result?AMBER:GREEN,result==TIMER_FAILED?"TIMER BUSY":result_text(result));
        say(12,WHITE,"UNPLUG USB");
        return hold_result(result);
    }
    return CANCELLED;
#endif
}
