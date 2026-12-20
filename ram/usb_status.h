// SPDX-License-Identifier: GPL-3.0-only
#pragma once
#include <stdint.h>
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
static inline void usb_text(unsigned row,const char *text){
    unsigned n=0;
    while(n<20 && text[n])n++;
    friendly_line(row,0xffff,text,n);
}
// MODD usb_host_poll: bus reset (-8/-9), enumeration (-1 through -7),
// then mass storage initialisation (driver result minus 10).
static inline const char *failed_step(int code,unsigned device_class){
    switch(code){
    case -1:return "FIRST DESCRIPTOR";
    case -2:return "SET ADDRESS";
    case -3:return "DEVICE DESCRIPTOR";
    case -4:return "CONFIG HEADER";
    case -5:return "CONFIG DESCRIPTOR";
    case -6:return device_class==9?"HUB DISCOVERY":"DISK INTERFACE";
    case -7:return "SET CONFIG";
    case -8:return "LOW SPEED DEVICE";
    case -9:return "BUS RESET";
    default:return code < -10?"DISK STARTUP":"UNKNOWN STAGE";
    }
}
static inline void show_host_error(int8_t code,unsigned device_class){
    // Promote before negating so even -128 fits.
    int v=code;
    unsigned n=v<0?(unsigned)-v:(unsigned)v;
    char text[16]="HOST CODE ";
    unsigned i=10;
    if(v<0)text[i++]='-';
    if(n>=100)text[i++]=(char)('0'+n/100);
    if(n>=10)text[i++]=(char)('0'+n/10%10);
    text[i++]=(char)('0'+n%10);
    text[i]=0;
    usb_text(7,text);
    usb_text(8,failed_step(code,device_class));
}
