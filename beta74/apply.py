from pathlib import Path
import re
root=Path('firmware/src')
def edit(file,old,new,count=1):
    p=root/file;s=p.read_text()
    assert s.count(old)==count,(file,old,s.count(old))
    p.write_text(s.replace(old,new))
p=root/'engines.c';s=p.read_text()
a=s.index('static const uint8_t ENGINE_ORDER[NENG_SHOWN] = {')
b=s.index('};',a)+2
p.write_text(s[:a]+'''static const uint8_t ENGINE_ORDER[NENG_SHOWN] = {
    0,                           /* ANALOG */
#if FELUCCA_FM4
    1,                           /* DIGITAL */
#endif
    ENGI_DRUM, ENGI_DRUMX, ENGI_FM6, 3, 11, ENGI_OMNI, 2, 4, /* LOFI NOISE OMNI PHASE SAMPLE */
#if FELUCCA_SLICE
    ENGI_SLICE,
#endif
    6, 5, ENGI_WAVETABLE,         /* TRIO VOICE WAVETABLE */
};'''+s[b:])
# HOLD predicate is used by the per-engine render paths, no new voice state.
edit('core.h','static uint8_t fg_hold_track=255;','''static uint8_t fg_hold_track=255;
static uint8_t fg_mix_trim=1; /* new projects: unity track faders with legacy -4 dB output reserve */''')
# sample loop points measured from the existing five ADPCM piano zones, not new samples.
edit('eng_sample.c','static void sample_note_on(track_t *t, voice_t *v)','''/* Phase-matched sustain loops from the existing piano sample tails.
 * Normal playback retains its original unlooped zones. */
static const smp_zone_t FG_PIANO_HOLD[5]={
 {0,9922,6448,7056,19661,576,-6006,56,0,42,1},
 {4962,9922,4908,5515,19661,768,9353,60,43,54,1},
 {9924,9922,7312,7969,19661,960,4182,46,55,66,1},
 {14886,9922,7256,8117,19661,1152,-1162,59,67,78,1},
 {19848,9922,7384,8105,19661,1344,-315,43,79,127,1}
};
static void sample_note_on(track_t *t, voice_t *v)''')
edit('eng_sample.c','''    if (pos > z->le && z->looped && loop) {''','''    int32_t sample=v->s[0];
    if (pos > z->le && z->looped && loop) {''')
edit('eng_sample.c','''    return v->s[0];
}''','''    return sample;
}''')
edit('eng_sample.c','''    uint32_t i, frac = v->ph[1];''','''    int hold=v->gate && !p[P_AMODE] && fg_hold_track==(uint32_t)(t-trk)
        && (fg_hold_notes[v->note>>5] & (1u<<(v->note&31u)));
    if(hold && (uint32_t)v->s[4]<5u)z=&FG_PIANO_HOLD[v->s[4]];
    int loop=hold || p[P_E3];
    uint32_t i, frac = v->ph[1];''')
edit('eng_sample.c','sample_next(z, v, p[P_E3])','sample_next(z, v, loop)',2)
# Keep the pluck envelope audible without striking again. Normal plucks unchanged.
edit('eng_omni.c','''        e=clamp(e-d,0,1<<24);''','''        int hold=v->gate && !p[P_AMODE] && fg_hold_track==(uint32_t)(t-trk)
            && (fg_hold_notes[note>>5] & (1u<<(note&31u)));
        e=clamp(e-d,hold?(1<<22):0,1<<24);''')
# FM6: floor only audible carriers after attack; leave modulation envelope shape intact.
edit('eng_fm6.c','''    p = fm6_eff[tr].p;
    if (!v->gate && n->down)''','''    p = fm6_eff[tr].p;
    n->rsv=(uint8_t)(v->gate && !t->p[P_AMODE] && fg_hold_track==tr
        && (fg_hold_notes[v->note>>5] & (1u<<(v->note&31u))));
    if (!v->gate && n->down)''')
edit('fm6_core.c','''        uint32_t ams = FM6_AMSENS[op[FP_AMS] & 3u];''','''        if(n->rsv && n->env[k].down && n->env[k].ix && ((car>>k)&1u)){
            int32_t peak=op[FP_L1];
            if(op[FP_L1+1]>peak)peak=op[FP_L1+1];
            if(op[FP_L1+2]>peak)peak=op[FP_L1+2];
            int32_t floor=((fm6_scaleout(peak)>>1)*64+n->env[k].outlevel-4256-768);
            if(floor>16 && level<floor*65536)level=n->env[k].level=floor*65536;
        }
        uint32_t ams = FM6_AMSENS[op[FP_AMS] & 3u];''')
edit('seq.c','''    if(!(e->oneshot||e->sampled||e->ownenv))return;''','''    /* Pitched voices sustain instead of repeating their attack. Drums and
     * slice playback keep rhythmic HOLD behaviour. */
    if(t->engine==ENGI_OMNI||t->engine==ENGI_FM6||
        (t->engine==ENGI_SAMPLE && t->p[P_E0]<SMP_NSETS))return;
    if(!(e->oneshot||e->sampled||e->ownenv))return;''')
# HOME's second strip (not the performance strip) selects three detents.
edit('ui_input.c','''        if (ui.home) {
            int16_t *vp;
            const param_desc_t *d = home_param(k, &vp);
            *vp = (int16_t)param_turn(d, *vp, accel(EN_K1 + k, s, d->fmt == F_ENUM ? 0 : d->max - d->min));''','''        if (ui.home) {
            int16_t *vp;
            const param_desc_t *d = home_param(k, &vp);
            if(k==3){
                int pos=*vp<0?-1:*vp>0?1:0;
                pos=clamp(pos+(s>0?1:-1),-1,1);
                *vp=(int16_t)(pos<0?-64:pos>0?63:0);
            }else *vp = (int16_t)param_turn(d, *vp, accel(EN_K1 + k, s, d->fmt == F_ENUM ? 0 : d->max - d->min));''')
edit('ui_draw.c','if(c==3){pan_txt(val,*vp);unit="";}','if(c==3){val[0]=*vp<0?\'L\':*vp>0?\'R\':\'C\';val[1]=0;unit="";}')
# Right extreme is fully right, and a spread track remains at that extreme.
p=root/'fx.c';s=p.read_text()
s=s.replace('4096 - (pan > 0 ? pan * 64 : 0)','(pan==63?0:4096 - (pan > 0 ? pan * 64 : 0))')
s=s.replace('4096 - (pa > 0 ? pa * 64 : 0)','(pa==63?0:4096 - (pa > 0 ? pa * 64 : 0))').replace('4096 - (pb > 0 ? pb * 64 : 0)','(pb==63?0:4096 - (pb > 0 ? pb * 64 : 0))')
s=s.replace('int32_t pa = clamp(pan - s, -64, 63)', 'if(pan==-64||pan==63)s=0;\n    int32_t pa = clamp(pan - s, -64, 63)')
a='int32_t mg = fx_usb_fixed ? MASTER_FULL : (int32_t)song.master_q12;   /* (USB LEVEL FIXED: MASTER after) */'
assert s.count(a)==2
s=s.replace(a,a+'\n    if(fg_mix_trim)mg=(mg*2584+2048)>>12;')
p.write_text(s)
edit('params.c','[P_LEVEL] = PD("LEVEL", F_DB, 0, 127, 104),','[P_LEVEL] = PD("LEVEL", F_DB, 0, 127, 112),')
# Existing project record size, IDs and storage map stay unchanged. rsv was unused;
# save a marker in the zero-filled extension, old projects keep original gain.
edit('project.c','''        if(ae_at+64+sizeof form+4+sizeof q->fx3_values>PROJ_NAME_AT(f))return 0;''','''        if(ae_at+64+sizeof form+8+sizeof q->fx3_values>PROJ_NAME_AT(f))return 0;
        if(q->rsv==0x74)memcpy(b+ae_at+68+sizeof form+sizeof q->fx3_values,"MX74",4);''')
edit('project.c','''        memset(q->fx3_values,0,sizeof q->fx3_values);''','''        if(ae_at+72+sizeof form+sizeof q->fx3_values<=end &&
           !memcmp(b+ae_at+68+sizeof form+sizeof q->fx3_values,"MX74",4))q->rsv=0x74;
        memset(q->fx3_values,0,sizeof q->fx3_values);''')
edit('project.c','''    p->phys = PROJ_PHYS;
#if FELUCCA_LEGACY''','''    p->phys = PROJ_PHYS;
    p->rsv=fg_mix_trim?0x74:0;
#if FELUCCA_LEGACY''')
edit('project.c','''    seq_stop();
    memset((void*)poly_pending_len''','''    seq_stop();
    fg_mix_trim=p->rsv==0x74;
    memset((void*)poly_pending_len''')
edit('project.c','''    h=as_mix(h,&song.sel,sizeof song.sel);''','''    h=as_mix(h,&song.sel,sizeof song.sel);
    h=as_mix(h,&fg_mix_trim,sizeof fg_mix_trim);''')
# Set only when the new project actually succeeds.
edit('project.c','''    lists_clear();
    scene_forget();''','''    lists_clear();
    fg_mix_trim=1;
    scene_forget();''')
edit('ui_draw.c','#define FG_VERSION "BETA 7.3"','#define FG_VERSION "BETA 7.4"')
