// SPDX-License-Identifier: GPL-3.0-only
#pragma once
#include <stdint.h>
enum { PREV=1, NEXT=2, PLAY=1<<12, REC=1<<13 };
enum { LIST, DETAIL, RESULT };
struct menu { unsigned item, page; };
static int press(struct menu *m,unsigned keys){
    switch(keys & (PREV|NEXT|PLAY|REC)){
    case PREV: if(m->page!=LIST)return 0; m->item=m->item?m->item-1:2; break;
    case NEXT: if(m->page!=LIST)return 0; m->item=m->item==2?0:m->item+1; break;
    case PLAY: m->page=m->page==RESULT?LIST:m->page+1; break;
    case REC: if(!m->page)return 0; m->page--; break;
    default: return 0;
    }
    return 1;
}
static void render(struct menu m){
    static const char *const names[]={"SKIFF","SLOOP","FM1 DOCK"};
    const uint16_t mint=0x67f5, white=0xffff, grey=0xad97, amber=0xfd48;
    draw(0,"FRIENDLY FM SWITCH",mint);
    draw(1,"FM-1  DEMO  0-8",amber);
    draw(2,m.page==LIST?"SAMPLE LIBRARY":m.page==DETAIL?"PREVIEW SELECTION":"SIMULATION ONLY",grey);
    for(unsigned i=0;i<3;i++){
        if(m.page==LIST){
            draw(3+i,names[i],i==m.item?mint:grey);
        }else draw(3+i,i==1?names[m.item]:"",mint);
    }
    draw(6,m.page==LIST?"OCT-  OCT+  MOVE":m.page==DETAIL?"SIMULATE LAUNCH?":"NO APP STARTED",white);
    draw(7,m.page==LIST?"PLAY  DETAILS":m.page==DETAIL?"PLAY  SIMULATE":"PLAY  LIBRARY",white);
    draw(8,m.page==LIST?"": "REC  BACK",grey);
    draw(9,"NO USB OR WRITES",amber);
}
