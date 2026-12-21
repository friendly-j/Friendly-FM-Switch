// SPDX-License-Identifier: GPL-3.0-only
// Common USB enumeration. USB_TRIAL is the only profile with a USB writer.
#include "usb_status.h"
#include "../usb_wait.inc"
#ifdef FAT_TRIAL
#include "fat_trial.inc"
#elif defined(USB_TRIAL)
#include "trial.inc"
#endif
extern void detect_report(int,int,uint32_t,uint32_t);
int friendly_capacity(uint32_t (*now)(void),uint32_t *blocks){
    uint32_t bytes=0;
    *blocks=0;
    boot_ms=now;
    unsigned attached;
    int result=wait_for_disk(now(),&attached,usb_text,4);
    if(!result && (usb_host_read_capacity(blocks,&bytes)||!*blocks||bytes!=512))result=BAD_MEDIA;
#ifdef FAT_TRIAL
    int mounted_trial=result==0;
    if(mounted_trial)result=fat_check(*blocks);
#elif defined(USB_TRIAL)
    int mounted_trial=result==0;
    if(mounted_trial)result=friendly_usb_trial(*blocks);
#endif
    int detail=uhost.last_err;
    unsigned device_class=uhost.dev_class;
    fm1_usb_off();
    boot_ms=0;
    // Keep LCD work out of the driver's reset and control transfers.
#ifdef FAT_TRIAL
    if(mounted_trial)fat_result(result);
    else
#elif defined(USB_TRIAL)
    if(mounted_trial)trial_result(result);
    else
#endif
    if(result==HUB_ERROR)show_host_error(detail,device_class);
    else if(result==TIMEOUT)usb_text(8,attached?"NO DISK READY":"NO USB SIGNAL");
    else if(result==BAD_MEDIA)usb_text(8,"CAPACITY CHECK");
    detect_report(result,detail,*blocks,bytes);
    return result;
}
