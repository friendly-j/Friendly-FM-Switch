// SPDX-License-Identifier: GPL-3.0-only
#include "wire.inc"
static void wire_capture(const char *path){
    uint8_t a[8]={0};
    ed_begin(ED_BACKUP_PUT);assert(ed_backup_handle(ED_BACKUP_PUT,a,2)&&ed_out[7]);
    unsigned last=bk.sect[35]-1;assert(last<BK_NSECT);
    bk_ram[last][4095]^=1;
    ed_begin(ED_BACKUP_LIST);assert(ed_backup_handle(ED_BACKUP_LIST,a,0)&&ed_out[6]==4&&!ed_bk_valid);
    bk_ram[last][4095]^=1;
    ed_begin(ED_BACKUP_LIST);assert(ed_backup_handle(ED_BACKUP_LIST,a,0));
    assert(ed_out[6]==0&&ed_out[7]==47);
    FILE *f=fopen(path,"wb");assert(f);
    fwrite(ed_out,1,ed_n,f);fputc(247,f);
    for(unsigned c=0;c<39;c++){
        a[0]=c<36?16+c+(c>=16?3:0):c-34;a[7]=2;
        for(unsigned off=0;off<(c<36?3840:3584);off+=256){
            a[1]=off&127;a[2]=off>>7;
            ed_begin(ED_BACKUP_GET);assert(ed_backup_handle(ED_BACKUP_GET,a,8));
            assert(!ed_out[6]&&ed_n==307);
            fwrite(ed_out,1,ed_n,f);fputc(247,f);
        }
    }
    assert(!fclose(f));puts("PASS 36 USB chunks and read-only guard");
}
