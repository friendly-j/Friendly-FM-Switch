// SPDX-License-Identifier: GPL-3.0-only
#include "../panel.h"
#include "fm1_input.h"
#include "menu.h"
extern uint32_t _bss_start[], _bss_end[];
void preview(void){
    for(volatile uint32_t *p=_bss_start;p<_bss_end;p++) *p=0;
    fm1_time_init();
    panel_start();
    fm1_input_init();
    struct menu m={0,0};
    render(m);
    transfer(0x29,0,0);
    for(;;){
        fm1_wdt_feed();
        fm1_input_scan();
        // Polling only. The IRQ helper would turn interrupts on.
        unsigned keys=fm1_in.pressed;
        fm1_in.pressed=0;
        fm1_in.released=0;
        if(press(&m,keys)) render(m);
    }
}
