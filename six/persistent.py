# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
src=Path("firmware/src")
def change(name,a,b):
 p=src/name
 s=p.read_text()
 assert s.count(a)==1,(name,a)
 p.write_text(s.replace(a,b))
exec(Path(__file__).with_name("performance.py").read_text())
f="bank.c"
# After boot no sector headers are live. Use five bytes per empty pattern
# until a note is written or its chunk commits. No audio-thread flash writes.
change(f,'            ok[best] = 0;\n        }','''            ok[best] = 0;
        }
    memset(&startup,0,sizeof startup);''')
change(f,'static int pat_read(uint32_t id, uint8_t *r)','''static unsigned blank_first(void){
    if(BK_ON)for(unsigned j=0;j<BK_POOL;j++)if(startup.ram.timing[j][0])return j;
    return BK_POOL;
}
static void blank_read(unsigned id,uint8_t *r){
    rec_empty(r,0);memcpy(r+2,startup.ram.timing[id],5);
}
static int pat_read(uint32_t id, uint8_t *r)''')
change(f,'    else if (!bk.len[id % BK_POOL] || !bk.sect[c] ||','''    else if(id<BK_POOL&&startup.ram.timing[id][0])blank_read(id,r);
    else if (!bk.len[id % BK_POOL] || !bk.sect[c] ||''')
change(f,'    pend_id[i] = (uint8_t)(id % BK_POOL);','''    startup.ram.timing[id%BK_POOL][0]=0;
    pend_id[i] = (uint8_t)(id % BK_POOL);''')
change(f,'    if (i == PEND_N)\n        return 0;\n    c = bk_chunk(pend_id[i]);','''    unsigned first=i<PEND_N?pend_id[i]:blank_first();
    if(first>=BK_POOL)return 0;
    c=bk_chunk(first);''')
change(f,'        if (bk_write(c))\n            return 2;\n        bk_lens(c);','''        for(unsigned j=0;j<BK_PER;j++){
            unsigned id=c*BK_PER+j;
            if(startup.ram.timing[id][0])blank_read(id,bk_buf+j*BK_REC);
        }
        if (bk_write(c))return 2;
        bk_lens(c);
        memset(startup.ram.timing+c*BK_PER,0,5*BK_PER);''')
change(f,'return pend_free() == PEND_N ? 0u : pend_free() ? 1u : 2u;', 'return pend_free()==PEND_N&&blank_first()==BK_POOL?0u:pend_free()?1u:2u;')
change(f,'    while (pend_free() < PEND_N)\n        if (pat_flush_one())\n            return 2;\n    return rc;', '    while(keep_waiting())if(pat_flush_one())return 2;\n    return rc;')
change(f,'    if (pend_free() == PEND_N)\n        return 0;','    if (!keep_waiting())return 0;')
change('chain_simple.c','        if(pat_keep_now(id,bk_rec))return 0;', '''        if(BK_ON&&song.playing){
            memcpy(startup.ram.timing[id],bk_rec+2,5);
            bk.len[id]=bk_rec[2]-64;bk.div[id]=bk_rec[3]-64;bk.gen++;
        }else if(pat_keep_now(id,bk_rec))return 0;''')
change('ui_draw.c','    cv_blit(0,154);','''    cv_text_in(0,51-AF_S_CAP_Y,240,&AF_S,"E7 EMULATOR ONLY",blue,bg);
    cv_blit(0,154);''')
