// SPDX-License-Identifier: MIT
// Include after MODD's USB host, hub and MSC definitions in a diagnostic
// translation unit with CONFIG_UDISK. No application updater call is needed.
#include "probe.h"
// Overall scan budget, including package reads. Check between transfers.
static uint32_t scan_start;
static int switch_read(uint32_t lba,uint8_t *out){
    fm1_wdt_feed();
    if((uint32_t)(boot_ms()-scan_start)>=60000u || !usb_host_connected())return -1;
    return usb_host_read_sectors(lba,out,1);
}
static int switch_probe(struct probe *p,uint8_t *ram){
    uint32_t started=boot_ms();
    scan_start=started;
    fm1_usb_off();fm1_delay_ms(50);usb_host_init(ep0buf);
    while((uint32_t)(boot_ms()-started)<15000u){
        fm1_wdt_feed();
        if(usb_host_connected())usb_host_poll(boot_ms());
        if(uhost.state==UHOST_ERROR)return HUB_ERROR;
        if(uhost.state==UHOST_MSC_READY)break;
        fm1_delay_ms(10);
    }
    if(uhost.state!=UHOST_MSC_READY)return TIMEOUT;
    uint8_t first=usb_hub_mounted, count=usb_hub_msc_count;
    int best=NO_DRIVE;
    for(unsigned i=0;i<=count;i++){
        if(i){
            if(i-1==first)continue;
            if(usb_hub_mount_msc_idx((uint8_t)(i-1))<0 || msc_init_device()!=0)continue;
        }
        uint32_t sectors,ss;
        if(usb_host_read_capacity(&sectors,&ss)||ss!=512||!sectors){best=BAD_MEDIA;continue;}
        int rc=probe_run(p,switch_read,sectors,ram);
        if(!rc || rc==IO_FAIL || rc==BAD_DATA || rc==BAD_LENGTH)return rc;
        best=rc;
    }
    return best;
}
