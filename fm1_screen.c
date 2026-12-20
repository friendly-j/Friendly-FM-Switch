// SPDX-License-Identifier: GPL-3.0-only
#include "fm1_host.h"
#ifndef MOCK_PANEL
#include "fm1_time.h"
#include "fm1_sys.h"
#include "fm1_lcd_hw.h"
#endif

// Five columns, top pixel in bit zero. Only diagnostic labels and IDs.
static const uint8_t glyphs[][5]={
    {62,81,73,69,62},{0,66,127,64,0},{98,81,73,73,70},{34,65,73,73,54},
    {24,20,18,127,16},{39,69,69,69,57},{60,74,73,73,48},{1,113,9,5,3},
    {54,73,73,73,54},{6,73,73,41,30},
    {126,9,9,9,126},{127,73,73,73,54},{62,65,65,65,34},{127,65,65,34,28},
    {127,73,73,73,65},{127,9,9,9,1},{62,65,73,73,122},{127,8,8,8,127},
    {0,65,127,65,0},{32,64,65,63,1},{127,8,20,34,65},{127,64,64,64,64},
    {127,2,12,2,127},{127,4,8,16,127},{62,65,65,65,62},{127,9,9,9,6},
    {62,65,81,33,94},{127,9,25,41,70},{38,73,73,73,50},{1,1,127,1,1},
    {63,64,64,64,63},{31,32,64,32,31},{127,32,24,32,127},{99,20,8,20,99},
    {3,4,120,4,3},{97,81,73,69,67},
    {8,8,8,8,8},{64,64,64,64,64},{0,0,0,0,0},{2,1,81,9,6}
};
static unsigned glyph(unsigned c){
    if(c>='0'&&c<='9')return c-'0';
    if(c>='a'&&c<='z')c-=32;
    if(c>='A'&&c<='Z')return 10+c-'A';
    return c=='-'?36:c=='_'?37:c==' '?38:39;
}
static uint8_t pixels[480] __attribute__((aligned(4)));
static uint8_t params[4] __attribute__((aligned(4)));
static struct probe media;
static uint8_t scratch[PROBE_SIZE] __attribute__((aligned(4)));
_Static_assert(sizeof media+sizeof scratch+sizeof pixels+sizeof params<=34*1024,"diagnostic buffers");

static void transfer(unsigned cmd,const uint8_t *bytes,unsigned size){
    if(fm1_lcd_timeouts)return;
    if(size)fm1_lcd_send_data(bytes,size);
    else fm1_lcd_send_cmd(cmd);
    fm1_lcd_wait();
    fm1_lcd_deselect();
}
static void parameter(unsigned cmd,unsigned value){
    params[0]=(uint8_t)value;
    transfer(cmd,0,0);
    transfer(0,params,1);
}
static void draw(unsigned row,const char *s,uint16_t fg){
    if(row>=10||fm1_lcd_timeouts)return;
    unsigned n=0;
    while(n<20&&s[n])n++;
    for(unsigned axis=0;axis<2;axis++){
        params[0]=params[2]=0;
        params[1]=axis?row*24:0;
        params[3]=axis?row*24+23:239;
        transfer(0x2a+axis,0,0);
        transfer(0,params,4);
    }
    transfer(0x2c,0,0);
    for(unsigned y=0;y<24&&!fm1_lcd_timeouts;y++){
        fm1_wdt_feed();
        for(unsigned x=0;x<240;x++){
            unsigned dx=x-(240-12*n)/2;
            uint16_t color=row==0?0x1230:0x0843;
            if(dx<12*n && dx%12<10 && y>=5 && y<19 &&
               (glyphs[glyph((uint8_t)s[dx/12])][dx%12/2] & (1u<<((y-5)/2))))color=fg;
            pixels[x*2]=color>>8;
            pixels[x*2+1]=(uint8_t)color;
        }
        transfer(0,pixels,sizeof pixels);
    }
}
static void status_line(unsigned row,const char *s){
    if(row==9)return; // Draw the final result once, after USB teardown.
    uint16_t color=0xffff;
    if(row==4)color=s[0]=='3'?0x67f5:0xfd48;
    draw(row,s,color);
}
static void pause_ms(unsigned ms){
    while(ms--){fm1_wdt_feed();fm1_delay_ms(1);}
}
// Only call after independent FM-1 identification, timer and watchdog setup.
int friendly_fm1_screen(uint32_t id,marker_read read8,uint32_t (*now)(void)){
    if(!now||detect_model(id,read8)!=FM1)return WRONG_MODEL;
    if(fm1_lcd_timeouts)return DISPLAY_FAILED;
    fm1_lcd_hw_init();
    pause_ms(20);
    transfer(1,0,0);
    pause_ms(150);
    transfer(0x11,0,0);
    pause_ms(120);
    parameter(0x3a,0x55);
    parameter(0x36,0);
    transfer(0x21,0,0);
    transfer(0x13,0,0);
    draw(0,"FRIENDLY FM SWITCH",0x67f5);
    for(unsigned i=1;i<10;i++)draw(i,i==2?"READ ONLY":"",0xad97);
    transfer(0x29,0,0);
    if(fm1_lcd_timeouts)return DISPLAY_FAILED;
    int final_status=friendly_fm1_usb(&media,scratch,id,read8,status_line,now);
    draw(9,result_text(final_status),final_status?0xfd48:0x67f5);
    return fm1_lcd_timeouts?DISPLAY_FAILED:final_status;
}
