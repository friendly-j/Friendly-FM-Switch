// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "startup.c"
static int keys, ticks;
static unsigned fail, bars, events[7], mask;
void panel_bars(void){bars++;}
int panel_event(unsigned stage,unsigned tick,unsigned bits){
    assert(bars && stage>=1 && stage<=6 && tick==(unsigned)ticks);
    events[stage]++;
    if(stage==4 || stage==6)mask=bits;
    return stage!=fail;
}
static char label[21];
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n<=20 && strlen(s)==n);
    assert(strspn(s," -./:<>+?0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")==n);
    if(row==12)memcpy(label,s,n+1);
}
int friendly_tick(void){
    ticks++;
    if(keys==16)return ticks<50 ? ticks%2 : ticks==50 ? 2 : ticks==51 ? 4 : 8;
    return keys;
}
int main(void){
    for(keys=-1;keys<16;keys++){
        ticks=0;
        int result=friendly_session(0x856014);
        if(keys<0)assert(result==41 && ticks==1);
        else if(keys&8)assert(!result && ticks==1);
        else {
            assert(result==40 && ticks==3000);
            if(keys==4)assert(!strcmp(label,"PLAY"));
            if(keys==2)assert(!strcmp(label,"OCT+"));
            if(keys==1)assert(!strcmp(label,"OCT-"));
        }
    }
    assert(bars==17 && events[6]==48 && events[5]==1);
    ticks=0;keys=16;events[3]=0;
    assert(friendly_session(0)==0 && ticks==52 && mask==15 && events[3]==16);
    for(fail=1;fail<=3;fail++){
        ticks=0;keys=1;assert(friendly_session(0)==41+(int)fail);
    }
    fail=6;keys=0;ticks=0;
    assert(friendly_session(0)==44 && ticks==500);
    puts("PASS startup: 16 key states, key history, timer, bars, text and redraw failures");
}
