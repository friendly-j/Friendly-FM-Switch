#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
#define BOARD_SMK37 0
#include "fm1_flash_map.h"
static uint8_t flash[0x100000], st_buf[4096];
static unsigned erases,fail_at;
static void fm1_wdt_feed(void){}
static int st_erase(unsigned a){
    assert(FL_STORE_OK(a,4096)&&!(a&4095));
    if(++erases==fail_at)return -1;
    memset(flash+a,255,4096);return 0;
}
static int st_read(unsigned a,void*p,unsigned n){memcpy(p,flash+a,n);return 0;}
#include "format.inc"
int main(void){
    memset(flash,42,sizeof flash);
    fail_at=2;
    assert(!fg_format_store()&&erases==2);
    assert(flash[FL_DATA_LO]==255&&flash[FL_DATA_LO+4096]==42);
    fail_at=0;erases=0;
    assert(fg_format_store());
    unsigned count=0;
    for(unsigned a=0;a<sizeof flash;a+=4096){
        int owned=(a>=0x97000&&a<0xE0000)||(a>=0xE5000&&a<0xE9000)||(a>=0xEA000&&a<0xFF000);
        count+=owned;
        for(unsigned j=0;j<4096;j++)assert(flash[a+j]==(owned?255:42));
    }
    assert(erases==count);
    printf("PASS erased %u owned sectors, preserved boot/app/calibration/OTA/BTIF/key sectors, interrupted erase stopped\n",count);
}
