// SPDX-License-Identifier: MIT
// Synthetic USB host boundary. No OS device or USB APIs.
#include "probe.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define UHOST_ERROR 5
#define UHOST_MSC_READY 3
static struct {int state;int8_t last_err;uint8_t dev_class;} uhost;
static uint8_t usb_hub_mounted,usb_hub_msc_count,ep0buf[64];
static uint8_t pkg[2097152];
static unsigned pkgsize,expected_dir,folder_test;
static unsigned clock_ms,dev,scenario,read_count,drop;
static uint8_t pattern[PROBE_SIZE],ram[PROBE_SIZE];
static unsigned boot_ms(void){return clock_ms;}
static void fm1_wdt_feed(void){}
static unsigned off_calls;
static void fm1_usb_off(void){off_calls++;}
static void fm1_delay_ms(unsigned n){clock_ms+=n;}
static void usb_host_init(void *x){
    (void)x;dev=0;uhost.state=0;read_count=0;
    usb_hub_mounted=scenario==1?255:0;
    usb_hub_msc_count=scenario==1?0:2;
}
static int usb_host_connected(void){return scenario!=2;}
static void usb_host_poll(unsigned x){(void)x;uhost.state=scenario==3?UHOST_ERROR:UHOST_MSC_READY;}
static int usb_hub_mount_msc_idx(uint8_t i){assert(i==1);dev=i;return 0;}
static int msc_init_device(void){return 0;}
static int usb_host_read_capacity(uint32_t *cap,uint32_t *ss){*cap=75000;*ss=scenario==4?4096:512;return 0;}
static void put(uint8_t *b,uint32_t v){for(int k=0;k<4;k++)b[k]=(uint8_t)(v>>(8*k));}
static int usb_host_read_sectors(uint32_t l,uint8_t*b,uint32_t n){
    assert(l<75000 && n==1);memset(b,0,512);
    if(++read_count==drop)return -1;
    if(dev==0 && scenario!=1 && scenario!=13)return 0; // first reader has no FAT volume
    unsigned base=scenario==1?0:2048;
    if(!l && base){b[450]=scenario==5?7:12;put(b+454,base);put(b+458,scenario==6?90000:70000);b[510]=85;b[511]=170;return 0;}
    if(l==base){
        b[0]=235;b[12]=2;b[13]=scenario==7?3:1;b[14]=32;b[16]=2;
        put(b+32,70000);put(b+36,550);put(b+44,2);b[510]=85;b[511]=170;return 0;
    }
    if(l>=base+32&&l<base+582){
        for(unsigned i=0;i<128;i++){
            unsigned c=(l-base-32)*128+i;
            uint32_t v=0xfffffff;
            if(c>=200 && c<200+(pkgsize+511)/512-1)v=c+1;
            if(folder_test && c>=3000 && c<3007)v=c+1;
            if(c==5 && folder_test)v=folder_test==3?5:7;
            if(c==2)v=scenario==11?2:4;
            if(c>=10&&c<136)v=c+2;
            if(c==12 && scenario==10)v=0xfffffff;
            if(c==136 && scenario==12)v=10;
            put(b+4*i,v);
        }
        return 0;
    }
    unsigned c=l-base-1132+2;
    if(c==2){memset(b,229,512);return 0;}
    if(c==4){memcpy(b,"MBOOT      ",11);b[11]=16;b[26]=3;return 0;}
    if(c==3){
        if(scenario==8 || (scenario==13 && dev==0))return 0;
#ifdef RAM_BROWSER
        if(scenario==18){
            memcpy(b+32,"SKTEST  BIN",11);b[43]=32;put(b+58,200);put(b+60,pkgsize);
        }else
#endif
        if(pkgsize){
            memcpy(b+32,"FM1        ",11);b[43]=16;b[58]=5;
            memcpy(b+64,"SMK37      ",11);b[75]=16;b[90]=6;
        }
        memcpy(b,"PROBE   BIN",11);b[11]=32;b[26]=10;put(b+28,scenario==9?32769:32768);return 0;
    }
    if(folder_test && c==5){
        memset(b,229,512);
        memcpy(b,"HIDDEN  FWS",11);b[11]=2;
        memcpy(b+32,"SYSTEM  FWS",11);b[43]=4;
        memcpy(b+64,"FOLDER  FWS",11);b[75]=16;
        memcpy(b+96,"OTHER   TXT",11);b[107]=32;
        return 0;
    }
    if(folder_test && c==7){
        unsigned n=folder_test==2?9:folder_test==4?0:3;
        for(unsigned i=0;i<n;i++){
            uint8_t *e=b+i*32;
            memcpy(e,"SAMPLE01FWS",11);e[7]+=(uint8_t)i;e[11]=32;
            put(e+26,i==0?3000:i==1?3004:200);
            put(e+28,pkgsize);
        }
        return 0;
    }
    if(folder_test && c>=3000 && c<3008){
        memcpy(b,pkg+512*(c%4),512);
        if(c==3000)b[0]^=1;
        else if(c==3004)b[47]='X'+1;
        return 0;
    }
    if(c==5||c==6){
        assert(c==expected_dir);
        memcpy(b,"CHECK   FWS",11);b[11]=32;b[26]=200;put(b+28,pkgsize);return 0;
    }
    if(c>=200 && (c-200)*512<pkgsize){memcpy(b,pkg+(c-200)*512,512);return 0;}
    assert(c>=10 && c<=136 && !(c%2));memcpy(b,pattern+512*((c-10)/2),512);
    if(scenario==14 && c==136)b[511]^=1;
    return 0;
}
#include "modd_probe.inc"
int main(void){
    FILE *f=fopen("drive/MBOOT/PROBE.BIN","rb");assert(f);
    assert(fread(pattern,1,sizeof pattern,f)==sizeof pattern);assert(fgetc(f)==EOF);fclose(f);
    int expected[]={0,0,TIMEOUT,HUB_ERROR,BAD_MEDIA,BAD_FAT,BAD_MEDIA,BAD_FAT,NOT_FOUND,BAD_LENGTH,BAD_CHAIN,BAD_CHAIN,BAD_CHAIN,0,BAD_DATA};
    struct probe p={0};
    for(scenario=0;scenario<sizeof expected/sizeof *expected;scenario++){
        int result=switch_probe(&p,ram,0);
        if(result!=expected[scenario])printf("Scenario %u got %d expected %d\n",scenario,result,expected[scenario]);
        assert(result==expected[scenario]);
        if(!result){assert(dev==(scenario==1?0:1));assert(p.bytes==PROBE_SIZE&&!memcmp(ram,pattern,PROBE_SIZE));}
    }
    scenario=0;assert(!switch_probe(&p,ram,0));unsigned total=read_count;
    for(unsigned i=1;i<=total;i++){
        drop=i;assert(switch_probe(&p,ram,0)==IO_FAIL);
        drop=0;assert(!switch_probe(&p,ram,0));assert(!memcmp(ram,pattern,PROBE_SIZE));
    }
    printf("PASS: 15 scenarios, %u read failures and %u successful fresh retries\n",total,total);return 0;
}
