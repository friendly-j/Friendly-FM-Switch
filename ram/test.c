// SPDX-License-Identifier: GPL-3.0-only
#include <stdio.h>
#include <assert.h>
#include <string.h>
#define HOST_TEST
#include "session.c"
static unsigned ticks, scans, mode;
static char rows[15][21];
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n<=20 && strlen(s)==n);
    memcpy(rows[row],s,n+1);
}
int friendly_tick(void){
    ++ticks;
    switch(mode){
    case 1:return 4; // stuck PLAY
    case 2:return 12; // REC overrides PLAY
    case 3:return -1;
    case 4:return ticks>20 && ticks<120 ? 4 : 0;
    case 5:return ticks<=20 ? 0 : 5; // chord
    case 6:case 7:return ticks<=20 ? 0 : 4;
    default:return 0;
    }
}
#ifndef SMK_PREVIEW
int friendly_marker(uint32_t a,uint8_t *d){(void)a;(void)d;return -1;}
int friendly_fm1_usb(struct probe *p,uint8_t *ram,uint32_t id,marker_read read8,screen_fn line,uint32_t (*now)(void)){
    assert(p&&ram&&id==0x856014&&read8==friendly_marker&&now()==0&&ticks==120);
    scans++;
    line(7,"FM-1_900");
    return mode==6?0:TIMEOUT;
}
#endif
int main(void){
#ifdef SMK_PREVIEW
    assert(!friendly_session(0x856014)&&ticks==1000&&!scans);
    assert(!strcmp(rows[7],"USB HOST OFF"));
    puts("PASS SMK display only");
#else
    int expected[]={40,40,40,41,40,40,0,TIMEOUT};
    for(mode=0;mode<8;mode++){
        scans=ticks=0;
        assert(friendly_session(0x856014)==expected[mode]);
        assert(scans==(mode>=6));
        if(scans)assert(!strcmp(rows[11],mode==6?"READ OK":"USB TIMEOUT"));
    }
    puts("PASS FM-1: 8 handover scenarios");
#endif
}
