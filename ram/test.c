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
    if(mode>=6){
        if(ticks<=20)return 0;
        if(ticks==21)return 2;
        if(mode==9)return 4; // no release after OCT+
        if(mode==10)return 8; // cancel after arming
        if(mode==11)return -2; // panel failure
        if(ticks<=41)return 0;
        if(mode==12)return ticks<141?4:0;
    }
    switch(mode){
    case 1:return 4; // stuck PLAY
    case 2:return 12; // REC overrides PLAY
    case 3:return -1;
    case 4:return ticks>20 ? 4 : 0; // PLAY without OCT+
    case 5:return ticks<=20 ? 0 : 5; // chord
    case 8:
        if(ticks<=20)return 0;
        if(ticks<=151)return 4;
        if(ticks==157)return 1;
        if(ticks==163){assert(!strcmp(rows[5],">?B"));return 4;}
        if(ticks==169){assert(!strcmp(rows[3],"B.FWS")&&!strcmp(rows[8],"MODEL MISMATCH"));return 8;}
        if(ticks==175)return 2;
        if(ticks==181)return 4;
        if(ticks==187){assert(!strcmp(rows[6],"FM-1-900")&&!strcmp(rows[8],"READ OK"));return 8;}
        if(ticks==193)return 8;
        return 0;
    case 6:case 7:return ticks<=20 ? 0 : 4;
    default:return 0;
    }
}
#ifndef SMK_PREVIEW
int friendly_marker(uint32_t a,uint8_t *d){(void)a;(void)d;return -1;}
int friendly_fm1_usb(struct probe *p,uint8_t *ram,uint32_t id,marker_read read8,screen_fn line,uint32_t (*now)(void)){
    assert(p&&ram&&id==0x856014&&read8==friendly_marker&&now()==0&&ticks==141);
    scans++;
    line(7,"FM-1_900");
    if(mode==8){
        p->catalog.count=2;
        strcpy(p->catalog.files[0].name,"A.FWS");
        strcpy(p->catalog.files[0].identity,"FM-1_900");
        strcpy(p->catalog.files[1].name,"B.FWS");
        p->catalog.files[1].status=WRONG_MODEL;
        return 0;
    }
    return mode==6?0:TIMEOUT;
}
#endif
int main(void){
#ifdef SMK_PREVIEW
    assert(!friendly_session(0x856014)&&ticks==1000&&!scans);
    assert(!strcmp(rows[7],"USB HOST OFF"));
    puts("PASS SMK display only");
#else
    volume.catalog.count=1;
    strcpy(volume.catalog.files[0].name,"amb-1.3.3.fwsc");
    page(0,0);
    assert(!strcmp(rows[4],"> AMB 1.3.3"));
    strcpy(volume.catalog.files[0].name,"fmini-1-fm1-2.6.0.fwsc");
    page(0,1);
    assert(!strcmp(rows[3],"FMINI-1-FM1-2.6.0.FW") && !strcmp(rows[4],"SC"));
    strcpy(volume.catalog.files[0].name,"1234567890123456789012345678901234567890123456789012345.fwsc");
    page(0,0);
    assert(strlen(rows[4])==20 && strstr(rows[4],"..."));
    page(0,1);
    assert(strlen(rows[5])==20 && !strcmp(rows[5]+15,".FWSC"));
    volume.catalog.files[0].resources=2;
    page(0,1);
    assert(!strcmp(rows[7],"RESOURCE CRC OK"));
    volume.catalog.files[0].resources=0;
    page(0,1);
    assert(!rows[7][0]);
    int expected[]={40,40,40,41,40,40,0,TIMEOUT,0,40,40,41,40};
    for(mode=0;mode<13;mode++){
        scans=ticks=0;
        assert(friendly_session(0x856014)==expected[mode]);
        assert(scans==(mode>=6 && mode<=8));
        if(mode==8)assert(ticks==193);
        else if(scans)assert(!strcmp(rows[11],mode==6?"READ OK":"USB TIMEOUT"));
    }
    puts("PASS FM-1: 13 handover and catalog scenarios");
#endif
}
