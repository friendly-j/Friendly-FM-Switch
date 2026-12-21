// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "probe.h"
#define HOST_TEST
enum { UHOST_ERROR=5,UHOST_MSC_READY=3 };
static struct {int state,last_err,dev_class;} uhost;
static char rows[15][21];
static unsigned tick,mode,off,entered,reported,after;
static uint32_t ms;
static uint32_t (*boot_ms)(void);
static uint32_t now(void){return ms;}
static int ep0buf[17];
static void fm1_usb_off(void){off++;}
static void fm1_wdt_feed(void){}
static void fm1_delay_ms(unsigned n){ms+=n;}
static void usb_host_init(int *p){assert(p==ep0buf&&off==1&&boot_ms==now);entered++;uhost.state=0;uhost.last_err=0;uhost.dev_class=0;}
#ifdef FAT_TRIAL
#include "fat_disk.inc"
#else
#define TEST_BLOCKS 125829120
static int usb_host_connected(void){return mode!=7;}
#endif
static void usb_host_poll(uint32_t t){assert(t==ms);if(mode==14)return;
    uhost.state=mode==8?UHOST_ERROR:UHOST_MSC_READY;
    if(mode==8){uhost.last_err=-6;uhost.dev_class=9;}}
static int usb_host_read_capacity(uint32_t *blocks,uint32_t *bytes){
    *blocks=mode==9?0:TEST_BLOCKS;*bytes=mode==10?4096:512;return mode==11;
}
#include "capacity.inc"
void detect_report(int result,int detail,uint32_t sectors,uint32_t bytes){
    (void)detail;assert(!boot_ms && off==2);reported++;
    if(!result)assert(sectors==TEST_BLOCKS && bytes==512);
}
static int detect(uint32_t *blocks){return friendly_capacity(now,blocks);}
#include "detect.c"
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n==strlen(s) && n<=20);
    assert(strspn(s," -./:<>+?0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")==n);
    memcpy(rows[row],s,n+1);
    if((row==7||row==8) && n && entered)assert(off==2);
    if(!strcmp(s,"USB HOST OFF")){assert(off==2);after++;}
    if(!strcmp(s,"DRIVE DETECTED"))assert(mode==6);
#ifdef FAT_TRIAL
    if(row==6 && n)assert((mode==6||mode==23) && !strcmp(s,"0058674 MIB"));
#else
    if(row==6 && n)assert(mode==6 && !strcmp(s,"0061440 MIB"));
#endif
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
    int expected[]={40,40,40,41,40,40,0,TIMEOUT,HUB_ERROR,BAD_MEDIA,BAD_MEDIA,BAD_MEDIA,40,43,TIMEOUT};
    for(mode=0;mode<sizeof expected/sizeof *expected;mode++){
        memset(rows,0,sizeof rows);off=entered=reported=after=tick=0;ms=0xffffff00u;
        assert(friendly_session(0x856014)==expected[mode]);
        assert(entered==((mode>=6 && mode<=11)||mode==14));
        assert(off==2*entered && reported==entered && after==entered);
        if(entered)assert(tick==6141 && !strcmp(rows[10],"UNPLUG SPLITTER"));
        if(mode==8)assert(!strcmp(rows[7],"HOST CODE -6") && !strcmp(rows[8],"HUB DISCOVERY"));
        if(mode==7)assert(!strcmp(rows[8],"NO USB SIGNAL"));
        if(mode==14)assert(!strcmp(rows[8],"NO DISK READY"));
        if(mode>=9 && mode<=11)assert(!strcmp(rows[8],"CAPACITY CHECK"));
    }
#ifdef FAT_TRIAL
    assert(!memcmp(fat_scratch,pattern,PROBE_SIZE));
    const char *labels[]={"MBOOT MISSING","PROBE.BIN MISSING","WRONG FILE SIZE","BAD FAT CHAIN",
        "DATA MISMATCH","SECTOR READ ERROR","READ TIMEOUT","FAT32 NOT FOUND","32 KIB VERIFIED"};
    int results[]={NOT_FOUND,NOT_FOUND,BAD_LENGTH,BAD_CHAIN,BAD_DATA,IO_FAIL,IO_FAIL,BAD_FAT,0};
    for(mode=15;mode<=23;mode++){
        memset(rows,0,sizeof rows);off=entered=reported=after=tick=reads=0;ms=0xffffff00u;
        assert(friendly_session(0x856014)==results[mode-15]);
        assert(off==2 && reported==1 && after==1 && reads<=69);
        assert(!strcmp(rows[8],labels[mode-15]));
        if(mode==19)assert(!strcmp(rows[9],"MATCHED 32767 BYTES"));
        if(mode==23)assert(reads==69 && !strcmp(rows[9],"MATCHED 32768 BYTES"));
    }
    puts("PASS FAT32 file check, errors, timeout, disconnect and recovery");
#endif
    assert(!strcmp(failed_step(-6,0),"DISK INTERFACE"));
    assert(!strcmp(failed_step(-9,0),"BUS RESET"));
    assert(!strcmp(failed_step(-16,0),"DISK STARTUP"));
    for(int code=-128;code<=127;code++){
        char want[21];
        snprintf(want,sizeof want,"HOST CODE %d",code);
        show_host_error((int8_t)code,0);
        assert(!strcmp(rows[7],want) && rows[8][0]);
    }
    puts("PASS signed host codes, failure stages and connection states");
    puts("PASS capacity test: arming, cancellation, timer wrap, no drive, hub error, capacity and teardown");
}
