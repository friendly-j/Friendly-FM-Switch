from pathlib import Path
root=Path('firmware/src')
def edit(f,a,b,n=1):
 p=root/f;s=p.read_text();assert s.count(a)==n,(f,a,s.count(a));p.write_text(s.replace(a,b))
# No new serialized fields or buffers: PAN codes above the signed pan range.
edit('core.h','static uint32_t fg_hold_notes[4];','''enum { FG_PAN_KEY=64, FG_PAN_RAND, FG_PAN_ALT, FG_PAN_CENTER };
static inline int fg_pan_value(int pan){return pan>63?0:pan;}
static inline int fg_pan_dynamic(int pan){return pan>=FG_PAN_KEY&&pan<=FG_PAN_ALT;}
static inline int fg_sustain(const track_t *t){return t->p[P_AORDER]>=2;}
static inline int fg_key_hold(const track_t *t){return t->p[P_AHOLD]||fg_sustain(t);}
static inline int fg_arp_mode(const track_t *t){return fg_sustain(t)?0:t->p[P_AMODE];}
static uint32_t fg_hold_notes[4];''')
edit('params.c','static const char *const N_ORDER[] = {"SOLO", "ALL"};','static const char *const N_ORDER[] = {"SOLO", "ALL", "SUS", "SUSAL"};')
edit('params.c','[P_PAN] = PD("PAN", F_BIPCT, -64, 63, 0),','[P_PAN] = PD("PAN", F_BIPCT, -64, FG_PAN_CENTER, FG_PAN_CENTER),')
edit('params.c','''    *unit = "";
    fmt_named = d->fmt == F_ENUM;''','''    *unit = "";
    fmt_named = d->fmt == F_ENUM;
    if(d==&TP[P_PAN] && v>63){
        static const char *const pn[]={"S","?","L/R","C"};
        str_cpy(val,pn[clamp(v-FG_PAN_KEY,0,3)],6);fmt_named=1;return;
    }''')
edit('params.c','''    return enum_step(d, v, clamp(v + steps, d->min, d->max));''','''    if(d==&TP[P_PAN])return clamp(fg_pan_value(v)+steps,-64,63);
    return enum_step(d, v, clamp(v + steps, d->min, d->max));''')
# All raw signed offsets remain valid; explicit C is new default and does not
# apply the legacy factory spread, while stored legacy numeric C still does.
edit('ui_input.c','''                int pos=*vp<0?-1:*vp>0?1:0;
                pos=clamp(pos+(s>0?1:-1),-1,1);
                *vp=(int16_t)(pos<0?-64:pos>0?63:0);''','''                static const int16_t pan_modes[]={-64,FG_PAN_CENTER,63,FG_PAN_KEY,FG_PAN_RAND,FG_PAN_ALT};
                int pos=*vp<0?0:*vp==0||*vp==FG_PAN_CENTER?1:*vp<=63?2:*vp-FG_PAN_KEY+3;
                pos=clamp(pos+(s>0?1:-1),0,5);
                *vp=pan_modes[pos];''')
edit('ui_input.c','''    *vp = (int16_t)clamp(*vp + accel(EN_K1 + slot, steps, d->max - d->min), d->min, d->max);''','''    if(id==P_PAN)*vp=(int16_t)clamp(fg_pan_value(*vp)+accel(EN_K1+slot,steps,127),-64,63);
    else *vp = (int16_t)clamp(*vp + accel(EN_K1 + slot, steps, d->max - d->min), d->min, d->max);''')
edit('ui_draw.c','''            if(c==3){val[0]=*vp<0?'L':*vp>0?'R':'C';val[1]=0;unit="";}''','''            if(c==3 && *vp<=63){val[0]=*vp<0?'L':*vp>0?'R':'C';val[1]=0;unit="";}''')
edit('ui_graph.c','''    if (!pan) {
        v[0] = 'C';''','''    if(pan>63){static const char *const pn[]={"S","?","L/R","C"};str_cpy(v,pn[clamp(pan-FG_PAN_KEY,0,3)],6);return;}
    if (!pan) {
        v[0] = 'C';''')
edit('ui_graph.c','int32_t pan = clamp(t->p[P_PAN], -64, 63), rv','int32_t pan = clamp(t->p[P_PAN], -64, FG_PAN_CENTER), rv')
# Standard MIDI pan CC still spans only the traditional bipolar range.
edit('midi_control.c','''    int32_t v = d->min + ((int32_t)value * (d->max - d->min) + 63) / 127;''','''    int32_t v = d->min + ((int32_t)value * ((id==P_PAN?63:d->max) - d->min) + 63) / 127;''')
# Never let modulation accidentally turn ordinary pan into a discrete mode.
edit('mod.c','''            uint32_t id = mod_param(d);
            const param_desc_t *pd''','''            uint32_t id = mod_param(d);
            if(id==P_PAN && fg_pan_dynamic(p[id]))continue;
            const param_desc_t *pd''')
edit('mod.c','''        t->p[id] = (int16_t)clamp(mw->keep[j] + off[j], pd->min, pd->max);''','''        t->p[id] = (int16_t)clamp((id==P_PAN?fg_pan_value(mw->keep[j]):mw->keep[j]) + off[j], pd->min, id==P_PAN?63:pd->max);''')
# Dynamic pan uses the existing two far-side subtraction buffers, even on
# monophonic voices; one 32-sample temporary on stack, no additional global RAM.
# Put the heavier function in XIP, leaving fast RAM code within its limit.
edit('voice.c','''static uint32_t track_render_sends(track_t *t, int32_t *out, uint32_t n, int32_t *send)''','''static __attribute__((noinline)) int fg_note_pan(const track_t *t,const voice_t *v)
{
    int w=t->p[P_SPRD]?((t->p[P_SPRD]+1)>>1):40;
    int p=t->p[P_PAN];
    if(p==FG_PAN_KEY)return (clamp(((int)v->note-60)*4,-64,64)*w)>>6;
    if(p==FG_PAN_RAND)return (v->mrnd*w)>>15;
    return v->side?w:-w;
}
static __attribute__((noinline)) void fg_voice_pan_render(track_t *t,voice_t *v,int32_t *out,uint32_t n,const vmod_t *m,int32_t *send)
{
    int32_t vb[CTL],pan=fg_note_pan(t,v),w=pan<0?-pan:pan;
    int32_t *sd=pan>0?SPREAD_BUF(t):LPAN_BUF(t);
    AUDIO_FAR(spread_clear)(vb);
    if(t->engine==ENGI_SAMPLE && v->s[4]>=0x8000)smx_render(t,v,(uint32_t)(t-trk),vb,n,m);
    else ENGINES[t->engine]->render(t,v,vb,n,m);
    for(unsigned i=0;i<n;i++){
        int32_t x=vb[i];out[i]+=x;
        if(w)sd[i]+=(x*w)>>6;
        if(send)send[i]+=x;
    }
}
static uint32_t track_render_sends(track_t *t, int32_t *out, uint32_t n, int32_t *send)''')
edit('voice.c','''        if (lane_send || (t->lpan_on && t->p[P_LPAN0 + lane]))''','''        if(t->lpan_on==2)
            fg_voice_pan_render(t,v,out,n,&m,lane_send);
        else if (lane_send || (t->lpan_on && t->p[P_LPAN0 + lane]))''')
# Alternation on note starts, not on each unison voice or just allocations.
edit('voice.c','''    e->note_on(t, v);
    if (sounding''','''    e->note_on(t, v);
    if(t->p[P_PAN]==FG_PAN_ALT)v->side=t->sp_alt;
    if (sounding''')
edit('voice.c','''        t->sp_alt ^= 1u;''','''        if(t->p[P_PAN]!=FG_PAN_ALT)t->sp_alt ^= 1u;''')
edit('voice.c','''            v->side = (uint8_t)(i & 1u);''','''            if(t->p[P_PAN]!=FG_PAN_ALT)v->side = (uint8_t)(i & 1u);''')
edit('voice.c','''            v->note = (uint8_t)note;
            v->pitch16 = (int32_t)note * 16;''','''            v->note = (uint8_t)note;
            if(t->p[P_PAN]==FG_PAN_ALT)v->side=t->sp_alt;
            v->pitch16 = (int32_t)note * 16;''')
edit('voice.c','''    vel = mod_note(t, note, vel);''','''    if(t->p[P_PAN]==FG_PAN_ALT)t->sp_alt^=1u;
    vel = mod_note(t, note, vel);''')
# Normalize extended PAN before every numeric mixing calculation.
p=root/'fx.c';s=p.read_text()
assert s.count('pan = t->p[P_PAN]')==5
s=s.replace('pan = t->p[P_PAN]','pan = fg_pan_value(t->p[P_PAN])')
s=s.replace('t->lpan_on = drum_engine(t->engine) && lanes_panned(t);','t->lpan_on = fg_pan_dynamic(t->p[P_PAN]) ? 2 : drum_engine(t->engine) && lanes_panned(t);')
s=s.replace('t->spread_on = !t->lpan_on && t->p[P_SPRD] > 0','t->spread_on = !t->lpan_on && t->p[P_PAN]!=FG_PAN_CENTER && t->p[P_SPRD] > 0')
p.write_text(s)
# SUS/SUSAL bypass ARP stepping, always latch even with HOLD OFF.
# Existing SOLO/ALL remain as Beta 7.4; HOLD still controls them.
p=root/'seq.c';s=p.read_text()
# Effective ARP mode everywhere, including event bookkeeping and transition cleanup.
s=s.replace('t->p[P_AMODE]','fg_arp_mode(t)')
s=s.replace('t->p[P_AHOLD]','fg_key_hold(t)')
s=s.replace('trk[song.sel].p[P_AHOLD]','fg_key_hold(&trk[song.sel])')
s=s.replace('t->p[P_AORDER]?8u:1u','(t->p[P_AORDER]&1)?8u:1u')
s=s.replace('if(!t->p[P_AORDER])','if(!(t->p[P_AORDER]&1))')
p.write_text(s)
for f in ('voice.c','eng_fm6.c','eng_sample.c','eng_omni.c'):
 p=root/f;s=p.read_text();s=s.replace('!t->p[P_AMODE] && fg_hold_track','!fg_arp_mode(t) && fg_hold_track').replace('!p[P_AMODE] && fg_hold_track','!fg_arp_mode(t) && fg_hold_track');p.write_text(s)
edit('midi_control.c','!t->p[P_AMODE] || kb_sol[k] == in_solo','!fg_arp_mode(t) || kb_sol[k] == in_solo')
edit('ui_input.c','if(TSEL->p[P_AHOLD]) {','if(fg_key_hold(TSEL)) {')
edit('ui_input.c','on |= trk[k].p[P_AMODE] && trk[k].nheld;','on |= fg_arp_mode(&trk[k]) && trk[k].nheld;')
edit('ui_draw.c','#define FG_VERSION "BETA 7.4"','#define FG_VERSION "BETA 7.5"')

edit('ui_draw.c','if (id == P_SPRD && trk_vmode(t) != V_POLY && trk_vmode(t) != V_UNISON)','if (id == P_SPRD && !fg_pan_dynamic(t->p[P_PAN]) && trk_vmode(t) != V_POLY && trk_vmode(t) != V_UNISON)')
