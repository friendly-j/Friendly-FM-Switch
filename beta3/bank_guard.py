# SPDX-License-Identifier: GPL-3.0-only
"""Handle recognisable incomplete bank commits without erasing unknown data."""
from pathlib import Path
p=Path("firmware/src/bank.c")
s=p.read_text()
old='''        if(h.magic==BK_MAGIC){
            if(bk_head(i,&h)||bk_body(i,&h))return 0;
            continue;
        }
        if(!memcmp(bk_buf+32,fg_pending,sizeof fg_pending))continue;
        for(unsigned j=0;j<256;j++)if(bk_buf[j]!=255)return 0;
        if(bk_read(base+256,bk_buf,BK_LEN))return 0;
        for(unsigned j=0;j<BK_LEN;j++)if(bk_buf[j]!=255)return 0;'''
new='''        unsigned pending=!memcmp(bk_buf+32,fg_pending,sizeof fg_pending);
        if(h.magic==BK_MAGIC){
            // A fully committed header with a bad body is NOT safe to ignore.
            // Only an interrupted header bearing our pending marker may fall back.
            if(!bk_head(i,&h)){
                if(bk_body(i,&h))return 0;
                continue;
            }
            if(pending)continue;
            return 0;
        }
        if(pending)continue;
        // During the marker's first program, a reset can leave some zero bits
        // unwritten. Tolerate only the direction NOR programming can take,
        // and only when every byte outside the marker is still erased.
        const uint8_t *m=(const uint8_t *)fg_pending;
        for(unsigned j=0;j<256;j++){
            if(j>=32&&j<32+sizeof fg_pending){
                if((bk_buf[j]&m[j-32])!=m[j-32])return 0;
            }else if(bk_buf[j]!=255)return 0;
        }
        if(bk_read(base+256,bk_buf,BK_LEN))return 0;
        for(unsigned j=0;j<BK_LEN;j++)if(bk_buf[j]!=255)return 0;'''
assert s.count(old)==1
s=s.replace(old,new)
old='''    uint32_t k;
    for (k = 0; k < NTRK; k++)
        (void)trk_keep(k);
    if (!keep_waiting())return 0;
    return pat_flush_one() ? 2 : 1;'''
new='''    uint32_t k,failed=0;
    for (k = 0; k < NTRK; k++)
        failed|=trk_keep(k)!=0;
    if (!keep_waiting())return failed?2:0;
    return pat_flush_one() ? 2 : 1;'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
