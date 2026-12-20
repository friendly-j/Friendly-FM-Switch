// SPDX-License-Identifier: GPL-3.0-only
// Startup-only FM-1 panel and key test. No USB host or storage objects.
#include <stdint.h>
extern int friendly_tick(void);
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
extern int panel_event(unsigned stage,unsigned tick,unsigned keys);
extern void panel_bars(void);
#define LINE(row,text) friendly_line(row,0xffff,text,sizeof(text)-1)
int friendly_session(uint32_t id){
    (void)id;
    // init() already clears the screen. Test filled rectangles before text.
    panel_bars();
    if(!panel_event(1,0,0))return 42;
    LINE(4,"FRIENDLY FM SWITCH");
    LINE(5,"FM-1 STARTUP TEST");
    LINE(6,"PANEL 2 USB HOST OFF");
    LINE(8,"KEEP MAC CONNECTED");
    LINE(9,"REC TO EXIT");
    LINE(10,"30 SECOND TIMEOUT");
    if(!panel_event(2,0,0))return 43;
    int last=0;
    unsigned changes=0,seen=0;
    for(unsigned i=1;i<=3000;i++){
        int key=friendly_tick();
        if(key<0){panel_event(5,i,seen);return 41;}
        seen|=(unsigned)key;
        if(key&8){panel_event(4,i,seen);return 0;}
        if(key!=last){
            last=key;
            switch(key){
            case 0: LINE(12,""); break;
            case 1: LINE(12,"OCT-"); break;
            case 2: LINE(12,"OCT+"); break;
            case 4: LINE(12,"PLAY"); break;
            default: LINE(12,"MULTIPLE KEYS"); break;
            }
            if(changes++<16 && !panel_event(3,i,(unsigned)key))return 44;
        }
        if(i%500==0){
            char count[]="TIME LEFT 00 SEC";
            unsigned seconds=(3000-i)/100;
            count[10]=(char)('0'+seconds/10);
            count[11]=(char)('0'+seconds%10);
            friendly_line(14,0x07ff,count,sizeof(count)-1);
            if(!panel_event(6,i,seen))return 44;
        }
    }
    return 40;
}
