# SPDX-License-Identifier: GPL-3.0-only
"""Add Beta 3 cases to a temporary copy of the E7 host harness."""
import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text()
a='''    puts("PASS sample boundaries, blank, unknown tails, forged headers, legacy bank, damaged payload and 17 interrupted write points");'''
b='''    // The old committed chunk must survive a reset while programming its next
    // marker or commit header. The scanner must not claim foreign data.
    unsigned spare=(first+1)%BK_NSECT;
    memset(bk_ram[spare],255,4096);
    const uint8_t *marker=(const uint8_t *)fg_pending;
    bk_ram[spare][32]=marker[0]|0x80;
    assert(section_store_ok());bank_boot();assert(bk.sect[0]==first+1);
    bk_ram[spare][32]=0;assert(!section_store_ok());
    memset(bk_ram[spare],255,4096);
    bk_ram[spare][32]=marker[0];
    bk_ram[spare][256]=0;assert(!section_store_ok());
    memset(bk_ram[spare],255,4096);
    memcpy(bk_ram[spare]+32,fg_pending,sizeof fg_pending);
    memcpy(bk_ram[spare],&((uint32_t){BK_MAGIC}),4);
    assert(section_store_ok());bank_boot();assert(bk.sect[0]==first+1);
    puts("PASS partial pending marker, foreign-bit rejection, incomplete commit and intact previous bank");
    puts("PASS sample boundaries, blank, unknown tails, forged headers, legacy bank, damaged payload and 17 interrupted write points");'''
assert s.count(a)==1
p.write_text(s.replace(a,b))
# Enable only the target autosave functions in the simulator. All other
# hardware paths remain off. The caller restores project.c after the tests.
p=Path("firmware/src/project.c")
s=p.read_text()
a="static void autosave_poll(void)\n{\n#if FELUCCA_FLASH"
b='''#if defined(FG_AUTOSAVE_TEST)
static uint8_t flash_ok=1,fg_test_obj[sizeof(project_store_t)];
static unsigned fg_test_len,fg_test_writes;
#define OBJ_AUTOSAVE 99u
static int st_save(uint32_t obj,const void *src,uint32_t n){
    if(obj!=OBJ_AUTOSAVE||n>sizeof fg_test_obj)return -1;
    memcpy(fg_test_obj,src,n);fg_test_len=n;fg_test_writes++;return 0;
}
static int st_load(uint32_t obj,void *dst,uint32_t n){
    if(obj!=OBJ_AUTOSAVE||!fg_test_len||fg_test_len>n)return -1;
    memcpy(dst,fg_test_obj,fg_test_len);return (int)fg_test_len;
}
#endif
static void autosave_poll(void)
{
#if FELUCCA_FLASH || defined(FG_AUTOSAVE_TEST)'''
assert s.count(a)==1
s=s.replace(a,b)
a='''static int autosave_boot(int allowed)
{
    int rc = 0;
#if FELUCCA_FLASH'''
assert s.count(a)==1
p.write_text(s.replace(a,a+' || defined(FG_AUTOSAVE_TEST)'))
p=Path(sys.argv[1])
s=p.read_text().replace('#include "host.inc"','#define FG_AUTOSAVE_TEST 1\n#include "host.inc"').replace('int main(int argc,char**argv){','#include "autosave_test.h"\nint main(int argc,char**argv){').replace(' ui_power_on();frame();bank_boot();',' ui_power_on();frame();bank_boot();\n if(argc==3&&!strcmp(argv[2],"autosave")){beta3_autosave_test();return 0;}')
p.write_text(s)
p=p.with_name("test.sh")
s=p.read_text().replace('    "$tmp/$board" "$board" blanklive','    "$tmp/$board" "$board" autosave\n    "$tmp/$board" "$board" blanklive')
p.write_text(s)
