#include "target.h"
#define main original_suite
#include "test.c"
#undef main
#include "diagnostic.inc"
static int verbose;
static int board,fail_marker;
static int read8(uint32_t at,uint8_t *b){
    if(fail_marker)return -1;
    memset(b,0xff,8);
    if(board==2&&at==0xc1224)memcpy(b,"trimdat",8);
    if(board==3&&at==0xff000)memcpy(b,"TRIMCOPY",8);
    return 0;
}
static void show(unsigned row,const char *s){(void)row;if(verbose)printf("%s  ",s);}
#ifdef TARGET_BOARD
static int usb_host_read_sectors_one(uint32_t l,uint8_t*b){return usb_host_read_sectors(l,b,1);}
#endif
static int run(void){
    expected_dir=(board==1?5:6);struct probe p={0};unsigned before=off_calls;
    int r=diagnose(board==1?FM1:SMK37,&p,ram,0x856014,read8,show);
    assert(off_calls-before==(fail_marker?0u:2u));
    if(verbose)puts("");
    return r;
}
int main(int argc,char **argv){
    assert(argc==3);original_suite();scenario=0;
    assert(detect_model(0,read8)==UNKNOWN);
    assert(detect_model(0xb36014,read8)==FM1);
    fail_marker=1;assert(run()==WRONG_MODEL);fail_marker=0;
    struct probe guard={0};
    for(board=1;board<=2;board++){
        unsigned before=off_calls;
        assert(diagnose(board==1?SMK37:FM1,&guard,ram,0x856014,read8,show)==WRONG_MODEL);
        assert(off_calls==before);
    }
    board=1;scenario=2;assert(run()==TIMEOUT);
    scenario=3;assert(run()==HUB_ERROR);scenario=0;
    puts("PASS: wrong board leaves USB untouched, timeout and hub error detach");
    for(int i=1;i<=2;i++){
        FILE *f=fopen(argv[i],"rb");assert(f);pkgsize=fread(pkg,1,sizeof pkg,f);assert(feof(f));fclose(f);
        board=i;verbose=1;assert(!run());verbose=0;
        unsigned reads=read_count;
#ifdef TARGET_BOARD
        struct probe reader={0};struct info details;
        read_count=0;
        int checked=switch_check(&reader,read8,0x856014,usb_host_read_sectors_one,75000,ram,&details);
        if(i==TARGET_BOARD){assert(!checked && details.flash_size>0);}
        else {assert(checked==WRONG_MODEL && read_count==0);}
        fail_marker=1;
        assert(switch_check(&reader,read8,0x856014,usb_host_read_sectors_one,75000,ram,&details)==WRONG_MODEL);
        fail_marker=0;
#endif
        if(i==1){
            struct probe disk={0};
            folder_test=1;
            assert(!switch_probe(&disk,ram,0));
            assert(!fm1_catalog(&disk));
            struct catalog *list=&disk.catalog;
            assert(list->count==3 && !list->more);
            assert(list->files[0].status==INVALID_PACKAGE);
            assert(list->files[1].status==WRONG_MODEL);
            assert(!list->files[2].status && !strcmp(list->files[2].identity,"FM-1_015"));
            assert(!strcmp(list->files[2].name,"SAMPLE03.FWS"));
            drop=read_count-1;
            assert(run()==IO_FAIL);drop=0;
            assert(!run());
            folder_test=2;assert(!fm1_catalog(&disk));
            assert(list->count==MAX_FILES && list->more);
            folder_test=3;assert(fm1_catalog(&disk)==BAD_CHAIN && !list->count);
            folder_test=4;assert(fm1_catalog(&disk)==NOT_FOUND && !list->count);
            folder_test=0;
            puts("PASS mixed folder, disconnect, retry, cap, cycle and empty directory");
        }
        if(i==2){board=3;assert(!run());board=2;}
        board=3-i;assert(run()==WRONG_MODEL);board=i;
        pkg[50000]^=1;assert(run()==INVALID_PACKAGE);pkg[50000]^=1;
        drop=reads-1;assert(run()==IO_FAIL);drop=0;assert(!run());
        printf("PASS board %d: %u sector reads, mismatch, corruption, disconnect, retry\n",i,reads);
    }
}
