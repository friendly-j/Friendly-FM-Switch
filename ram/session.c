// SPDX-License-Identifier: GPL-3.0-only
#include "fm1_host.h"
extern int friendly_tick(void);
extern void friendly_line(unsigned,uint16_t,const char *,unsigned);
extern int friendly_marker(uint32_t,uint8_t *);
enum { WHITE=0xffff, GREEN=0x5ff3, AMBER=0xfd60, CANCELLED=40, TIMER_FAILED=41 };
static void say(unsigned row,uint16_t color,const char *s){
    unsigned n=0;
    while(n<20 && s[n])++n;
    // The kit displays unsupported characters as blanks.
    char visible[21];
    for(unsigned i=0;i<n;i++){
        char c=s[i];
        if(c>='a' && c<='z')c-=32;
        if(c=='_')c='-';
        visible[i]=((c>='A' && c<='Z') || (c>='0' && c<='9') ||
            c==' ' || c=='-' || c=='.' || c=='/' || c==':' || c=='<' ||
            c=='>' || c=='+')?c:'?';
    }
    visible[n]=0;
    friendly_line(row,color,visible,n);
}
static int hold_result(int rc){
    say(13,WHITE,"END IN 10 SECONDS");
    for(unsigned i=0;i<1000;i++)if(friendly_tick()<0)return TIMER_FAILED;
    return rc;
}
#ifndef SMK_PREVIEW
#include "usb_status.h"
static void status(unsigned row,const char *s){say(row+2,WHITE,s);}
static struct probe volume;
static uint8_t scratch[PROBE_SIZE] __attribute__((aligned(4)));
#include "slot_preview.inc"
#ifndef HOST_TEST
#include "fm1_time.h"
#include "fm1_usb.h"
static uint32_t start;
static uint32_t elapsed(void){return (fm1_ticks()-start)/(1000u*FM1_TICKS_PER_US);}
#else
static uint32_t elapsed(void){return 0;}
#endif
// Show a compact filename stem. Keep the independent package ID in details.
static void title(char *dst,const char *name){
    unsigned n=0;
    while(name[n])n++;
    unsigned ext=n && (name[n-1]=='c' || name[n-1]=='C')?5:4;
    if(n>ext && name[n-ext]=='.')n-=ext;
    for(unsigned i=0;i<n && i<18;i++){
        unsigned k=n>18 && i>=9?n-18+i:i;
        char c=name[k];
        if((c=='-' || c=='_') && k+1<n && name[k+1]>='0' && name[k+1]<='9')c=' ';
        dst[i]=n>18 && i>=7 && i<=9?'.':c;
    }
    dst[n>18?18:n]=0;
}
// Sort indices only, keeping names, checksums and clusters together.
static uint8_t order[MAX_FILES];
static unsigned top;
static int earlier(const char *a,const char *b){
    for(unsigned i=0;i<61;i++){
        unsigned x=(unsigned char)a[i],y=(unsigned char)b[i];
        if(x>='a' && x<='z')x-=32;
        if(y>='a' && y<='z')y-=32;
        if(x!=y)return x<y;
        if(!x)break;
    }
    return 0;
}
static void arrange(void){
    const struct catalog *l=&volume.catalog;
    top=0;
    for(unsigned i=0;i<l->count;i++){
        unsigned j=i;
        while(j && earlier(l->files[i].name,l->files[order[j-1]].name)){
            order[j]=order[j-1];j--;
        }
        order[j]=(uint8_t)i;
    }
}
// The host is already off. Only display the in-memory scan results.
static void page(unsigned index,unsigned detail){
    const struct catalog *list=&volume.catalog;
    const struct candidate *f=&list->files[order[index]];
    for(unsigned i=2;i<15;i++)say(i,WHITE,"");
    say(2,AMBER,"USB OFF - UNPLUG");
    if(detail){
        unsigned length=0;
        while(f->name[length])length++;
        for(unsigned i=0;i<length;i+=20)say(3+i/20,WHITE,f->name+i);
        say(6,WHITE,f->identity);
        if(f->resources && !f->status)say(7,AMBER,"RESOURCE CRC OK");
        say(8,f->status?AMBER:GREEN,result_text(f->status));
        say(10,WHITE,"NO APP STARTED");
        say(12,WHITE,"REC BACK");
    }else{
        if(index<top)top=index;
        if(index>=top+8)top=index-7;
        char pos[]="MBOOT FM1  00/00 ";
        pos[11]+=(index+1)/10;pos[12]+=(index+1)%10;
        pos[14]+=list->count/10;pos[15]+=list->count%10;
        if(list->more)pos[16]='+';
        say(3,WHITE,pos);
        for(unsigned i=top;i<list->count && i<top+8;i++){
            const struct candidate *item=&list->files[order[i]];
            char label[21]={' ',' ',0};
            label[0]=i==index?'>':' ';
            label[1]=item->status?'?':' ';
            title(label+2,item->name);
            say(i-top+4,i==index?GREEN:item->status?AMBER:WHITE,label);
        }
        say(12,WHITE,"OCT MOVE PLAY INFO");
        say(13,WHITE,"REC EXIT");
    }
    say(14,AMBER,"READ ONLY 60S IDLE");
}
static int browse(int result){
    arrange();
    unsigned index=0,detail=0,released=0;
    page(index,detail);
    for(unsigned idle=0;idle<6000;idle++){
        int key=friendly_tick();
        if(key<0)return TIMER_FAILED;
        if(!key){if(released<5)released++;continue;}
        unsigned fresh=released==5;
        released=0;
        if(!fresh)continue;
        if(key==8){
            if(!detail)return result;
            detail=0;
        }else if(detail)continue;
        else if(key==4)detail=1;
        else if(key==1)index=index?index-1:volume.catalog.count-1;
        else if(key==2)index=index+1==volume.catalog.count?0:index+1;
        else continue;
        idle=0;
        page(index,detail);
    }
    return result;
}
#ifdef RAM_BROWSER
static int comparison_screen(int r){
    for(unsigned i=3;i<15;i++)say(i,WHITE,"");
    say(3,WHITE,"MBOOT/SKTEST.BIN");
    if(!r || r==SLOT_DIFF){
        say(5,GREEN,"SLOT CRC OK");
        if(!r)say(7,GREEN,"251 SECTORS MATCH");
        else{
            char count[]="000 SECTORS DIFFER",first[]="FIRST SECTOR 0X00";
            unsigned n=volume.changes;
            for(unsigned i=3;i;){count[--i]='0'+n%10;n/=10;}
            first[15]="0123456789ABCDEF"[volume.first_diff>>4];
            first[16]="0123456789ABCDEF"[volume.first_diff&15];
            say(7,AMBER,count);say(8,WHITE,first);
        }
    }else say(6,AMBER,r==SLOT_FLASH_FAIL?"FLASH READ ERROR":
        r==BAD_DATA?"BAD SLOT OR CRC":r==BAD_LENGTH?"BAD SLOT LENGTH":result_text(r));
    say(10,WHITE,"NO WRITES");
    say(12,AMBER,"USB OFF - UNPLUG");
    say(13,WHITE,"REC EXIT OR 60 SEC");
    for(unsigned i=0;i<6000;i++){
        int k=friendly_tick();
        if(k<0)return TIMER_FAILED;
        if(k&8)break;
    }
    return r;
}
#endif
static int scan(uint32_t id){
#ifdef RAM_BROWSER
    volume.comparing=0;
#endif
    volume.catalog.count=0;
#ifndef HOST_TEST
    uint32_t saved_clock=FM1_CLK_CON1;
    // Never take over a running timer with an incompatible configuration.
    if((FM1_T4_CON&1u) && ((FM1_T4_CON&255u)!=9u || FM1_T4_PRD!=0xffffffffu))
        return TIMER_FAILED;
    uint32_t con=FM1_T4_CON,cnt=FM1_T4_CNT,prd=FM1_T4_PRD;
    fm1_time_init();
    start=fm1_ticks();
    if(friendly_tick()<0 || start==fm1_ticks()){
        if(!(con&1u)){FM1_T4_CON=0;FM1_T4_PRD=prd;FM1_T4_CNT=cnt;FM1_T4_CON=con;}
        return TIMER_FAILED;
    }
#endif
    int r=friendly_fm1_usb(&volume,scratch,id,friendly_marker,status,elapsed);
#ifndef HOST_TEST
    FM1_CLK_CON1=(FM1_CLK_CON1&~3u)|(saved_clock&3u);
    if(!(con&1u)){FM1_T4_CON=0;FM1_T4_PRD=prd;FM1_T4_CNT=cnt;FM1_T4_CON=con;}
#endif
    return r;
}
#endif
int friendly_session(uint32_t id){
    for(unsigned i=0;i<15;i++)say(i,WHITE,"");
    say(0,GREEN,"FRIENDLY FM SWITCH");
    say(1,WHITE,"0.9 RAM TEST");
#ifdef SMK_PREVIEW
    (void)id;
    say(3,GREEN,"SMK-37 FAMILY");
    say(5,WHITE,"DISPLAY TEST ONLY");
    say(7,AMBER,"USB HOST OFF");
    return hold_result(0);
#else
    if(id!=0x856014 && id!=0xb36014)return 33;
    say(1,WHITE,"FM-1 FILE BROWSER");
    say(3,WHITE,"KEEP MAC CONNECTED");
    say(4,GREEN,"OCT- SLOT PREVIEW");
    say(6,WHITE,"OR BROWSE ON BATTERY");
    say(7,WHITE,"DISCONNECT MAC");
    say(8,WHITE,"FIT POWERED USB");
    say(9,GREEN,"THEN PRESS OCT+");
    say(10,AMBER,"REC TO CANCEL");
    say(11,WHITE,"60 SEC TIMEOUT");
    unsigned armed=0,released=0,held=0;
    for(unsigned t=0;t<6000;t++){
        int k=friendly_tick();
        if(k<0)return TIMER_FAILED;
        if(k&8)return CANCELLED;
        if(released<20){released=k?0:released+1;continue;}
        if(!armed && k==1)return preview_slot();
        if(!armed && k==2){
            armed=1;released=0;
            for(unsigned row=3;row<=9;row++)say(row,WHITE,"");
            say(7,WHITE,"MAC UNPLUGGED?");
            say(8,GREEN,"HOLD PLAY 1 SEC");
            continue;
        }
        if(!armed || k!=4){held=0;if(k)released=0;continue;}
        if(++held<100)continue;
        for(unsigned i=3;i<13;i++)say(i,WHITE,"");
        int result=scan(id);
#ifdef RAM_BROWSER
        if(volume.comparing)return comparison_screen(result);
#endif
        if(volume.catalog.count)return browse(result);
        say(11,result?AMBER:GREEN,result==TIMER_FAILED?"TIMER BUSY":result_text(result));
        say(12,WHITE,"USB OFF - UNPLUG");
        if(result==HUB_ERROR || result==TIMEOUT){
            if(result==HUB_ERROR)show_host_error(volume.host_error,volume.device_class);
            else usb_text(8,volume.attached?"NO DISK READY":"NO USB SIGNAL");
            say(13,WHITE,"60 SEC TO EXIT");
            for(unsigned i=0;i<6000;i++)if(friendly_tick()<0)return TIMER_FAILED;
            return result;
        }
        return hold_result(result);
    }
    return CANCELLED;
#endif
}
