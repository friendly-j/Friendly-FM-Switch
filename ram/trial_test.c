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
static uint8_t pattern[32768],file[4096];
static char rows[15][21];
static unsigned first_write,senses,delay_count,warned;
static void fm1_delay_ms(unsigned ms){assert(ms==10 && writes==8);delay_count++;}
static void msc_select(void){}
static uint32_t boot_ms(void){return ticks*10;}
static void fm1_wdt_feed(void){}
static int usb_host_connected(void){return (mode!=12 || ticks<45) && !(mode==38 && delay_count==300);}
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    if(!strcmp(s,"NO SYNC - TEST ONLY"))warned=1;
    assert(row<15 && color && n==strlen(s) && n<=20);memcpy(rows[row],s,n+1);
}
int friendly_tick(void){
    ticks++;
    if(mode==37 || mode==1 || (mode==2 && ticks>=31))return 8;
    if(mode==3)return 1;
    if(mode==4 && ticks==230)return 0;
    if(mode==4 && ticks==231)return 8;
    if(mode==5)return -1;
    return ticks>30?1:0;
}
static void put(uint8_t *p,unsigned x){for(int i=0;i<4;i++)p[i]=(uint8_t)(x>>(8*i));}
static int out(const uint8_t *b,unsigned n){
    if(n==512){
        assert(op==42 && lba==TARGET+writes && writes<8 && ticks>=231 && visits==16 && syncs==1);
        for(unsigned i=0;i<512;i++)assert(b[i]==(uint8_t)~(20+73*i+31*writes));
        memcpy(file+512*writes,b,512);writes++;return mode==15?511:512;
    }
    assert(n==31);
    usb_cbw_t c;memcpy(&c,b,n);
    assert(c.dCBWSignature==CBW_SIGNATURE && c.dCBWTag==msc_tag && c.bCBWCBLength==(c.CBWCB[0]==3?6:10));
    const uint8_t *d=c.CBWCB;
    op=d[0];lba=0;
    for(int i=2;i<6;i++)lba=(lba<<8)|d[i];
    assert(c.bmCBWFlags==((op==40 || op==3)?128:0));
    if(op==53){
        assert(!lba && !c.dCBWDataTransferLength && writes==8*syncs && syncs<2);syncs++;
    }else if(op==3){
        assert(d[4]==18 && c.dCBWDataTransferLength==18 && !senses);senses++;
    }
    else{
        assert((op==40 || op==42) && c.dCBWDataTransferLength==512 && d[8]==1 && !d[7]);
        if(op==42){
            assert(lba==TARGET+writes && ticks>=231 && visits==16 && syncs==1);
            if(!writes)first_write=commands+1;
        }
    }
    return ++commands==stop?-1:31;
}
static int in(uint8_t *b,unsigned n){
    if(n==13){
        usb_csw_t cs={CSW_SIGNATURE,msc_tag,0,0};
        if(mode==13)cs.dCSWDataResidue=1;
        if(mode==14)cs.dCSWTag++;
        if(op==53){
            if((mode==16 && syncs==2) || mode==22 || mode==23 || mode==24 || mode>=31)cs.bCSWStatus=1;
            if(mode==25)return -3;
            if(mode==26)return -1;
            if(mode==27)cs.bCSWStatus=2;
            if(mode==28)cs.dCSWDataResidue=1;
            if(mode==29)cs.dCSWTag++;
            if(mode==30)return 12;
        }
        if(op==3 && (mode==23 || mode==31 || mode==33))cs.dCSWDataResidue=10;
        if(mode==18 && op==42)cs.dCSWDataResidue=1;
        memcpy(b,&cs,n);return 13;
    }
    if(op==3){
        assert(n==18);memset(b,0,n);
        if(mode==23){b[0]=0x72;b[1]=5;b[2]=0x24;return 8;}
        if(mode==31 || mode==33){b[0]=mode==31?0x72:0x73;b[1]=5;b[2]=0x20;return 8;}
        b[0]=mode==32?0x71:0x70;b[2]=mode==34?6:5;b[7]=mode==35?5:10;b[12]=0x20;
        if(mode==36)b[13]=1;
        return mode==24?6:18;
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
            memcpy(b+32,"WRITE20 BIN",11);b[43]=mode==7?33:32;
            put(b+58,mode==8?4:5);put(b+60,mode==9?4095:4096);
            if(mode==20)memcpy(b+64,b+32,32);
        }
    }else if(lba==FAT || lba==FAT+16384){
        for(unsigned i=2;i<=5;i++)put(b+4*i,0xfffffff);
        if(mode==10 && lba!=FAT)put(b+20,6);
    }else if(lba>=TARGET && lba<TARGET+8){
        visits++;memcpy(b,file+512*(lba-TARGET),512);
        if(mode==11 || (mode==19 && visits==16) || ((mode==17 || mode==39) && writes && lba==TARGET+7))b[511]^=1;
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
    for(unsigned i=0;i<4096;i++)file[i]=(uint8_t)(20+73*i+31*(i/512));
    memset(rows,0,sizeof rows);senses=delay_count=warned=0;
    ticks=commands=writes=syncs=visits=0;
    int r=friendly_usb_trial(CAP);
    trial_result(r);
    return r;
}
int main(void){
    FILE *f=fopen("drive/MBOOT/PROBE.BIN","rb");assert(f);
    assert(fread(pattern,1,sizeof pattern,f)==sizeof pattern);fclose(f);
    assert(!run() && writes==8 && syncs==2 && visits==24);
    unsigned total=commands,start=first_write;
    assert(!strcmp(rows[7],"4096 BYTES VERIFIED"));
    for(mode=1;mode<=30;mode++){
        int r=run();
        if(mode==22){
            assert(r==TRIAL_MAC_PENDING && writes==8 && syncs==1 && senses==1 && warned);
            assert(delay_count==500 && visits==24 && !strcmp(rows[8],"VERIFY ON MAC"));
            continue;
        }
        assert(r && writes==((mode==16 || mode==17)?8:(mode==15 || mode==18)?1:0));
        if(mode>=22)assert(r==SYNC_PRECHECK && !strcmp(rows[7],"NO WRITE SENT") && !ticks);
        if(mode==22 || mode==16)assert(!strcmp(rows[9],"SENSE 05 20 00"));
        if(mode==23)assert(!strcmp(rows[9],"SENSE 05 24 00"));
        if(mode==24)assert(!strcmp(rows[9],"NO SENSE DETAILS"));
        if(mode==25)assert(!strcmp(rows[8],"TIMEOUT"));
        if(mode==26)assert(!strcmp(rows[8],"STALL"));
        if(mode>=25)assert(!senses);
        if(mode==16)assert(r==SYNC_FAILED && !strcmp(rows[7],"CHECK FILE ON MAC"));
        if(mode==17)assert(r==VERIFY_FAILED);
        if(mode==19)assert(r==TARGET_CHANGED);
    }
    mode=0;
    for(stop=1;stop<=total;stop++){
        assert(run() && commands==stop && writes==(stop<=start?0:stop-start<8?stop-start:8));
    }
    stop=0;
    for(mode=31;mode<=39;mode++){
        int r=run();
        if(mode==31)assert(r==TRIAL_MAC_PENDING && writes==8 && warned && delay_count==500);
        else if(mode<=36)assert(r==SYNC_PRECHECK && !warned && !writes);
        else if(mode==37)assert(r==CANCEL_WRITE && warned && !writes);
        else assert(r==VERIFY_FAILED && writes==8 && !strcmp(rows[7],"CHECK FILE ON MAC"));
    }
    mode=22;
    assert(run()==TRIAL_MAC_PENDING);
    unsigned compat_total=commands;
    start=first_write;
    for(stop=1;stop<=compat_total;stop++){
        int r=run();
        assert(r && r!=TRIAL_MAC_PENDING && commands==stop && writes==(stop<=start?0:stop-start<8?stop-start:8));
    }
    printf("PASS normal and unsupported sync, 39 scenarios, %u command interruptions, no retries\n",total+compat_total);
}
