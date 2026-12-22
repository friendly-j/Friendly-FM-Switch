// SPDX-License-Identifier: GPL-3.0-only
// Example for the friendly_start bridge in ram/main.rs.
#include <stdint.h>
extern int friendly_tick(void);
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
extern int panel_event(unsigned,unsigned,unsigned);
#define LINE(row,msg) friendly_line(row,0xffff,msg,sizeof(msg)-1)
int friendly_session(uint32_t id){
    (void)id;
    LINE(1,"FRIENDLY FM KIT");
    LINE(8,"OCT- OCT+ MOVE");
    LINE(9,"PLAY TOGGLE");
    LINE(10,"REC EXIT");
    unsigned page=0, active=0, released=0, redraw=1;
    for(unsigned tick=0;tick<3000;tick++){
        if(redraw){
            if(page){LINE(4,"PAGE TWO");}else{LINE(4,"PAGE ONE");}
            if(active){LINE(5,"ON");}else{LINE(5,"OFF");}
            if(!panel_event(2,tick,0))return 42;
            redraw=0;
        }
        int k=friendly_tick();
        if(k<0)return 41;
        if(k&8)return 0;
        if(!k){released=1;continue;}
        if(!released)continue;
        released=0;
        if(k==1 || k==2)page^=1;
        else if(k==4)active^=1;
        else continue;
        redraw=1;
    }
    return 40;
}
