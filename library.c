// SPDX-License-Identifier: MIT
// Package inspection only. No flash program, erase, or execute interface.
#include "library.h"
#include <stddef.h>
static int equal(const uint8_t *a,const char *b,unsigned n){
    while(n--)if(*a++!=(uint8_t)*b++)return 0;
    return 1;
}
enum model detect_model(uint32_t id,marker_read read8){
    uint8_t a[8],b[8];
    if(!read8 || read8(0xc1224,a) || read8(0xff000,b))return UNKNOWN;
    if(equal(a,"trimdat",8)||equal(b,"TRIMCOPY",8))return SMK37;
    id&=0xffffffu;
    return id==0x856014 || id==0xb36014 ? FM1 : UNKNOWN;
}
static uint16_t w(const uint8_t *p){return p[0]+256u*p[1];}
static uint32_t d(const uint8_t *p){return w(p)|((uint32_t)w(p+2)<<16);}
static uint16_t advance(uint16_t x){return (uint16_t)((x<<1)^((x&32768)?4129:0));}
static uint16_t crc(uint16_t c,const uint8_t *p,unsigned n){
    while(n--){c^=(uint16_t)(*p++<<8);for(unsigned j=0;j<8;j++)c=advance(c);}
    return c;
}
static void unpack(uint8_t *p,unsigned n){
    uint16_t k=65535;while(n--){*p++^=(uint8_t)k;k=advance(k);}
}
// Bounded, ordered data spans. These offsets refer only to the input file.
struct span { uint32_t start,end; uint16_t expected; };
static int parse(uint8_t *buf,uint32_t size,enum model m,struct info *out,struct span *parts,unsigned *woven){
    unsigned prefix=20,i=0;
    while(prefix<40 && buf[48*prefix+47]==125)prefix++;
    if(prefix==40)return INVALID_PACKAGE;
    for(;i<prefix&&i<20&&buf[48*i+47]!=125;i++)out->identity[i]=(char)(buf[48*i+47]-i-1);
    out->identity[i]=0;
    int fm=i>5&&equal((uint8_t*)out->identity,"FM-1_",5);
    int pro=i>11&&equal((uint8_t*)out->identity,"SMK-37 Pro_",11);
    if(!((m==FM1&&fm)||(m==SMK37&&pro)))return WRONG_MODEL;
    for(unsigned j=0;j<i;j++)if(out->identity[j]<32||out->identity[j]>126)return INVALID_PACKAGE;
    *woven=prefix;for(i=0;i<2048-prefix;i++)buf[i]=buf[i+(i/47<prefix?i/47:prefix)];
    unpack(buf,64);
    unsigned count=w(buf+8);uint32_t len=d(buf+4);
    if(!count||count>12||len>size-prefix||len<64+80*count||
       crc(0,buf+2,62)!=w(buf)||crc(0,buf+64,count*80)!=w(buf+2))return INVALID_PACKAGE;
    unsigned found=0;
    uint32_t previous=64+80*count;
    for(i=0;i<count;i++){
        uint8_t *e=buf+64+i*80;unpack(e,80);
        uint32_t off=d(e+8),n=d(e+12);
        if(off>len||n>len-off)return INVALID_PACKAGE;
        if(n && off<previous)return INVALID_PACKAGE;
        if(n)previous=off+n;
        if(w(e)==100||w(e)==50)continue; // updater data outside the browser check
        if(w(e)==101 || w(e)==102){
            if(!found || !n)return INVALID_PACKAGE;
            if(w(e)==101 && !out->resources && equal(e+64,"res.bin",8)){
                out->resources=1;
            }else if(w(e)==102 && out->resources==1 && equal(e+64,"crcs.bin",9)){
                out->resources=2;
            }else return UNSUPPORTED;
            parts[out->resources]=(struct span){off,off+n,w(e+4)};
            continue;
        }
        if(w(e)!=0)return UNSUPPORTED;
        if(++found!=1||!equal(e+64,"flash.bin",10)||off<64+80*count||n<=0x4000)return INVALID_PACKAGE;
        if(n>0xff000||(m==SMK37&&n>0xc0000))return PROTECTED;
        out->checksum=w(e+4);out->flash_size=n;parts[0]=(struct span){off,off+n,w(e+4)};
    }
    return found?0:INVALID_PACKAGE;
}
typedef int (*next_fn)(void *,uint8_t *);
int inspect_stream(next_fn next,void *context,uint32_t size,enum model model,struct info *out){
    uint8_t buf[2048] __attribute__((aligned(4)));
    *out=(struct info){0};out->file_size=size;
    if(size<2048||size>2097152)return BAD_LENGTH;
    for(unsigned i=0;i<4;i++)if(next(context,buf+512*i))return IO_FAIL;
    struct span parts[3];
    unsigned woven=0;
    int r=parse(buf,size,model,out,parts,&woven);
    if(r)return r;
    if(parts[0].start<1024)return UNSUPPORTED;
    // Keep the current sector across span boundaries, even when two
    // consecutive sections share a sector. No payload-sized allocation.
    uint32_t pos=0,available=2048-woven;
    for(unsigned i=0;i<=out->resources;i++){
        uint16_t c=0;
        uint32_t at=parts[i].start;
        while(at<parts[i].end){
            if(at>=pos+available){
                pos+=available;
                if(next(context,buf))return IO_FAIL;
                available=512;
                continue;
            }
            uint32_t stop=pos+available;
            if(stop>parts[i].end)stop=parts[i].end;
            c=crc(c,buf+(at-pos),stop-at);
            at=stop;
        }
        if(c!=parts[i].expected)return INVALID_PACKAGE;
    }
    return 0;
}
static int file_call(void *f,uint8_t *b){return (*(int (**)(uint8_t *))f)(b);}
int package_file(int (*read_next)(uint8_t *),uint32_t n,enum model m,struct info *out){
    return inspect_stream(file_call,&read_next,n,m,out);
}
const char *result_text(int r){
    static const char *const names[]={"READ OK","NO DRIVE","BAD MEDIA","READ ERROR","NEED FAT32","FILE MISSING","BAD FAT CHAIN","FILE LENGTH","BAD PROBE","USB HOST ERROR","USB TIMEOUT","MODEL MISMATCH","DAMAGED PACKAGE","PROTECTED AREA","UNSUPPORTED FORMAT"};
    return (unsigned)r<sizeof names/sizeof *names?names[r]:"UNKNOWN ERROR";
}
