// SPDX-License-Identifier: GPL-3.0-only
#include "trial_pattern.h"
#include "trial_bot.inc"
extern int friendly_tick(void);
extern int trial_target(struct probe *,uint32_t *);
static struct probe trial_volume;
static uint8_t trial_scratch[PROBE_SIZE] __attribute__((aligned(4)));
static uint32_t trial_start,write_ms,read_ms;
static void show_ms(unsigned row,char *label,uint32_t n){
    for(unsigned k=11;k>6;){label[--k]=(char)('0'+n%10);n/=10;}
    usb_text(row,label);
}
static int trial_read(uint32_t lba,uint8_t *buf){
    fm1_wdt_feed();
    if((uint32_t)(boot_ms()-trial_start)>=60000)return -1;
    return trial_command(0x28,lba,buf);
}
static int prepare_trial(uint32_t blocks,uint32_t *target){
    trial_start=boot_ms();
    int r=probe_run(&trial_volume,trial_read,blocks,trial_scratch);
    return r?r:trial_target(&trial_volume,target);
}
static int confirm_trial(int compat){
    if(compat)usb_text(3,"NO SYNC - TEST ONLY");
    usb_text(4,"WRITE22.BIN READY");
    usb_text(5,"WRITE 1 MIB?");
    usb_text(6,"RELEASE ALL KEYS");
    usb_text(7,"HOLD OCT- 2 SEC");
    usb_text(8,"REC CANCEL 60 SEC");
    unsigned released=0,held=0;
    for(unsigned t=0;t<6000;t++){
        int k=friendly_tick();
        if(k<0 || (k&8) || !usb_host_connected())return 0;
        if(released<30){released=k?0:released+1;continue;}
        if(k!=1){held=0;if(k)released=0;continue;}
        if(++held==200)return 1;
    }
    return 0;
}
enum { CANCEL_WRITE=50, WRITE_UNKNOWN, SYNC_FAILED, VERIFY_FAILED, TARGET_CHANGED, SYNC_PRECHECK };
int friendly_usb_trial(uint32_t blocks){
    uint32_t first[TRIAL_CLUSTERS],second[TRIAL_CLUSTERS];
    usb_text(4,"CHECKING 1 MIB");
    int r=prepare_trial(blocks,first);
    if(r)return r;
    usb_text(4,"TESTING USB SYNC");
    int compat=trial_sync();
    if(compat && !unsupported_sync())return SYNC_PRECHECK;
    if(!confirm_trial(compat))return CANCEL_WRITE;
    for(unsigned i=4;i<=8;i++)usb_text(i,"");
    usb_text(4,"RECHECKING FILE");
    r=prepare_trial(blocks,second);
    if(r)return TARGET_CHANGED;
    for(unsigned i=0;i<TRIAL_CLUSTERS;i++)if(first[i]!=second[i])return TARGET_CHANGED;
    int k=friendly_tick();
    if(k<0 || (k&8))return CANCEL_WRITE;
    usb_text(4,"KEEP USB CONNECTED");
    usb_text(5,"WRITING 1 MIB");
    trial_start=boot_ms();
    for(unsigned j=0;j<TRIAL_BLOCKS;j++){
        fm1_wdt_feed();
        for(unsigned i=0;i<512;i++)trial_scratch[i]=trial_seed(j,i)^255;
        if(boot_ms()-trial_start>=60000 || trial_command(0x2a,trial_lba(second,j),trial_scratch))return WRITE_UNKNOWN;
    }
    write_ms=boot_ms()-trial_start;
    if(compat){
        // Allow settling time, then verify the live data. Only the Mac can
        // check persistence after removal of power from the drive.
        usb_text(5,"WAIT 5 SEC");
        for(unsigned i=0;i<500;i++){
            fm1_wdt_feed();
            if(!usb_host_connected())return VERIFY_FAILED;
            fm1_delay_ms(10);
        }
    }else if(trial_sync())return SYNC_FAILED;
    usb_text(5,"VERIFYING 1 MIB");
    trial_start=boot_ms();
    for(unsigned j=0;j<TRIAL_BLOCKS;j++){
        fm1_wdt_feed();
        if(boot_ms()-trial_start>=60000 || trial_command(0x28,trial_lba(second,j),trial_scratch))return VERIFY_FAILED;
        for(unsigned i=0;i<512;i++)
            if((unsigned)trial_scratch[i]+trial_seed(j,i)!=255)return VERIFY_FAILED;
    }
    read_ms=boot_ms()-trial_start;
    return compat?TRIAL_MAC_PENDING:0;
}
static void trial_result(int r){
    for(unsigned i=4;i<=8;i++)usb_text(i,"");
    usb_text(4,"WRITE22.BIN");
    if(!r || r==TRIAL_MAC_PENDING){
        char w[]="WRITE 00000 MS",v[]="READ  00000 MS";
        show_ms(11,w,write_ms);show_ms(13,v,read_ms);
    }
    if(r==TRIAL_MAC_PENDING){
        usb_text(6,"1 MIB MATCH");
        usb_text(7,"NO CACHE SYNC");
        usb_text(8,"VERIFY ON MAC");
        return;
    }
    usb_text(7,r>=WRITE_UNKNOWN && r<=VERIFY_FAILED?"CHECK FILE ON MAC":r?"NO WRITE SENT":"1 MIB VERIFIED");
    if(r==SYNC_PRECHECK || r==SYNC_FAILED){
        usb_text(4,r==SYNC_PRECHECK?"SYNC PRECHECK FAILED":"FINAL SYNC FAILED");
        sync_detail();
        return;
    }
    usb_text(8,!r?"SYNC AND READ OK":r==WRITE_UNKNOWN?"WRITE UNCERTAIN":
        r==VERIFY_FAILED?"READBACK FAILED":
        r==CANCEL_WRITE?"CANCELLED":r==TARGET_CHANGED?"RECHECK FAILED":
        r==BAD_FAT?"FAT LAYOUT":r==NOT_FOUND?"FILE MISSING":
        r==BAD_CHAIN?"CHAIN REJECTED":r==IO_FAIL?"READ ERROR":"FILE REJECTED");
}
