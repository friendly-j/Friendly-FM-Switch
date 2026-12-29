from pathlib import Path
root=Path('firmware/src')
def edit(f,a,b,n=1):
 p=root/f;s=p.read_text();assert s.count(a)==n,(f,a,s.count(a));p.write_text(s.replace(a,b))
# A step can store a chord but cannot store two different onsets within it.
# Only merge simultaneous/overlapping onsets. A later released-and-repressed
# gesture landing on the same step during this pass replaces the live gesture,
# keeping the pre-existing overdub material. No project format changes.
edit('seq.c','static uint8_t rec_tm[NTRK] __attribute__((section(".pool")));','''static uint8_t rec_tm[NTRK] __attribute__((section(".pool")));
typedef struct {
    step_t base;
    uint8_t step, valid;
    uint16_t pass;
    uint32_t held[4];
} fg_rec_group_t;
static fg_rec_group_t fg_rec_group[NTRK] __attribute__((section(".pool")));
static __attribute__((noinline)) void fg_rec_group_reset(unsigned i) {
    memset(&fg_rec_group[i],0,sizeof fg_rec_group[i]);
}
static __attribute__((noinline)) void fg_rec_group_note(unsigned ti, uint32_t idx, uint32_t pass, step_t *s, uint32_t note) {
    fg_rec_group_t *g=&fg_rec_group[ti];
    if(g->valid && g->step==idx && g->pass==(uint16_t)pass) {
        if(!(g->held[0]|g->held[1]|g->held[2]|g->held[3])) *s=g->base;
    } else {
        g->base=*s;g->valid=1;g->step=(uint8_t)idx;g->pass=(uint16_t)pass;
    }
    g->held[note>>5]|=1u<<(note&31u);
}''')
edit('seq.c','    s = &t->step[idx];\n    if (s->time == ST_TIE && rec_poly(t))','''    s = &t->step[idx];
    if(!drum_track(t) && trk_vmode(t)==V_POLY)
        fg_rec_group_note(ti,idx,take_pass[ti]+(next&&idx==0u),s,note);
    if (s->time == ST_TIE && rec_poly(t))''')
edit('seq.c','    int early = t->seq_idx == t->rh_last &&','    fg_rec_group[ti].held[note>>5]&=~(1u<<(note&31u));\n    int early = t->seq_idx == t->rh_last &&')
edit('seq.c','        t->rh_n = 0;\n        t->rat_left = 0;','        t->rh_n = 0;\n        fg_rec_group_reset(i);\n        t->rat_left = 0;')
edit('seq.c','        trk[i].rh_n = 0;                           /* a recorded note held over the stop: as far as it got */','        trk[i].rh_n = 0;                           /* a recorded note held over the stop: as far as it got */\n        fg_rec_group_reset(i);')
edit('seq.c','        if ((pr >> i) & 1u) {\n            midi_forget_track(i);','''        if (!((song.rec>>i)&1u) && fg_rec_group[i].valid) fg_rec_group_reset(i);
        if ((pr >> i) & 1u) {
            fg_rec_group_reset(i);
            t->rh_n=0;
            midi_forget_track(i);''')
edit('launch.c','    if (!q->same) {                                /* ((2.0.3, #71)','    if (!q->same) fg_rec_group[k].valid=0;\n    if (!q->same) {                                /* ((2.0.3, #71)')
# Correctly clear tie bits when replacing a note in a mono step, including
# when the previous step had been created in poly mode.
edit('seq.c','            s->n = 0;                               /* a fresh step */\n            s->flags = 0;','            s->n = 0;                               /* a fresh step */\n            s->acc = 0;\n            s->flags = 0;')
edit('ui_draw.c','#define FG_VERSION "BETA 9"','#define FG_VERSION "BETA 9.1"')
