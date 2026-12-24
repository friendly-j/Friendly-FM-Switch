#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define BOARD_SMK37 0
static uint8_t flash[0x100000];
static unsigned writes;
static void fm1_wdt_feed(void){}
#include "storage.c"
static int st_read(uint32_t off,void *dst,uint32_t n){
    assert(off+n<=sizeof flash);memcpy(dst,flash+off,n);return 0;
}
static int st_erase(uint32_t off){writes++;memset(flash+off,255,4096);return 0;}
static int st_prog(uint32_t off,const void *src,uint32_t n){
    writes++;for(unsigned i=0;i<n;i++)flash[off+i]&=((const uint8_t*)src)[i];return 0;
}
#include "guard.inc"
int main(void){
    memset(flash,255,sizeof flash);
    assert(fg_objects_ok()&&!writes);
    flash[st_sector(OBJ_PROJECT0,0)+4095]=0;
    assert(!fg_objects_ok()&&!writes);
    assert(!st_save(OBJ_PROJECT0,"test",4));
    unsigned before=writes;
    assert(fg_objects_ok()&&writes==before);
    flash[st_sector(OBJ_PROJECT0,1)+256]=0;
    assert(fg_objects_ok()&&writes==before);
    flash[st_sector(OBJ_PROJECT0,0)+256]=0;
    assert(!fg_objects_ok()&&writes==before);
    puts("PASS physical object scan: erased, foreign, valid, interrupted alternate and both copies invalid; zero writes");
}
