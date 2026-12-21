// SPDX-License-Identifier: GPL-3.0-only
// Only the FM-1 RAM browser. Reuse the probe buffer after PROBE.BIN.
// First 4096 bytes for live flash, then header and one USB block.
extern int friendly_slot_sector(unsigned,uint8_t *);
static uint32_t slot_crc(uint32_t crc,const uint8_t *data,unsigned n){
    for(unsigned i=0;i<n;i++){
        crc^=data[i];
        for(unsigned b=0;b<8;b++)crc=(crc>>1)^((crc&1)?0xedb88320u:0);
    }
    return crc;
}
int compare_slot(struct probe *p,uint8_t *ram,uint32_t chip,void (*line)(unsigned,const char *)){
    p->reads=0;
    TRY(mount32(p));
    uint32_t c=dword(p->sector+44),size=0;
    TRY(find_entry(p,&c,"MBOOT      ",16,0));
    TRY(find_entry(p,&c,"SKTEST  BIN",0,&size));
    line(6,"CHECKING SKTEST.BIN");
    if(size<4608 || size>512+251*4096 || (size-512)%4096)return BAD_LENGTH;
    struct cursor f={p,c,0};
    uint8_t *h=ram+4096,*block=h+512;
    TRY(stream_read(&f,h));
    if(dword(h)!=0x544f4c53u || h[4]!=1 || word(h+6)!=512 ||
       (slot_crc(~0u,h,508)^~0u)!=dword(h+508))return BAD_DATA;
    if(h[5]!=1 || dword(h+12)!=chip)return WRONG_MODEL;
    if((h[16]&31)!=16 || (h[47]&128))return PROTECTED;
    unsigned count=0;
    for(unsigned i=4;i<255;i++)count+=(h[16+i/8]>>(i%8))&1;
    if(count!=dword(h+8) || count!=(size-512)/4096)return BAD_LENGTH;
    // A single-sector cluster needs one FAT read per data block.
    p->reads=0;
    uint32_t crc=~0u;
    unsigned changes=0,first=0;
    for(unsigned i=4;i<255;i++){
        if(friendly_slot_sector(i,ram))return SLOT_FLASH_FAIL;
        unsigned stored=h[16+i/8]&(1u<<(i%8)),different=0;
        for(unsigned k=0;k<8;k++){
            if(stored){
                TRY(stream_read(&f,block));
                crc=slot_crc(crc,block,512);
            }
            for(unsigned j=0;j<512;j++)
                different|=ram[k*512+j]^(stored?block[j]:255);
        }
        if(different){if(!changes)first=i;changes++;}
    }
    TRY(next(p,&f.c));
    if(f.c<0xffffff8)return BAD_CHAIN;
    if((crc^~0u)!=dword(h+112))return BAD_DATA;
    p->changes=changes;p->first_diff=first;
    return changes?SLOT_DIFF:0;
}
