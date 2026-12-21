// SPDX-License-Identifier: MIT
// Include after modd_probe.inc. Platform supplies read8 and display callbacks.
// Must run only with a separately initialised, known board and USB stack.
#include "fm1_host.h"
static int diagnose(enum model expected,struct probe *p,uint8_t *ram,uint32_t jedec,marker_read read8,screen_fn line){
    enum model m=detect_model(jedec,read8);
    if(!m || m!=expected){line(1,"CHECK BOARD");return WRONG_MODEL;}
    line(1,m==FM1?"FM-1":"SMK-37 FAMILY");
    line(3,"SEARCHING USB");
    int r=switch_probe(p,ram,line);
    if(r){fm1_usb_off();line(4,result_text(r));return r;}
    line(4,"32 KIB VERIFIED");
    if(m==FM1){
#ifdef RAM_BROWSER
        r=compare_slot(p,ram,jedec,line);
        if(r!=NOT_FOUND){
            fm1_usb_off();
            p->comparing=1;
            return r;
        }
#endif
        line(6,"CHECKING FILES");
        r=fm1_catalog(p);
        fm1_usb_off();
        for(unsigned i=0;i<p->catalog.count;i++){
            if(!p->catalog.files[i].status){line(7,p->catalog.files[i].identity);break;}
        }
        line(9,result_text(r));
        return r;
    }
    line(6,"CHECKING FILE");
    struct info info;
    r=package_scan(p,m,&info);
    fm1_usb_off();
    if(info.identity[0])line(7,info.identity);
    line(9,result_text(r));
    return r;
}
