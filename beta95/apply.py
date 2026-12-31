from pathlib import Path
root=Path('firmware/src')
def edit(file,old,new):
    p=root/file; s=p.read_text()
    assert s.count(old)==1,(file,old,s.count(old))
    p.write_text(s.replace(old,new,1))
edit('ui_draw.c','#define FG_VERSION "BETA 9.4"','#define FG_VERSION "BETA 9.5"')
# Cold, main-loop data; formats, alignments and capacities unchanged.
edit('upreset.c','static up_bank_t up_bank[UP_SLOTS / UP_PER_BANK];','static up_bank_t up_bank[UP_SLOTS / UP_PER_BANK] __attribute__((section(".pool"),aligned(4)));')
edit('storage.c','static uint8_t st_buf[ST_PAYLOAD_MAX] __attribute__((aligned(4)));','static uint8_t st_buf[ST_PAYLOAD_MAX] __attribute__((section(".pool"),aligned(4)));')
edit('ui.c','static undo_t undo_ring[UNDO_N] __attribute__((section(".ramx")));','static undo_t undo_ring[UNDO_N] __attribute__((section(".pool")));')
# Retain the format's eight-track structs but stop reserving active queue state for two nonexistent parts.
edit('voice.c','} sq[NTRK];','} sq[NPART];')
edit('voice.c','for (k = 0; k < NTRK; k++)\n        for (j = 0; j < sq[k].n;)','for (k = 0; k < NPART; k++)\n        for (j = 0; j < sq[k].n;)')
edit('voice.c','for (k = 0; k < NTRK; k++) {\n        const track_t *t = &trk[k];\n        uint32_t m = sq[k].fresh','for (k = 0; k < NPART; k++) {\n        const track_t *t = &trk[k];\n        uint32_t m = sq[k].fresh')
edit('voice.c','if (!sq_in || !t->p[P_STRUM]','if (k>=NPART || !sq_in || !t->p[P_STRUM]')
edit('voice.c','uint32_t k = (uint32_t)(t - trk) % NTRK, j;\n    for (j = 0; j < sq[k].n;)','uint32_t k = (uint32_t)(t - trk) % NTRK, j;\n    if(k>=NPART)return;\n    for (j = 0; j < sq[k].n;)')
edit('voice.c','if (sq[(uint32_t)(t - trk) % NTRK].n)','if ((uint32_t)(t-trk)<NPART && sq[(uint32_t)(t - trk)].n)')
edit('voice.c','sq[(uint32_t)(t - trk) % NTRK].n = sq[(uint32_t)(t - trk) % NTRK].fresh = 0;','if((uint32_t)(t-trk)<NPART)sq[(uint32_t)(t-trk)].n=sq[(uint32_t)(t-trk)].fresh=0;')
edit('seq.c','sq[i].alt = 0;','if(i<NPART)sq[i].alt = 0;')
# Preserve actual follower order for six playable tracks; legacy tracks cannot influence it.
edit('follow.c','for (i = 0; i < NTRK; i++)\n        if ((l = (uint32_t)trk[i].p[P_FOLLOW] - 1u) < NTRK && l != i)','for (i = 0; i < NPART; i++)\n        if ((l = (uint32_t)trk[i].p[P_FOLLOW] - 1u) < NPART && l != i)')
edit('follow.c','for (i = 0; i < NTRK; i++)\n            if (((led >> i) & 1u) != pass)','for (i = 0; i < NPART; i++)\n            if (((led >> i) & 1u) != pass)')
edit('seq.c','for (i = 0, ord = fol_order(); i < NTRK; i++, ord >>= 4)','for (i = 0, ord = fol_order(); i < NPART; i++, ord >>= 4)')
# Preserve the 32 KiB slicer allocation: the global performance effect loop borrows the entire space.
