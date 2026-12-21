// SPDX-License-Identifier: GPL-3.0-only
#define main disk_suite
#include "../test.c"
#undef main
#include "diagnostic.inc"
#define HOST_TEST
#include "session.c"
static uint8_t flash[256][4096];
static unsigned fail_at,live,ticks;
static char rows[15][21];
void friendly_line(unsigned r,uint16_t color,const char *s,unsigned n){
    assert(r<15 && color && n<=20 && n==strlen(s));memcpy(rows[r],s,n+1);
}
int friendly_slot_sector(unsigned i,uint8_t *dest){
    assert(i==4+live && i<255 && dest==scratch);live++;
    if(i==fail_at)return -1;
    memcpy(dest,flash[i],4096);return 0;
}
int friendly_marker(uint32_t a,uint8_t *d){(void)a;memset(d,255,8);return 0;}
int friendly_tick(void){
    ticks++;
    if(ticks==21)return 2;
    if(ticks>=42 && ticks<=141)return 4;
    if(ticks>141){assert(off_calls==2);return 8;}
    return 0;
}
int friendly_fm1_usb(struct probe *p,uint8_t *buf,uint32_t id,marker_read read8,screen_fn line,uint32_t (*now)(void)){
    assert(ticks==141 && now()==0);
    return diagnose(FM1,p,buf,id,read8,line);
}
static void run(int expected){
    ticks=live=off_calls=0;clock_ms=0xffffff00u;scenario=18;
    int r=friendly_session(0x856014);
    assert(r==expected && ticks==142 && volume.comparing && off_calls==2);
    assert(!strcmp(rows[12],"USB OFF - UNPLUG"));
    if(!r)assert(live==251 && !strcmp(rows[7],"251 SECTORS MATCH"));
    else assert(strcmp(rows[7],"251 SECTORS MATCH"));
}
int main(int argc,char **argv){
    assert(argc==1 || argc==2);
    FILE *f=fopen("drive/MBOOT/PROBE.BIN","rb");assert(f);
    assert(fread(pattern,1,sizeof pattern,f)==sizeof pattern);fclose(f);
    if(argc==2){
        f=fopen(argv[1],"rb");assert(f);
        assert(fread(flash,1,sizeof flash,f)==sizeof flash);fclose(f);
    }else{
        memset(flash,255,sizeof flash);
        flash[4][0]=7;flash[254][4095]=9;
    }
    pkgsize=fread(pkg,1,sizeof pkg,stdin);assert(pkgsize>=4608 && feof(stdin));
    run(0);
    unsigned last=read_count;
    flash[4][0]^=1;flash[254][4095]^=1;run(SLOT_DIFF);
    assert(volume.changes==2 && !strcmp(rows[8],"FIRST SECTOR 0X04"));
    flash[4][0]^=1;flash[254][4095]^=1;
    if(argc==1){
        flash[253][17]^=1;run(SLOT_DIFF);
        assert(volume.changes==1 && !strcmp(rows[8],"FIRST SECTOR 0XFD"));
        flash[253][17]^=1;
    }
    fail_at=99;run(SLOT_FLASH_FAIL);fail_at=0;
    pkg[112]^=1;run(BAD_DATA);assert(!live);pkg[112]^=1;
    pkg[pkgsize-1]^=1;run(BAD_DATA);pkg[pkgsize-1]^=1;
    pkgsize--;run(BAD_LENGTH);pkgsize++;
    drop=last;run(IO_FAIL);drop=0;run(0);
    printf("PASS %u bytes, USB handover, slot vs flash, changes, flash error, CRCs, length, lost final read, shutdown\n",pkgsize);
}
