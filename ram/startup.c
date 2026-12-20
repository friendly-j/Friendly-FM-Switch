// SPDX-License-Identifier: GPL-3.0-only
// First FM-1 trial. Link only with the board/display runtime, never the host.
#include <stdint.h>
extern int friendly_tick(void);
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
#define LINE(row,text) friendly_line(row,0xffff,text,sizeof(text)-1)
int friendly_session(uint32_t id){
    (void)id;
    for(unsigned i=0;i<15;i++)LINE(i,"");
    LINE(0,"FRIENDLY FM SWITCH");
    LINE(2,"FM-1 STARTUP TEST");
    LINE(4,"USB HOST OFF");
    LINE(6,"KEEP MAC CONNECTED");
    LINE(8,"REC TO EXIT");
    LINE(10,"30 SECOND TIMEOUT");
    int last=0;
    for(unsigned i=0;i<3000;i++){
        int key=friendly_tick();
        if(key<0)return 41;
        if(key&8)return 0;
        if(key==last)continue;
        last=key;
        switch(key){
        case 0: LINE(12,""); break;
        case 1: LINE(12,"OCT-"); break;
        case 2: LINE(12,"OCT+"); break;
        case 4: LINE(12,"PLAY"); break;
        default: LINE(12,"MULTIPLE KEYS"); break;
        }
    }
    return 40;
}
