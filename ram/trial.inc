// SPDX-License-Identifier: GPL-3.0-only
#include "trial_bot.inc"
extern int friendly_tick(void);
extern int trial_target(struct probe *,uint32_t *);
static struct probe trial_volume;
static uint8_t trial_scratch[PROBE_SIZE] __attribute__((aligned(4)));
static uint32_t trial_start;
static int trial_read(uint32_t lba,uint8_t *buf){
    fm1_wdt_feed();
    if((uint32_t)(boot_ms()-trial_start)>=20000)return -1;
    return trial_command(0x28,lba,buf);
}
static int prepare_trial(uint32_t blocks,uint32_t *target){
    trial_start=boot_ms();
    int r=probe_run(&trial_volume,trial_read,blocks,trial_scratch);
    return r?r:trial_target(&trial_volume,target);
}
static int confirm_trial(void){
    usb_text(4,"WRITE19.BIN READY");
    usb_text(5,"WRITE 512 BYTES?");
    usb_text(6,"RELEASE ALL KEYS");
    usb_text(7,"HOLD OCT- 2 SEC");
    usb_text(8,"REC CANCEL");
    unsigned released=0,held=0;
    for(unsigned t=0;t<2000;t++){
        int k=friendly_tick();
        if(k<0 || (k&8) || !usb_host_connected())return 0;
        if(released<30){released=k?0:released+1;continue;}
        if(k!=1){held=0;if(k)released=0;continue;}
        if(++held==200)return 1;
    }
    return 0;
}
enum { CANCEL_WRITE=50, WRITE_UNKNOWN, SYNC_FAILED, VERIFY_FAILED, TARGET_CHANGED };
int friendly_usb_trial(uint32_t blocks){
    uint32_t first=0,second=0;
    int r=prepare_trial(blocks,&first);
    if(r)return r;
    if(!confirm_trial())return CANCEL_WRITE;
    for(unsigned i=4;i<=8;i++)usb_text(i,"");
    usb_text(4,"RECHECKING FILE");
    r=prepare_trial(blocks,&second);
    if(r || first!=second)return TARGET_CHANGED;
    int k=friendly_tick();
    if(k<0 || (k&8))return CANCEL_WRITE;
    for(unsigned i=0;i<512;i++)trial_scratch[i]=(uint8_t)(19+73*i)^0xff;
    usb_text(4,"KEEP USB CONNECTED");
    fm1_wdt_feed();
    if(trial_command(0x2a,second,trial_scratch))return WRITE_UNKNOWN;
    fm1_wdt_feed();
    if(trial_command(0x35,0,0))return SYNC_FAILED;
    fm1_wdt_feed();
    if(trial_command(0x28,second,trial_scratch+512))return VERIFY_FAILED;
    for(unsigned i=0;i<512;i++)if(trial_scratch[i]!=trial_scratch[i+512])return VERIFY_FAILED;
    return 0;
}
static void trial_result(int r){
    for(unsigned i=4;i<=8;i++)usb_text(i,"");
    usb_text(4,"WRITE19.BIN");
    usb_text(7,r>=WRITE_UNKNOWN && r<=VERIFY_FAILED?"CHECK FILE ON MAC":r?"NO WRITE SENT":"512 BYTES VERIFIED");
    usb_text(8,!r?"SYNC AND READ OK":r==WRITE_UNKNOWN?"WRITE UNCERTAIN":
        r==SYNC_FAILED?"SYNC FAILED":r==VERIFY_FAILED?"READBACK FAILED":
        r==CANCEL_WRITE?"CANCELLED":r==TARGET_CHANGED?"RECHECK FAILED":
        r==BAD_FAT?"FAT LAYOUT":r==NOT_FOUND?"FILE MISSING":
        r==BAD_CHAIN?"CHAIN REJECTED":r==IO_FAIL?"READ ERROR":"FILE REJECTED");
}
