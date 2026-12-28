/* SPDX-License-Identifier: GPL-3.0-only
 * Chordian CC0 wave shapes and envelope/filter model via Charles Vestal's FoMni.
 * Dedicated fixed-point voice engine; the Groovebox owns allocation, MIDI, FX and sequencing.
 * Not a port of FoMni's rhythm player or the global plate reverb. */
#include "fg_omni_tables.h"
static const char *const OM_MODES[]={"CHORD","HARP","PURE","BASS"};
static inline int32_t om_wave(unsigned wave,uint32_t ph,unsigned mip){
    const int16_t *w=mip?OM_LOW[wave]:OM_FULL[wave];
    unsigned bits=mip?6:7, sh=32-bits, a=ph>>sh;
    int32_t x=w[a],y=w[(a+1)&((1u<<bits)-1)];
    return x+mulq15(y-x,(ph>>(sh-15))&32767);
}
static void om_note_on(track_t*t,voice_t*v){
    (void)t;v->s[0]=0;v->s[1]=1<<24;v->s[2]=v->s[3]=v->s[4]=0;
    unsigned n=v->note, i=clamp(((int)n-42)/5,0,12);
    v->ph[1]=(uint32_t)(((i&1)?27*i:14*i)*11930465u)+0x58E38E39u;
    v->ph[2]=v->ph[0]>>1;
    if(n<72)v->side=0;else v->side=1;
}
static int om_done(track_t*t,voice_t*v){(void)t;return v->s[1]<=0&&v->s[2]<=4;}
static void om_render(track_t*t,voice_t*v,int32_t*out,uint32_t n,const vmod_t*m){
    const int16_t*p=t->p;
    unsigned type=clamp(p[P_E0],0,3), harp=type==1||type==2;
    uint32_t ph=v->ph[0], sh=v->ph[1], bp=v->ph[2], inc=m->inc, note=v->note;
    unsigned mip=inc>=0x02AAAAAAu, high=inc>=0x10000000u, i;
    int32_t e=v->s[1], g=v->s[2], y1=v->s[3], y2=v->s[4];
    int32_t eq=e>>9, gain1=0,gain2=0,mod=0,c=0;
    int32_t vel=v->vel*258;
    unsigned si=clamp(((int)note-42)/5,0,12);
    if(harp){
        int32_t v1=type==2?0:p[P_E1]*258,v2=type==2?32767:p[P_E2]*258;
        gain1=mulq15(v1,32767-(v2>>1))*6/5;
        gain2=mulq15(v2,32767-(v1>>1))*102/100;
        int32_t wave=OM_SHAPE[sh>>25];
        mod=mulq15((wave+32768)*61/100,32767-(int32_t)si*1927);
        mod=mulq15(mod,p[P_E3]*258);
        // Chordian: c96=(.15+.85*e)*k; transform to 44.1kHz, via a small approximation table.
        int32_t k=OM_CUTOFF[note], c96=mulq15(k,4915+mulq15(eq,27852));
        c=clamp(c96*2-(mulq15(c96,c96)>>1),1,32767);
        c=mulq15(c,8192+p[P_E4]*193);
        // Original cubic decay, duration = .366 + 2.734*sustain.
        int32_t cube=mulq15(mulq15(eq,eq),eq);
        int32_t rate=OM_RATE[p[P_E5]&127];
        int32_t d=(rate>>4)*((11141+cube*8+cube/2)>>4)>>7;
        // A pluck rings after key-up, but explicit voice kill and engine changes still work.
        e=clamp(e-d,0,1<<24);
        unsigned root=note;
        for(i=0;i<NVOICE;i++)if(t->v[i].active&&t->v[i].gate&&t->v[i].note<root)root=t->v[i].note;
        sh+=OM_SHIM_INC[root%12]*n;
    }else{
        // Chord drops to 95% and holds; bass follows the original envelope release.
        int32_t d=type==3?OM_BASS_DEC:OM_CHORD_DEC;
        if(v->gate)e=e>15938355?clamp(e-d,15938355,1<<24):e;
        else {int32_t rel=OM_RELEASE[p[P_E5]&127];e=clamp(e-rel,0,1<<24);}
        gain1=type==3?24576:19661; // chord gain compensated for Groovebox voice normalization
        // Optional octave bass on the lowest currently held chord tone, not every chord note.
        if(type==0&&p[P_E6]){
            unsigned lowest=note;
            for(i=0;i<NVOICE;i++)if(t->v[i].active&&t->v[i].gate&&t->v[i].note<lowest)lowest=t->v[i].note;
            if(lowest==note&&v->gate)gain2=p[P_E6]*193;
        }
        // The bass layer is smoothed in the sample loop.
    }
    int32_t target=e>>9;
    for(i=0;i<n;i++){
        int32_t x;
        g+=((target-g)*1638)>>15;
        if(harp){
            int32_t a=high?sine_i(ph)/2:om_wave(1,ph,mip);
            if(!high)a+=mulq15(om_wave(2,ph,mip),mod);
            int32_t b=high?sine_i(ph)/2:om_wave(0,ph,mip);
            y1+=mulq15(a-y1,c); y2+=mulq15(b-y2,c);
            x=mulq15(y1,gain1)+mulq15(y2,gain2);
        }else if(type==3){
            x=high?sine_i(ph)/2:om_wave(4,ph,mip)+mulq15(om_wave(5,ph,mip),32767-mulq15(eq,eq));
            x=mulq15(x,gain1);
        }else{
            x=mulq15(high?sine_i(ph)/2:om_wave(3,ph,mip),gain1);
            int32_t bass=om_wave(4,bp,inc>=0x05555555u)+mulq15(om_wave(5,bp,inc>=0x05555555u),32767-mulq15(eq,eq));
            y1+=((gain2-y1)*1638)>>15;
            x+=mulq15(bass,y1);
        }
        ph+=inc;bp+=inc>>1;
        x=mulq15(mulq15(clamp(x,-32768,32767),g),vel);
        out[i]+=voice_amp(x,m,i);
    }
    v->s[1]=e;v->s[2]=g;v->s[3]=y1;v->s[4]=y2;
    v->ph[0]=ph;v->ph[1]=sh;v->ph[2]=bp;
}
static const preset_t OMNI_PRESETS[]={
 {"OMNI CHORD",{0,102,57,127,127,63,80,0},{0,60,127,110},0,0,FX(0,0,0,18),TAG(PT_KEYS)},
 {"OMNI HARP",{1,102,57,127,127,63,0,0},{0,60,127,110},0,0,FX(0,0,0,28),MORE({P_SPRD,76}),TAG(PT_PLUCK)},
 {"OMNI PURE",{2,0,127,0,127,63,0,0},{0,60,127,110},0,0,FX(0,0,0,18),MORE({P_SPRD,76}),TAG(PT_PLUCK)},
 {"OMNI BASS",{3,0,0,0,127,82,0,0},{0,60,127,110},0,0,FX(0,0,0,0),TAG(PT_BASS)},
};
static const engine_t ENG_OMNI={
 .name="OMNI",.page_title={"OMNI","TONE"},
 .edit={
 {"VOICE",OM_MODES,0,3,0,F_ENUM,0},{"VOICE 1",0,0,127,102,F_PCT,0},
 {"VOICE 2",0,0,127,57,F_PCT,0},{"SHIMMER",0,0,127,127,F_PCT,0},
 {"BRIGHT",0,0,127,127,F_PCT,0},{"SUSTAIN",0,0,127,63,F_PCT,0},
 {"BASS",0,0,127,80,F_PCT,0},{"",0,0,0,0,F_INT,0}
 },.presets=OMNI_PRESETS,.npresets=NELEM(OMNI_PRESETS),
 .note_on=om_note_on,.render=om_render,.ownenv=1,.done=om_done,.knob={P_E0,P_E1,P_E2,P_E5}
};
