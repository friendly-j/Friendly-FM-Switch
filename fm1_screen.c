// SPDX-License-Identifier: GPL-3.0-only
#include "fm1_host.h"
#include "panel.h"
static struct probe media;
static uint8_t scratch[PROBE_SIZE] __attribute__((aligned(4)));
_Static_assert(sizeof media+sizeof scratch+sizeof pixels+sizeof params<=34*1024,"diagnostic buffers");

static void status_line(unsigned row,const char *s){
    if(row==9)return; // Draw the final result once, after USB teardown.
    uint16_t color=0xffff;
    if(row==4)color=s[0]=='3'?0x67f5:0xfd48;
    draw(row,s,color);
}
// Only call after independent FM-1 identification, timer and watchdog setup.
int friendly_fm1_screen(uint32_t id,marker_read read8,uint32_t (*now)(void)){
    if(!now||detect_model(id,read8)!=FM1)return WRONG_MODEL;
    if(fm1_lcd_timeouts)return DISPLAY_FAILED;
    panel_start();
    draw(0,"FRIENDLY FM SWITCH",0x67f5);
    for(unsigned i=1;i<10;i++)draw(i,i==2?"READ ONLY":"",0xad97);
    transfer(0x29,0,0);
    if(fm1_lcd_timeouts)return DISPLAY_FAILED;
    int final_status=friendly_fm1_usb(&media,scratch,id,read8,status_line,now);
    draw(9,result_text(final_status),final_status?0xfd48:0x67f5);
    return fm1_lcd_timeouts?DISPLAY_FAILED:final_status;
}
