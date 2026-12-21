// SPDX-License-Identifier: MIT
// Common startup for the capacity, FAT32 and browser trials.
// The caller owns shutdown, including on error.
static int wait_for_disk(uint32_t started,unsigned *attached,
                         void (*line)(unsigned,const char *),unsigned row){
    *attached=0;
    fm1_usb_off();
    fm1_delay_ms(50);
    usb_host_init(ep0buf);
    while((uint32_t)(boot_ms()-started)<15000u){
        fm1_wdt_feed();
        if(usb_host_connected()){
            if(!*attached){
                *attached=1;
                if(line)line(row,"SIGNAL DETECTED");
            }
            usb_host_poll(boot_ms());
        }
        if(uhost.state==UHOST_ERROR)return HUB_ERROR;
        if(uhost.state==UHOST_MSC_READY)return OK_PROBE;
        fm1_delay_ms(10);
    }
    return TIMEOUT;
}
