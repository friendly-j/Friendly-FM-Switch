// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "menu.c"
static int keys[]={4,0,2,2,2,0,4,4,0,3,1,0,1,0,8};
static unsigned ticks,draws,mode;
static char page[21],status[21];
int friendly_tick(void){
    ticks++;
    if(mode==1)return -1;
    if(mode==2)return 0;
    assert(ticks<=sizeof keys/sizeof *keys);
    return keys[ticks-1];
}
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n<=20 && strlen(s)==n);
    if(row==4)memcpy(page,s,n+1);
    if(row==5)memcpy(status,s,n+1);
}
int panel_event(unsigned stage,unsigned t,unsigned k){
    assert(stage==2 && t==ticks && k==0);
    if(mode==3)return 0;
    assert(draws<4);
    assert(!strcmp(page,draws==1 || draws==2?"PAGE TWO":"PAGE ONE"));
    assert(!strcmp(status,draws>=2?"ON":"OFF"));
    draws++;
    return 1;
}
int main(void){
    assert(friendly_session(0)==0 && draws==4 && ticks==15);
    mode=1;ticks=draws=0;assert(friendly_session(0)==41 && ticks==1);
    mode=2;ticks=draws=0;assert(friendly_session(0)==40 && ticks==3000);
    mode=3;ticks=draws=0;assert(friendly_session(0)==42 && !ticks);
    puts("PASS menu, held keys, chords, REC, timer and panel faults");
}
