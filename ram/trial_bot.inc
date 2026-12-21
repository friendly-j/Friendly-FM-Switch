// SPDX-License-Identifier: GPL-3.0-only
// Only single-block transfers, SYNCHRONIZE CACHE(10) and REQUEST SENSE.
// Do not retry, or issue further commands on a transport error.
enum { BOT_OFF=1,BOT_SEND,BOT_DATA,BOT_STATUS,BOT_TAG,BOT_RESIDUE,
       BOT_REJECT,BOT_PHASE,BOT_TIMEOUT,BOT_STALL };
static int trial_command(uint8_t op,uint32_t lba,uint8_t *block){
    if(uhost.state!=UHOST_MSC_READY || !usb_host_connected() ||
       uhost.sector_size!=512 || !uhost.max_packet || uhost.max_packet>64)return BOT_OFF;
    if(op==0x35){if(lba || block)return BOT_OFF;}
    else if(op==3){if(lba || !block)return BOT_OFF;}
    else if((op!=0x28 && op!=0x2a) || !block || lba>=uhost.capacity)return BOT_OFF;
    usb_cbw_t cb={0};
    usb_csw_t status;
    msc_select();
    cb.dCBWSignature=CBW_SIGNATURE;
    cb.dCBWTag=++msc_tag;
    cb.dCBWDataTransferLength=op==3?18:block?512:0;
    cb.bmCBWFlags=(op==0x28 || op==3)?128:0;
    cb.bCBWLUN=uhost.lun;
    cb.bCBWCBLength=op==3?6:10;
    cb.CBWCB[0]=op;
    if(op==3)cb.CBWCB[4]=18;
    else{
        for(unsigned i=0;i<4;i++)cb.CBWCB[2+i]=(uint8_t)(lba>>(24-i*8));
        cb.CBWCB[8]=block?1:0;
    }
    int n=MSC_BULK_OUT(uhost.ep_out,(const uint8_t *)&cb,31);
    if(n!=31)return n==-3?BOT_TIMEOUT:n==-1?BOT_STALL:BOT_SEND;
    unsigned residue=0;
    if(op==3){
        n=MSC_BULK_IN(uhost.ep_in,block,18);
        if(n<8 || n>18)return BOT_DATA;
        residue=18-(unsigned)n;
    }
    if(op==0x28 && MSC_BULK_IN(uhost.ep_in,block,512)!=512)return BOT_DATA;
    if(op==0x2a && MSC_BULK_OUT(uhost.ep_out,block,512)!=512)return BOT_DATA;
    n=MSC_BULK_IN(uhost.ep_in,(uint8_t *)&status,13);
    if(n!=13)return n==-3?BOT_TIMEOUT:n==-1?BOT_STALL:BOT_STATUS;
    if(status.dCSWSignature!=CSW_SIGNATURE || status.dCSWTag!=cb.dCBWTag)return BOT_TAG;
    if(status.dCSWDataResidue!=residue)return BOT_RESIDUE;
    if(status.bCSWStatus)return status.bCSWStatus==1?BOT_REJECT:BOT_PHASE;
    if(op==3 && (block[0]&127)<0x72 && residue>4)return BOT_DATA;
    return 0;
}
static unsigned sync_error,have_sense,current_sense;
static uint8_t sense_code[3];
static int trial_sync(void){
    fm1_wdt_feed();
    sync_error=trial_command(0x35,0,0);
    current_sense=have_sense=0;
    if(sync_error==BOT_REJECT){
        uint8_t s[18]={0};
        if(!trial_command(3,0,s)){
            unsigned type=s[0]&127;
            // Deferred errors do not describe the command just sent.
            current_sense=(type==0x70 && s[2]==5) || (s[0]==0x72 && s[1]==5);
            if((type==0x70 || type==0x71) && s[7]>=6){
                sense_code[0]=s[2]&15;sense_code[1]=s[12];sense_code[2]=s[13];have_sense=1;
            }else if(type==0x72 || type==0x73){
                sense_code[0]=s[1]&15;sense_code[1]=s[2];sense_code[2]=s[3];have_sense=1;
            }
        }
    }
    return sync_error!=0;
}
static int unsupported_sync(void){
    return sync_error==BOT_REJECT && current_sense && have_sense &&
           sense_code[0]==5 && sense_code[1]==0x20 && sense_code[2]==0;
}
static void sync_detail(void){
    static const char *const names[]={"OK","DISCONNECTED","COMMAND SEND","DATA ERROR",
        "SHORT STATUS","BAD STATUS TAG","RESIDUE","COMMAND REJECTED","PHASE ERROR","TIMEOUT","STALL"};
    usb_text(8,names[sync_error]);
    if(have_sense){
        char label[]="SENSE 00 00 00";
        for(unsigned i=0;i<3;i++){
            label[6+i*3]="0123456789ABCDEF"[sense_code[i]>>4];
            label[7+i*3]="0123456789ABCDEF"[sense_code[i]&15];
        }
        usb_text(9,label);
    }else if(sync_error==BOT_REJECT)usb_text(9,"NO SENSE DETAILS");
}
