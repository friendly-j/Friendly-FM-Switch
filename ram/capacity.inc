// SPDX-License-Identifier: GPL-3.0-only
// Common USB enumeration. Only FAT_TRIAL enables test-file reads.
#include "usb_status.h"
#ifdef FAT_TRIAL
#include "fat_trial.inc"
#endif
extern void detect_report(int,int,uint32_t,uint32_t);
int friendly_capacity(uint32_t (*now)(void),uint32_t *blocks){
    uint32_t bytes=0;
    *blocks=0;
    boot_ms=now;
    unsigned attached=0;
    uint32_t started=now();
    fm1_usb_off();
    fm1_delay_ms(50);
    usb_host_init(ep0buf);
    int result=TIMEOUT;
    while((uint32_t)(now()-started)<15000u){
        fm1_wdt_feed();
        if(usb_host_connected()){
            if(!attached){
                attached=1;
                usb_text(4,"SIGNAL DETECTED");
            }
            usb_host_poll(now());
        }
        if(uhost.state==UHOST_ERROR){result=HUB_ERROR;break;}
        if(uhost.state==UHOST_MSC_READY){
            result=usb_host_read_capacity(blocks,&bytes)||!*blocks||bytes!=512?BAD_MEDIA:0;
            break;
        }
        fm1_delay_ms(10);
    }
#ifdef FAT_TRIAL
    int mounted_trial=result==0;
    if(mounted_trial)result=fat_check(*blocks);
#endif
    int detail=uhost.last_err;
    unsigned device_class=uhost.dev_class;
    fm1_usb_off();
    boot_ms=0;
    // Keep LCD work out of the driver's reset and control transfers.
#ifdef FAT_TRIAL
    if(mounted_trial)fat_result(result);
    else
#endif
    if(result==HUB_ERROR)show_host_error(detail,device_class);
    else if(result==TIMEOUT)usb_text(8,attached?"NO DISK READY":"NO USB SIGNAL");
    else if(result==BAD_MEDIA)usb_text(8,"CAPACITY CHECK");
    detect_report(result,detail,*blocks,bytes);
    return result;
}
