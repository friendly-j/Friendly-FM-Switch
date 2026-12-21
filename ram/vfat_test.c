// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../probe.c"
static unsigned char disk[4][512];
static void put32(uint8_t *p,unsigned v){
    for(int i=0;i<4;i++)p[i]=(uint8_t)(v>>(8*i));
}
static int rd(uint32_t b,uint8_t *dst){
    assert(b<4);memcpy(dst,disk[b],512);return 0;
}
static uint8_t *slot(unsigned i){
    assert(i<48);return disk[1+i/16]+32*(i%16);
}
static unsigned add(unsigned i,const char *s){
    unsigned len=strlen(s),n=(len+12)/13;
    uint8_t *shortname=slot(i+n);
    memcpy(shortname,"AMB123~1FWS",11);shortname[11]=32;shortname[26]=4;
    unsigned char sum=0;
    for(int j=0;j<11;j++)sum=(unsigned char)((sum>>1)|(sum<<7))+shortname[j];
    for(unsigned k=n;k;k--){
        unsigned char *e=slot(i++);
        e[0]=k+(k==n?64:0);e[11]=15;e[13]=sum;
        for(unsigned j=0;j<13;j++){
            unsigned pos=2*j+(j<5?1:j<11?4:6),ix=13*(k-1)+j;
            unsigned v=ix<len?(unsigned char)s[ix]:ix==len?0:65535;
            e[pos]=v;e[pos+1]=v>>8;
        }
    }
    return i+1;
}
static void reset(void){
    memset(disk,0,sizeof disk);
    put32(disk[0]+8,3);put32(disk[0]+12,4);put32(disk[0]+16,0xfffffff);
    for(unsigned i=0;i<15;i++)slot(i)[0]=229;
}
static struct catalog *scan(void){
    static struct probe p;
    memset(&p,0,sizeof p);
    p.capacity=4;p.read=rd;p.spc=1;p.data=1;p.clusters=3;
    assert(collect(&p,2,&p.catalog)==0);
    return &p.catalog;
}
int main(void){
    reset();
    unsigned i=add(15,"fmini-1-fm1-2.6.0.fwsc");
    i=add(i,"._amb-1.3.3.fwsc");
    i=add(i,"frasil-3.5.FwSc");
    i=add(i,"amb-1.3.3.FWS");
    i=add(i,"file.fwsc.txt");
    i=add(i,"hidden.fwsc");slot(i-1)[11]|=2;
    memcpy(slot(i),"CHECK   FWS",11);
    struct catalog *list=scan();
    assert(list->count==4);
    assert(!strcmp(list->files[0].name,"fmini-1-fm1-2.6.0.fwsc"));
    assert(!strcmp(list->files[1].name,"frasil-3.5.FwSc"));
    assert(!strcmp(list->files[2].name,"amb-1.3.3.FWS"));
    assert(!strcmp(list->files[3].name,"CHECK.FWS"));
    for(unsigned j=0;j<5;j++){
        reset();add(15,"frasil-3.5.fwsc");
        if(j==0)slot(17)[0]='Z';
        if(j==1)slot(16)[0]=2;
        if(j==2)slot(15)[26]=1;
        if(j==3)slot(16)[13]++;
        if(j==4)slot(15)[0]=85;
        assert(!scan()->count);
    }
    for(unsigned n=6;n<=256;n++){
        char name[257];
        memset(name,'a',n-5);strcpy(name+n-5,".fwsc");
        reset();add(15,name);list=scan();
        assert(list->count==(n<=255));
        if(n<=60)assert(!strcmp(list->files[0].name,name));
        else if(n<=255)assert(!strcmp(list->files[0].name+55,".fwsc"));
    }
    puts("PASS VFAT across clusters, aliases, hidden files, malformed records, lengths 6-256");
}
