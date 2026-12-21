// SPDX-License-Identifier: MIT
#include "library.h"
static uint32_t word(const uint8_t *p){return p[0]+256u*p[1];}
static uint32_t dword(const uint8_t *p){return word(p)|(word(p+2)<<16);}
static int get(struct probe *p,uint32_t lba){
    if(lba>=p->capacity || ++p->reads>4096) return BAD_CHAIN;
    return p->read(lba,p->sector)?IO_FAIL:0;
}
#define TRY(x) do { int err=(x); if(err) return err; } while(0)
static int mount32(struct probe *p){
    uint8_t *b=p->sector;
    uint32_t base=0,limit=p->capacity;
    TRY(get(p,0));
    if(word(b+510)!=0xaa55) return BAD_MEDIA;
    if(word(b+11)!=512 || (b[0]!=0xeb && b[0]!=0xe9)){
        int i=446;
        for(;i<510;i+=16) if(b[i+4]==11 || b[i+4]==12) break;
        if(i==510) return BAD_FAT;
        base=dword(b+i+8);limit=dword(b+i+12);
        if(!base || base>=p->capacity || limit>p->capacity-base) return BAD_MEDIA;
        TRY(get(p,base));
    }
    uint32_t spc=b[13],r=word(b+14),nf=b[16],sz=dword(b+36),tot=dword(b+32);
    if(word(b+510)!=0xaa55 || word(b+11)!=512 || !spc || (spc&(spc-1)) ||
       !r || !nf || nf>2 || !sz || tot>limit || tot<=r || sz>(tot-r)/nf ||
       word(b+17)||word(b+22)||word(b+19)||word(b+42)) return BAD_FAT;
    p->spc=spc;p->clusters=(tot-r-nf*sz)/spc;
    if(p->clusters<65525 || p->clusters>0x0fffffee || sz<(p->clusters+129)/128) return BAD_FAT;
    uint32_t idx=(b[40]&128)?(b[40]&15):0;
    if(idx>=nf) return BAD_FAT;
    p->fat=base+r+idx*sz;p->data=base+r+nf*sz;
    return 0;
}
static int valid(struct probe *p,uint32_t c){return c>=2 && c-2<p->clusters;}
static int next(struct probe *p,uint32_t *c){
    TRY(get(p,p->fat+*c/128));
    *c=dword(p->sector+4*(*c%128))&0xfffffff;
    return 0;
}
static int find_entry(struct probe *p,uint32_t *c,const char *name,int dir,uint32_t *size){
    // Bounded even for cyclic directory chains.
    for(unsigned step=0;step<128 && valid(p,*c);step++){
        for(unsigned s=0;s<p->spc;s++){
            TRY(get(p,p->data+(*c-2)*p->spc+s));
            for(unsigned i=0;i<512;i+=32){
                uint8_t *e=p->sector+i;
                if(!*e)return NOT_FOUND;
                if(*e==229 || (e[11]&8) || (e[11]&16)!=dir)continue;
                int j=0;while(j<11 && e[j]==name[j])j++;
                if(j!=11)continue;
                if(size)*size=dword(e+28);else if(!dir && dword(e+28)!=PROBE_SIZE)return BAD_LENGTH;
                *c=word(e+26)|(word(e+20)<<16);
                return valid(p,*c)?0:BAD_CHAIN;
            }
        }
        TRY(next(p,c));if(*c>=0xffffff8)return NOT_FOUND;
    }
    return BAD_CHAIN;
}
int probe_run(struct probe *p,sector_reader read,uint32_t sectors,uint8_t *out){
    p->stage=MOUNT_VOLUME;
    p->catalog.count=p->catalog.more=0;
    p->read=read;p->capacity=sectors;p->bytes=p->reads=0;
    TRY(mount32(p));
    uint32_t c=dword(p->sector+44);
    p->stage=FIND_FOLDER;
    TRY(find_entry(p,&c,"MBOOT      ",16,0));
    p->stage=FIND_PATTERN;
    TRY(find_entry(p,&c,"PROBE   BIN",0,0));
    p->stage=CHECK_PATTERN;
    uint32_t state=0x13579bdfu;
    while(p->bytes<PROBE_SIZE){
        if(!valid(p,c))return BAD_CHAIN;
        for(unsigned i=0;i<p->spc && p->bytes<PROBE_SIZE;i++){
            TRY(get(p,p->data+(c-2)*p->spc+i));
            for(unsigned j=0;j<512;j++){
                state=1664525u*state+1013904223u;
                out[p->bytes]=p->sector[j];
                if(out[p->bytes]!=(state>>24))return BAD_DATA;
                p->bytes++;
            }
        }
        TRY(next(p,&c));
    }
    return c>=0xffffff8?OK_PROBE:BAD_CHAIN;
}

#ifdef SWITCH_LIBRARY
struct cursor {struct probe *p;uint32_t c,within;};
static int stream_read(void *ctx,uint8_t *buf){
    struct cursor *f=ctx;struct probe *p=f->p;
    if(f->within==p->spc){TRY(next(p,&f->c));f->within=0;}
    if(!valid(p,f->c))return BAD_CHAIN;
    TRY(get(p,p->data+(f->c-2)*p->spc+f->within++));
    for(unsigned j=0;j<512;j++)buf[j]=p->sector[j];
    return 0;
}
extern int inspect_stream(int (*)(void *,uint8_t *),void *,uint32_t,enum model,struct info *);
int package_scan(struct probe *p,enum model m,struct info *out){
    *out=(struct info){0};
    if(m!=FM1 && m!=SMK37)return WRONG_MODEL;
    p->reads=0;
    TRY(mount32(p));
    uint32_t c=dword(p->sector+44),size=0;
    TRY(find_entry(p,&c,"MBOOT      ",16,0));
    TRY(find_entry(p,&c,m==FM1?"FM1        ":"SMK37      ",16,0));
    TRY(find_entry(p,&c,"CHECK   FWS",0,&size));
    struct cursor cursor={p,c,0};
    return inspect_stream(stream_read,&cursor,size,m,out);
}
#include "vfat.inc"
// Snapshot directory metadata before reading files. Both use the same sector buffer.
static int collect(struct probe *p,uint32_t c,struct catalog *list){
    uint32_t seen[128];
    struct long_name lfn;
    lfn.next=22;
    for(unsigned step=0;step<128 && valid(p,c);step++){
        for(unsigned k=0;k<step;k++)if(seen[k]==c)return BAD_CHAIN;
        seen[step]=c;
        for(unsigned s=0;s<p->spc;s++){
            TRY(get(p,p->data+(c-2)*p->spc+s));
            for(unsigned i=0;i<512;i+=32){
                const uint8_t *e=p->sector+i;
                if(!e[0])return 0;
                if(e[0]==229){lfn.next=22;continue;}
                if(e[11]==15){fragment(&lfn,e);continue;}
                char name[61];
                if(!firmware_name(&lfn,e,name))continue;
                if(list->count==MAX_FILES){list->more=1;return 0;}
                struct candidate *f=&list->files[list->count++];
                for(unsigned j=0;j<sizeof name;j++)if(!(f->name[j]=name[j]))break;
                f->cluster=word(e+26)|(word(e+20)<<16);
                f->size=dword(e+28);
                f->identity[0]=0;
            }
        }
        TRY(next(p,&c));
        if(c>=0xffffff8)return 0;
    }
    return BAD_CHAIN;
}
int fm1_catalog(struct probe *p){
    struct catalog *list=&p->catalog;
    list->count=list->more=p->reads=0;
    TRY(mount32(p));
    uint32_t c=dword(p->sector+44);
    TRY(find_entry(p,&c,"MBOOT      ",16,0));
    TRY(find_entry(p,&c,"FM1        ",16,0));
    int r=collect(p,c,list);
    if(r){list->count=0;return r;}
    if(!list->count)return NOT_FOUND;
    unsigned passed=0;
    for(unsigned i=0;i<list->count;i++){
        struct candidate *f=&list->files[i];
        struct cursor cursor={p,f->cluster,0};
        struct info info;
        p->reads=0;
        f->status=valid(p,f->cluster)?inspect_stream(stream_read,&cursor,f->size,FM1,&info):BAD_CHAIN;
        if(f->status==IO_FAIL){list->count=0;return IO_FAIL;}
        f->resources=f->status?0:info.resources;
        if(!f->status){
            for(unsigned j=0;j<sizeof f->identity;j++){
                f->identity[j]=info.identity[j];
                if(!info.identity[j])break;
            }
            passed++;
        }
    }
    return passed?0:list->files[0].status;
}
#endif

#if defined(RAM_BROWSER) && defined(SWITCH_LIBRARY)
#include "ram/compare.inc"
#endif
