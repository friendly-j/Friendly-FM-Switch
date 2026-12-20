// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "startup.c"
static int keys, ticks;
static char label[21];
void friendly_line(unsigned row,uint16_t color,const char *s,unsigned n){
    assert(row<15 && color && n<=20 && strlen(s)==n);
    assert(strspn(s," -./:<>+?0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")==n);
    if(row==12)memcpy(label,s,n+1);
}
int friendly_tick(void){ticks++;return keys;}
int main(void){
    for(keys=-1;keys<16;keys++){
        ticks=0;
        int result=friendly_session(0x856014);
        if(keys<0)assert(result==41 && ticks==1);
        else if(keys&8)assert(!result && ticks==1);
        else {
            assert(result==40 && ticks==3000);
            if(keys==4)assert(!strcmp(label,"PLAY"));
            if(keys==2)assert(!strcmp(label,"OCT+"));
            if(keys==1)assert(!strcmp(label,"OCT-"));
        }
    }
    puts("PASS FM-1 startup: all 16 key states and timer failure");
}
