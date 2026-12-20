// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "probe.h"
#define HOST_TEST
enum { UHOST_ERROR=5,UHOST_MSC_READY=3 };
static struct {int state,last_err;} uhost;
static unsigned tick,mode,off,entered,reported,after;
static uint32_t ms;
static uint32_t (*boot_ms)(void);
static uint32_t now(void){return ms;}
static int ep0buf[17];
static void fm1_usb_off(void){off++;}
static void fm1_wdt_feed(void){}
static void fm1_delay_ms(unsigned n){ms+=n;}
static void usb_host_init(int *p){assert(p==ep0buf&&off==1&&boot_ms==now);entered++;uhost.state=0;}
static int usb_host_connected(void){return mode!=7;}
static void usb_host_poll(uint32_t t){assert(t==ms);uhost.state=mode==8?UHOST_ERROR:UHOST_MSC_READY;}
static int usb_host_read_capacity(uint32_t *blocks,uint32_t *bytes){
    *blocks=mode==9?0:125829120;*bytes=mode==10?4096:512;return mode==11;
}
#include "capacity.inc"
void detect_report(int result,int detail,uint32_t sectors,uint32_t bytes){
    (void)detail;assert(!boot_ms && off==2);reported++;
    if(!result)assert(sectors==125829120 && bytes==512);
}
static int detect(uint32_t *blocks){return friendly_capacity(now,blocks);}
#include "detect.c"
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n==strlen(s) && n<=20);
    if(!strcmp(s,"USB HOST OFF")){assert(off==2);after++;}
    if(!strcmp(s,"DRIVE DETECTED"))assert(mode==6);
    if(row==6 && n)assert(mode==6 && !strcmp(s,"0061440 MIB"));
}
int friendly_tick(void){
    tick++;
    if(mode==13)return -2;
    if(mode==0)return 0;
    if(mode==1)return 4;
    if(mode==2)return tick<=20?0:4;
    if(mode==3)return -1;
    if(tick<=20)return 0;
    if(tick==21)return 2;
    if(mode==4)return 4;
    if(tick<=41)return 0;
    if(mode==5 && tick==141)return 12;
    if(mode==12 && tick>=141)return 0;
    return 4;
}
int main(void){
    assert(friendly_session(0)==33 && !entered);
    int expected[]={40,40,40,41,40,40,0,TIMEOUT,HUB_ERROR,BAD_MEDIA,BAD_MEDIA,BAD_MEDIA,40,43};
    for(mode=0;mode<sizeof expected/sizeof *expected;mode++){
        off=entered=reported=after=tick=0;ms=0xffffff00u;
        assert(friendly_session(0x856014)==expected[mode]);
        assert(entered==(mode>=6 && mode<=11));
        assert(off==2*entered && reported==entered && after==entered);
        if(entered)assert(tick==3141);
    }
    puts("PASS capacity test: arming, cancellation, timer wrap, no drive, hub error, capacity and teardown");
}
