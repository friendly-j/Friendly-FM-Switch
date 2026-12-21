// SPDX-License-Identifier: GPL-3.0-only
// FM-1 only. Preview m-apps Slots v1 payload using the existing scratch buffer.
// No USB access, filesystem calls or flash commands other than the read bridge.
extern int friendly_slot_sector(unsigned sector,uint8_t *dest);
static int preview_slot(void){
    unsigned count=0;
    uint32_t crc=0xffffffffu;
    for(unsigned row=3;row<15;row++)say(row,WHITE,"");
    say(3,GREEN,"FM-1 SLOT PREVIEW");
    say(5,WHITE,"READING FLASH");
    say(10,AMBER,"NO BACKUP WRITTEN");
    say(12,WHITE,"REC EXIT");
    for(unsigned sector=4;sector<255;sector++){
        int k=friendly_tick();
        if(k<0)return TIMER_FAILED;
        if(k&8)return CANCELLED;
        if(friendly_slot_sector(sector,scratch)){
            say(5,AMBER,"FLASH READ ERROR");
            return hold_result(44);
        }
        unsigned j=0;
        while(j<4096 && scratch[j]==255)j++;
        if(sector!=4 && j==4096)continue;
        count++;
        for(j=0;j<4096;j++){
            crc^=scratch[j];
            for(unsigned b=0;b<8;b++)crc=(crc>>1)^((crc&1)?0xedb88320u:0);
        }
    }
    crc^=0xffffffffu;
    char digits[]="000 SECTORS";
    for(unsigned i=3;i;){digits[--i]=(char)('0'+count%10);count/=10;}
    char label[]="SLOT CRC 00000000";
    for(unsigned i=17;i>9;){label[--i]="0123456789ABCDEF"[crc&15];crc>>=4;}
    say(5,WHITE,digits);
    say(7,GREEN,label);
    say(13,WHITE,"60 SEC TO EXIT");
    for(unsigned i=0;i<6000;i++){
        int k=friendly_tick();
        if(k<0)return TIMER_FAILED;
        if(k&8)break;
    }
    return 0;
}
