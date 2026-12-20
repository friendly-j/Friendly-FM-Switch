// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define MOCK_PANEL
static unsigned fm1_lcd_timeouts,init_count,cmd,ystart,lines,lit[10],fail_at,frames;
static void fm1_lcd_hw_init(void){init_count++;}
static void fm1_lcd_wait(void){if(fail_at&&frames==fail_at)fm1_lcd_timeouts++;}
static void fm1_lcd_deselect(void){}
static void fm1_lcd_send_cmd(uint8_t c){
    frames++;
    cmd=c;
    if(c==0x2c){lines=0;lit[ystart/24]=0;}
}
static void fm1_lcd_send_data(const void *src,uint32_t len){
    const uint8_t *b=src;
    frames++;
    if(cmd==0x2a||cmd==0x2b){
        assert(len==4&&!b[0]&&!b[2]);
        if(cmd==0x2a)assert(!b[1]&&b[3]==239);
        else {ystart=b[1];assert(ystart%24==0&&ystart<=216&&b[3]==ystart+23);}
    }else if(cmd==0x2c){
        assert(len==480&&lines<24);lines++;
        for(unsigned i=0;i<len;i+=2)if(b[i]>=0x60)lit[ystart/24]++;
    }else assert(len==1&&(cmd==0x3a||cmd==0x36));
}
#define main unused_suite
#include "test.c"
#undef main
#include "diagnostic.inc"
#include "fm1_screen.c"
static unsigned usb_calls;
int friendly_fm1_usb(struct probe *p,uint8_t *ram_arg,uint32_t id,marker_read read8,screen_fn screen,uint32_t (*now)(void)){
    assert(now==boot_ms);
    usb_calls++;
    return diagnose(FM1,p,ram_arg,id,read8,screen);
}
static int markers(uint32_t a,uint8_t *dest){(void)a;memset(dest,0xff,8);return 0;}
static int panel(void){return friendly_fm1_screen(0x856014,markers,boot_ms);}
int main(int argc,char **argv){
    assert(glyph('+')!=glyph('?') && glyph('.')!=glyph('?'));
    assert(glyphs[glyph('+')][2]==62 && glyphs[glyph('.')][1]==96);
    assert(argc==2);
    assert(friendly_fm1_screen(0,markers,boot_ms)==WRONG_MODEL);
    assert(!init_count&&!usb_calls);
    scenario=2;assert(panel()==TIMEOUT);
    assert(lit[0]&&lit[2]&&lit[9]&&!lit[7]&&lines==24);
    FILE *f=fopen("drive/MBOOT/PROBE.BIN","rb");assert(f);
    assert(fread(pattern,1,sizeof pattern,f)==sizeof pattern);fclose(f);
    scenario=1;assert(panel()==NOT_FOUND);assert(lit[4]&&lit[9]);
    f=fopen(argv[1],"rb");assert(f);
    pkgsize=fread(pkg,1,sizeof pkg,f);assert(feof(f));fclose(f);
    expected_dir=5;assert(panel()==0);assert(lit[7]&&lit[9]);
    unsigned before=usb_calls;
    fail_at=frames+1;assert(panel()==DISPLAY_FAILED);
    assert(usb_calls==before&&frames==fail_at);
    printf("PASS: board guard, timeout, missing package, read OK, panel timeout. Static buffers: %zu bytes\n",
           sizeof scratch+sizeof media+sizeof pixels+sizeof params);
}
