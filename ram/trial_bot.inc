// SPDX-License-Identifier: GPL-3.0-only
// Restrict the diagnostic to one-block reads, one-block writes and cache sync.
// Never retry a failed transfer. The outcome of a failed write is unknown.
static int trial_command(uint8_t op,uint32_t lba,uint8_t *block){
    if(uhost.state!=UHOST_MSC_READY || !usb_host_connected() ||
       uhost.sector_size!=512 || !uhost.max_packet || uhost.max_packet>64)return -1;
    if(op==0x35){if(lba || block)return -1;}
    else if((op!=0x28 && op!=0x2a) || !block || lba>=uhost.capacity)return -1;
    usb_cbw_t cb={0};
    usb_csw_t status;
    msc_select();
    cb.dCBWSignature=CBW_SIGNATURE;
    cb.dCBWTag=++msc_tag;
    cb.dCBWDataTransferLength=block?512:0;
    cb.bmCBWFlags=op==0x28?128:0;
    cb.bCBWLUN=uhost.lun;
    cb.bCBWCBLength=10;
    cb.CBWCB[0]=op;
    for(unsigned i=0;i<4;i++)cb.CBWCB[2+i]=(uint8_t)(lba>>(24-i*8));
    cb.CBWCB[8]=block?1:0;
    if(MSC_BULK_OUT(uhost.ep_out,(const uint8_t *)&cb,31)!=31)return -1;
    if(op==0x28 && MSC_BULK_IN(uhost.ep_in,block,512)!=512)return -1;
    if(op==0x2a && MSC_BULK_OUT(uhost.ep_out,block,512)!=512)return -1;
    if(MSC_BULK_IN(uhost.ep_in,(uint8_t *)&status,13)!=13)return -1;
    return status.dCSWSignature==CSW_SIGNATURE && status.dCSWTag==cb.dCBWTag &&
           !status.dCSWDataResidue && !status.bCSWStatus?0:-1;
}
