// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include "fm1_flash_map.h"
int main(void){
    const uint32_t lens[]={0,1,8,32,80,256,4096,20480,20481,UINT32_MAX};
    for(unsigned i=0;i<sizeof lens/sizeof *lens;i++){
        uint32_t n=lens[i];
        for(uint32_t off=0;off<=0x100000;off++){
            int want=n&&off>=0xe0000u&&((uint64_t)off+n)<=0xe5000u;
            assert(!!FL_GUARD(off,n)==want);
        }
        assert(!FL_GUARD(UINT32_MAX,n));
    }
    puts("PASS application write bounds including overflow and every FM-1 byte address");
}
