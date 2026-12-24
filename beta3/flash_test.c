// SPDX-License-Identifier: GPL-3.0-only
// The real application st_prog, and upstream object store, with a NOR that
// forbids any source other than the dedicated RAM staging page while XIP is off.
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define BOARD_SMK37 0
#include "fm1_flash_map.h"
static uint8_t flash[0x100000], flash_ok=1;
static unsigned writes, feeds, fail_at;
static void fm1_wdt_feed(void){feeds++;}
static int fl_write(uint32_t off,const uint8_t *p,uint32_t n);
#include "storage.c"
#include "program.inc"
static int st_read(uint32_t off,void *dst,uint32_t n){
    assert(off+n<=sizeof flash);memcpy(dst,flash+off,n);return 0;
}
static int st_erase(uint32_t off){
    assert(FL_STORE_OK(off,4096)&&!(off&4095));
    memset(flash+off,255,4096);return 0;
}
static int fl_write(uint32_t off,const uint8_t *p,uint32_t n){
    // A flash-resident const pointer (as in Beta 2) fails this invariant.
    assert(p==st_page&&n>0&&n<=256&&(off&255)+n<=256);
    assert(FL_STORE_OK(off,n));
    if(++writes==fail_at)return -4;
    for(unsigned i=0;i<n;i++)flash[off+i]&=p[i];
    return 0;
}
#include "marker.inc"
int main(void){
    memset(flash,255,sizeof flash);
    const unsigned base=FL_BANK_LO;
    assert(!st_prog(base+32,fg_pending,sizeof fg_pending));
    assert(!memcmp(flash+base+32,fg_pending,sizeof fg_pending));
    uint8_t payload[600],out[600];
    for(unsigned i=0;i<sizeof payload;i++)payload[i]=(uint8_t)(i^0x5a);
    unsigned before=writes;
    assert(!st_prog(base+511,payload,sizeof payload));
    assert(writes-before==4&&!memcmp(flash+base+511,payload,sizeof payload));
    before=writes;
    assert(st_prog(0x4000u,payload,1)==-8);
    assert(st_prog(base,payload,0)==-8);
    flash_ok=0;assert(st_prog(base,payload,1)==-8);flash_ok=1;
    assert(writes==before);
    assert(!st_save(OBJ_PROJECT0,payload,sizeof payload));
    assert(st_load(OBJ_PROJECT0,out,sizeof out)==sizeof payload);
    assert(!memcmp(out,payload,sizeof out));
    // Fail one page in the alternate copy. Its header never commits.
    payload[0]^=1;
    fail_at=writes+2;
    assert(st_save(OBJ_PROJECT0,payload,sizeof payload));
    assert(st_load(OBJ_PROJECT0,out,sizeof out)==sizeof out&&out[0]!=(payload[0]));
    assert(feeds==writes);
    puts("PASS const marker and split pages via RAM, range and no-flash refusals, project write/read-back, interrupted alternate copy, watchdog per program");
}
