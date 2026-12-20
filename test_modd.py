"""Run the same tests with MODD's real read-command code and a mock USB bulk transport."""
import sys, subprocess, tempfile
from pathlib import Path
root=Path(sys.argv[1]).resolve()/'firmware'
here=Path(__file__).resolve().parent
host=(root/'hal/fm1_usb_host.h').read_text()
msc=(root/'src/usb/msc/usb_msc.c').read_text()
def span(s,a,b):
    start=s.index(a)
    return s[start:s.index(b,start)]
test=(here/'test.c').read_text().replace('int state;', 'int state;uint8_t addr,ep0_mps,ep0_mps_msc,lun,ep_in,ep_out,csw_status,max_packet;uint32_t sector_size;')
test=test.replace('static int usb_host_read_sectors(', 'static int virtual_disk(').replace('dev=0;uhost.state=0;', 'dev=0;uhost.state=0;uhost.sector_size=512;')
bridge=span(host,'#define CBW_SIGNATURE','static void usb_host_init')+r"""
static usb_cbw_t request;
static void msc_bot_recovery(void){assert(0);}
#define usb_host_sie_wr(a,b) ((void)0)
#define modd_log_int(a,b) ((void)0)
#define modd_log_hex(a,b,c) ((void)0)
#define usb_bulk_in(a,b,c,d,e,f) receive(e,f)
#define usb_bulk_out(a,b,c,d,e,f) send_request(e,f)
static int send_request(const uint8_t *a,unsigned n){
    assert(n==31);memcpy(&request,a,n);
    assert(request.dCBWSignature==CBW_SIGNATURE && request.bmCBWFlags==128);
    assert(request.bCBWCBLength==10 && request.CBWCB[0]==0x28);
    assert(request.dCBWDataTransferLength==512 && !request.CBWCB[7] && request.CBWCB[8]==1);
    return 31;
}
static int receive(uint8_t *a,unsigned n){
    if(n==13){
        usb_csw_t reply={CSW_SIGNATURE,request.dCBWTag,0,0};
        memcpy(a,&reply,n);return 13;
    }
    assert(n==512);
    uint8_t *b=request.CBWCB+2;
    uint32_t l=(uint32_t)b[0]<<24|(uint32_t)b[1]<<16|(uint32_t)b[2]<<8|b[3];
    return virtual_disk(l,a,1)?-1:512;
}
"""
bridge+=span(msc,'static uint32_t msc_tag','static int msc_test_unit_ready')
bridge+=span(msc,'static int msc_read_sectors','static int msc_write_sectors')
bridge+=span(host,'static int usb_host_read_sectors','static int usb_host_write_sectors')
test=test.replace('#include "modd_probe.inc"',bridge+'\n#include "modd_probe.inc"')
if len(sys.argv)>2:
    test=(here/'dualtest.c').read_text().replace('#include "test.c"',test)
with tempfile.TemporaryDirectory() as td:
    src=Path(td)/'commands.c'
    src.write_text(test)
    exe=Path(td)/'commands'
    subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-I.',str(src),'probe.c','-DSWITCH_LIBRARY','library.c','-o',str(exe)],cwd=here,check=True)
    subprocess.run([str(exe)]+[str(Path(f).resolve()) for f in sys.argv[2:]],cwd=here,check=True)
