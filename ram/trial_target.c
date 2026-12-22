// SPDX-License-Identifier: GPL-3.0-only
// Dedicated target. Reuse the read-only FAT parser without exporting its internals.
#include "../probe.c"
#include "trial_pattern.h"
static int unique_entry(struct probe *p,unsigned dir,const char *name,unsigned attr,
                        unsigned length,unsigned *found){
    *found=0;
    for(unsigned s=0;s<p->spc;s++){
        TRY(get(p,p->data+(dir-2)*p->spc+s));
        for(unsigned j=0;j<512;j+=32){
            uint8_t *e=p->sector+j;
            if(!*e)return *found?0:NOT_FOUND;
            if(e[0]==229 || e[11]==15)continue;
            unsigned i=0;
            while(i<11 && e[i]==name[i])i++;
            if(i<11)continue;
            if(*found || (e[11]&~32u)!=attr || dword(e+28)!=length)return BAD_DATA;
            *found=word(e+26)|(word(e+20)<<16);
            if(!valid(p,*found))return BAD_CHAIN;
        }
    }
    return *found?0:NOT_FOUND;
}
int trial_target(struct probe *p,uint32_t *lba){
    p->reads=0;
    TRY(mount32(p));
    const uint8_t *b=p->sector;
    // Narrow scope: two mirrored FATs, 32 KiB clusters, single-cluster directories.
    if(p->spc!=64 || b[16]!=2 || word(b+40) || word(b+14)<8 ||
       dword(b+44)!=2 || b[21]!=248)return BAD_FAT;
    unsigned span=dword(b+36),dir,file,probe;
    TRY(unique_entry(p,2,"MBOOT      ",16,0,&dir));
    TRY(unique_entry(p,dir,"PROBE   BIN",0,PROBE_SIZE,&probe));
    TRY(unique_entry(p,dir,"WRITE22 BIN",0,TRIAL_BYTES,&file));
    unsigned ids[]={2,dir,probe};
    for(unsigned i=0;i<3;i++){
        unsigned c=ids[i];
        for(unsigned j=0;j<i;j++)if(ids[j]==c)return BAD_CHAIN;
        for(unsigned copy=0;copy<2;copy++){
            TRY(get(p,p->fat+copy*span+c/128));
            if((dword(p->sector+4*(c%128))&0xfffffff)<0xffffff8)return BAD_CHAIN;
        }
    }
    // Build a bounded extent list. Every link must agree in both FATs.
    for(unsigned i=0;i<TRIAL_CLUSTERS;i++){
        if(!valid(p,file) || file==2 || file==dir || file==probe)return BAD_CHAIN;
        uint32_t a=p->data+(file-2)*TRIAL_SPC;
        if(a<p->data || a>=p->capacity || TRIAL_SPC>p->capacity-a)return BAD_CHAIN;
        for(unsigned j=0;j<i;j++)if(lba[j]==a)return BAD_CHAIN;
        lba[i]=a;
        unsigned next_file=0;
        for(unsigned copy=0;copy<2;copy++){
            TRY(get(p,p->fat+copy*span+file/128));
            unsigned v=dword(p->sector+4*(file%128))&0xfffffff;
            if(copy && v!=next_file)return BAD_CHAIN;
            next_file=v;
        }
        file=next_file;
    }
    if(file<0xffffff8)return BAD_CHAIN;
    for(unsigned j=0;j<TRIAL_BLOCKS;j++){
        TRY(get(p,trial_lba(lba,j)));
        for(unsigned i=0;i<512;i++)if(p->sector[i]!=trial_seed(j,i))return BAD_DATA;
    }
    return 0;
}
