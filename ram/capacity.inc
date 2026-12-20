// SPDX-License-Identifier: GPL-3.0-only
// Enumeration and capacity only. No sector requests.
extern void detect_report(int,int,uint32_t,uint32_t);
int friendly_capacity(uint32_t (*now)(void),uint32_t *blocks){
    uint32_t bytes=0;
    *blocks=0;
    boot_ms=now;
    uint32_t started=now();
    fm1_usb_off();
    fm1_delay_ms(50);
    usb_host_init(ep0buf);
    int result=TIMEOUT;
    while((uint32_t)(now()-started)<15000u){
        fm1_wdt_feed();
        if(usb_host_connected())usb_host_poll(now());
        if(uhost.state==UHOST_ERROR){result=HUB_ERROR;break;}
        if(uhost.state==UHOST_MSC_READY){
            result=usb_host_read_capacity(blocks,&bytes)||!*blocks||bytes!=512?BAD_MEDIA:0;
            break;
        }
        fm1_delay_ms(10);
    }
    int detail=uhost.last_err;
    fm1_usb_off();
    boot_ms=0;
    detect_report(result,detail,*blocks,bytes);
    return result;
}
