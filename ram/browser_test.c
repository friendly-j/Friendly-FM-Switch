// SPDX-License-Identifier: GPL-3.0-only
// Drive the real browser through a simulated FAT32 disk and button sequence.
#define main disk_suite
#include "../test.c"
#undef main
#include "diagnostic.inc"
#define HOST_TEST
#include "session.c"
int friendly_slot_sector(unsigned i,uint8_t *p){(void)i;(void)p;assert(0);return -1;}
static unsigned ticks;
static char rows[15][21];
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n<=20 && strlen(s)==n);
    memcpy(rows[row],s,n+1);
}
int friendly_marker(uint32_t a,uint8_t *d){(void)a;memset(d,255,8);return 0;}
int friendly_fm1_usb(struct probe *p,uint8_t *buf,uint32_t id,marker_read read8,screen_fn line,uint32_t (*now)(void)){
    assert(ticks==141 && now()==0);
    return diagnose(FM1,p,buf,id,read8,line);
}
int friendly_tick(void){
    ticks++;
    if(ticks==21)return 2;
    if(ticks>=42 && ticks<=141)return 4;
    if(ticks>141)assert(off_calls==2);
    if(scenario==2 || scenario==3)return 0;
    if(ticks==147){
        assert(!strcmp(rows[4],"> CHECK"));
        return 4;
    }
    if(ticks==153){
        assert(!strcmp(rows[8],"READ OK") && !strcmp(rows[10],"NO APP STARTED"));
        printf("%s %s %s\n",rows[3],rows[6],rows[8]);
        return 8;
    }
    return ticks==159?8:0;
}
int main(int argc,char **argv){
    assert(argc>=2);
    disk_suite();
    expected_dir=5;
    for(int mode=0;mode<4;mode++){
        ticks=off_calls=0;clock_ms=0xffffff00u;
        scenario=mode==0?2:3;
        uhost.last_err=mode==1?-9:-6;
        uhost.dev_class=mode==2?9:0;
        assert(friendly_session(0x856014)==(mode?HUB_ERROR:TIMEOUT));
        assert(ticks==6141 && !read_count && off_calls==2);
        assert(!strcmp(rows[12],"USB OFF - UNPLUG"));
        const char *stage[]={"NO USB SIGNAL","BUS RESET","HUB DISCOVERY","DISK INTERFACE"};
        assert(!strcmp(rows[8],stage[mode]));
        if(mode){
            assert(!strcmp(rows[4],"SIGNAL DETECTED"));
            assert(!strcmp(rows[7],mode==1?"HOST CODE -9":"HOST CODE -6"));
            assert(!strcmp(rows[11],"USB HOST ERROR"));
        }
    }
    scenario=0;
    puts("PASS browser startup errors, no sector reads, shutdown and 60 second display");
    for(int i=1;i<argc;i++){
        FILE *f=fopen(argv[i],"rb");assert(f);
        pkgsize=fread(pkg,1,sizeof pkg,f);assert(feof(f));fclose(f);
        ticks=off_calls=0;clock_ms=0xffffff00u;
        assert(!friendly_session(0x856014) && ticks==159);
        unsigned before=read_count;
        clock_ms=scan_start+60000u;
        assert(fm1_catalog(&volume)==IO_FAIL && !volume.catalog.count && read_count==before);
        scenario=2;clock_ms=scan_start;
        assert(switch_read(0,scratch)==-1 && read_count==before);
        scenario=0;
    }
    puts("PASS browser, USB shutdown, details, back, exit, scan deadline and disconnect");
}
