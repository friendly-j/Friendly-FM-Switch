// SPDX-License-Identifier: GPL-3.0-only
// Sparse RAM disk and mock bulk transport. No physical USB access.
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "probe.h"
#include "usb_status.h"
enum { BASE=2048, FAT=BASE+32, DATA=FAT+32768, TARGET=DATA+192, CAP=58674*2048,
       UHOST_MSC_READY=3,CBW_SIGNATURE=0x43425355,CSW_SIGNATURE=0x53425355 };
typedef struct __attribute__((packed)) {
    uint32_t dCBWSignature,dCBWTag,dCBWDataTransferLength;
    uint8_t bmCBWFlags,bCBWLUN,bCBWCBLength,CBWCB[16];
} usb_cbw_t;
typedef struct __attribute__((packed)) {
    uint32_t dCSWSignature,dCSWTag,dCSWDataResidue;
    uint8_t bCSWStatus;
} usb_csw_t;
static struct {unsigned state,sector_size,max_packet,lun,capacity;} uhost={3,512,64,0,CAP};
static unsigned msc_tag,ticks,commands,writes,syncs,mode,lba,op,stop,visits;
static uint8_t pattern[32768],file[512];
static void msc_select(void){}
static uint32_t boot_ms(void){return ticks*10;}
static void fm1_wdt_feed(void){}
static int usb_host_connected(void){return mode!=12 || ticks<45;}
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n==strlen(s) && n<=20);
}
int friendly_tick(void){
    ticks++;
    if(mode==1 || (mode==2 && ticks>=31))return 8;
    if(mode==3)return 1;
    if(mode==4 && ticks==230)return 0;
    if(mode==4 && ticks==231)return 8;
    if(mode==5)return -1;
    return ticks>30?1:0;
}
static void put(uint8_t *p,unsigned x){for(int i=0;i<4;i++)p[i]=(uint8_t)(x>>(8*i));}
static int out(const uint8_t *b,unsigned n){
    if(n==512){
        assert(op==42 && lba==TARGET && ++writes==1 && ticks>=231 && visits==2);
        for(unsigned i=0;i<512;i++)assert(b[i]==(uint8_t)~(19+73*i));
        memcpy(file,b,512);return mode==15?511:512;
    }
    assert(n==31);
    usb_cbw_t c;memcpy(&c,b,n);
    assert(c.dCBWSignature==CBW_SIGNATURE && c.dCBWTag==msc_tag && c.bCBWCBLength==10);
    const uint8_t *d=c.CBWCB;
    op=d[0];lba=0;
    for(int i=2;i<6;i++)lba=(lba<<8)|d[i];
    assert(c.bmCBWFlags==(op==40?128:0));
    if(op==53){assert(!lba && !c.dCBWDataTransferLength && writes==1 && ++syncs==1);}
    else{
        assert((op==40 || op==42) && c.dCBWDataTransferLength==512 && d[8]==1 && !d[7]);
        if(op==42)assert(lba==TARGET && ticks>=231 && visits==2);
    }
    return ++commands==stop?-1:31;
}
static int in(uint8_t *b,unsigned n){
    if(n==13){
        usb_csw_t cs={CSW_SIGNATURE,msc_tag,0,0};
        if(mode==13)cs.dCSWDataResidue=1;
        if(mode==14)cs.dCSWTag++;
        if(mode==16 && op==53)cs.bCSWStatus=1;
        if(mode==18 && op==42)cs.dCSWDataResidue=1;
        memcpy(b,&cs,n);return 13;
    }
    assert(n==512 && op==40);
    memset(b,0,512);
    if(!lba){
        b[510]=85;b[511]=170;b[450]=12;put(b+454,BASE);put(b+458,CAP-BASE);
    }else if(lba==BASE){
        b[510]=85;b[511]=170;b[0]=235;b[12]=2;b[13]=64;b[14]=32;b[16]=2;b[21]=248;
        put(b+32,CAP-BASE);put(b+36,16384);put(b+44,2);
    }else if(lba==DATA){
        memcpy(b,"MBOOT      ",11);b[11]=16;put(b+26,3);
    }else if(lba==DATA+64){
        memcpy(b,"PROBE   BIN",11);b[11]=32;put(b+26,4);put(b+28,32768);
        if(mode!=6){
            memcpy(b+32,"WRITE19 BIN",11);b[43]=mode==7?33:32;
            put(b+58,mode==8?4:5);put(b+60,mode==9?513:512);
            if(mode==20)memcpy(b+64,b+32,32);
        }
    }else if(lba==FAT || lba==FAT+16384){
        for(unsigned i=2;i<=5;i++)put(b+4*i,0xfffffff);
        if(mode==10 && lba!=FAT)put(b+20,6);
    }else if(lba==TARGET){
        visits++;memcpy(b,file,512);
        if(mode==11 || (mode==19 && visits==2) || (mode==17 && writes))b[511]^=1;
        if(mode==21)return 511;
    }else{
        assert(lba>=DATA+128 && lba<TARGET);
        memcpy(b,pattern+512*(lba-DATA-128),512);
    }
    return 512;
}
#define MSC_BULK_OUT(ep,b,n) out(b,n)
#define MSC_BULK_IN(ep,b,n) in(b,n)
#include "trial.inc"
static int run(void){
    for(unsigned i=0;i<512;i++)file[i]=(uint8_t)(19+73*i);
    ticks=commands=writes=syncs=visits=0;
    int r=friendly_usb_trial(CAP);
    trial_result(r);
    return r;
}
int main(void){
    FILE *f=fopen("drive/MBOOT/PROBE.BIN","rb");assert(f);
    assert(fread(pattern,1,sizeof pattern,f)==sizeof pattern);fclose(f);
    assert(!run() && writes==1 && syncs==1 && visits==3);
    unsigned total=commands;
    for(mode=1;mode<=21;mode++){
        int r=run();
        assert(r && writes==(mode>=15 && mode<=18));
        if(mode==16)assert(r==SYNC_FAILED);
        if(mode==17)assert(r==VERIFY_FAILED);
        if(mode==19)assert(r==TARGET_CHANGED);
    }
    mode=0;
    for(stop=1;stop<=total;stop++){
        assert(run() && commands==stop && writes==(stop>total-2));
    }
    printf("PASS single USB block, 21 faults and cancellation cases, %u command interruptions, no retries\n",total);
}
