// SPDX-License-Identifier: GPL-3.0-only
#include "probe.h"
#ifdef USB_TRIAL
#include "trial_pattern.h"
#endif
extern int friendly_tick(void);
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
extern int friendly_capacity(uint32_t (*now)(void),uint32_t *);
#define LINE(row,text) friendly_line(row,0xffff,text,sizeof(text)-1)
#ifndef HOST_TEST
#include "fm1_time.h"
#include "fm1_usb.h"
static uint32_t start;
#ifdef USB_TRIAL
// Accumulate intervals across a hardware counter wrap during long trials.
static uint32_t last_tick,total_ms,fraction;
static uint32_t elapsed(void){
    uint32_t now=fm1_ticks(),span=(now-last_tick)+fraction;
    last_tick=now;
    total_ms+=span/(1000u*FM1_TICKS_PER_US);
    fraction=span%(1000u*FM1_TICKS_PER_US);
    return total_ms;
}
#else
static uint32_t elapsed(void){return (fm1_ticks()-start)/(1000u*FM1_TICKS_PER_US);}
#endif
static int detect(uint32_t *blocks){
    uint32_t con=FM1_T4_CON,cnt=FM1_T4_CNT,prd=FM1_T4_PRD,clk=FM1_CLK_CON1;
    if((con&1u) && ((con&255u)!=9u || prd!=0xffffffffu))return 41;
    fm1_time_init();
    start=fm1_ticks();
    // Verify the timer advances before any host delay loop.
    if(friendly_tick()<0 || start==fm1_ticks()){
        if(!(con&1u)){FM1_T4_CON=0;FM1_T4_PRD=prd;FM1_T4_CNT=cnt;FM1_T4_CON=con;}
        return 41;
    }
#ifdef USB_TRIAL
    last_tick=start;total_ms=fraction=0;
#endif
    int result=friendly_capacity(elapsed,blocks);
    FM1_CLK_CON1=(FM1_CLK_CON1&~3u)|(clk&3u);
    if(!(con&1u)){FM1_T4_CON=0;FM1_T4_PRD=prd;FM1_T4_CNT=cnt;FM1_T4_CON=con;}
    return result;
}
#endif
int friendly_session(uint32_t id){
    if(id!=0x856014 && id!=0xb36014)return 33;
#ifdef USB_TRIAL
    LINE(0,"FM-1 USB WRITE TEST");
    LINE(2,"WRITE22.BIN ONLY");
#elif defined(FAT_TRIAL)
    LINE(0,"FM-1 FAT32 TEST");
    LINE(2,"READ ONLY PROBE.BIN");
#else
    LINE(0,"FM-1 USB DETECT 2");
    LINE(2,"CAPACITY ONLY");
#endif
    LINE(4,"DISCONNECT MAC");
    LINE(5,"FIT POWERED USB");
    LINE(7,"THEN PRESS OCT+");
    LINE(10,"REC CANCEL");
    LINE(12,"60 SECOND TIMEOUT");
    // Cannot sense the cable swap. Require two deliberate actions with releases.
    unsigned armed=0,up=0,hold=0;
    for(unsigned t=0;t<6000;t++){
        int k=friendly_tick();
        if(k<0)return k==-2?43:41;
        if(k&8)return 40;
        if(up<20){up=k?0:up+1;continue;}
        if(!armed && k==2){
            armed=1;up=0;
            LINE(7,"MAC UNPLUGGED?");
            LINE(8,"HOLD PLAY 1 SEC");
            continue;
        }
        if(!armed || k!=4){hold=0;if(k)up=0;continue;}
        if(++hold<100)continue;
        for(unsigned i=2;i<14;i++)LINE(i,"");
        LINE(3,"STARTING USB HOST");
        LINE(4,"WAITING FOR SIGNAL");
        uint32_t blocks=0;
        int result=detect(&blocks);
        LINE(3,"USB HOST OFF");
        if(!result){
#ifdef USB_TRIAL
            LINE(5,"USB TEST OK");
#elif defined(FAT_TRIAL)
            LINE(5,"FAT32 READ OK");
#else
            LINE(5,"DRIVE DETECTED");
#endif
            char label[]="0000000 MIB";
            uint32_t mib=blocks/2048;
            for(unsigned i=7;i;){label[--i]=(char)('0'+mib%10);mib/=10;}
            friendly_line(6,0x07e0,label,sizeof label-1);
        }else if(result==TIMEOUT)LINE(5,"USB TIMEOUT");
        else if(result==HUB_ERROR)LINE(5,"USB HOST ERROR");
        else if(result==41){LINE(4,"");LINE(5,"TIMER ERROR");}
#ifdef USB_TRIAL
        else if(result==TRIAL_MAC_PENDING)LINE(5,"READBACK ONLY");
        else LINE(5,"USB TEST STOPPED");
#elif defined(FAT_TRIAL)
        else if(blocks && result!=BAD_MEDIA)LINE(5,"FILE CHECK FAILED");
        else LINE(5,"CHECK MEDIA");
#else
        else LINE(5,"BAD CAPACITY");
#endif
        LINE(10,"UNPLUG SPLITTER");
        LINE(12,"60 SEC TO EXIT");
        for(unsigned i=0;i<6000;i++)if(friendly_tick()<0)return 41;
        return result;
    }
    return 40;
}
