# SPDX-License-Identifier: GPL-3.0-only
# Instrument wave shapes from Jan125's CC0 Chordian via Charles Vestal's FoMni.
# Generate band-limited, fixed-point cycles; no rhythm patterns or sample recordings imported.
from pathlib import Path
import cmath, json, math, re
base=Path(__file__).resolve().parent
src=Path('firmware/src')
data=json.loads((base/'waves.json').read_text())['waves']
assert all(len(x)==100 for x in data.values())
# Existing bank and preset IDs stay unchanged. Harp position zero is the plain voice;
# positions 1/3, 2/3, 1 are the shimmer base plus increasing modulation wave.
banks=[('OMNI CHORD',[data['CHORD']]),('OMNI HARP',[data['HARP']]+[[a+m*b for a,b in zip(data['HARP_BASE'],data['HARP_MOD'])] for m in (0,.61,1.22)])]

def cycle(x,n,harmonics):
    coeff=[sum(v*cmath.exp(-2j*math.pi*k*i/len(x)) for i,v in enumerate(x))/len(x) for k in range(1,harmonics+1)]
    return [2*sum((a*cmath.exp(2j*math.pi*k*i/n)).real for k,a in enumerate(coeff,1)) for i in range(n)]

def emit():
    result=['','']
    for name,frames in banks:
        full=[cycle(x,128,16) for x in frames]; low=[cycle(x,64,8) for x in frames]
        # One shared gain per bank, preserving relative shimmer levels across frames and mips.
        gain=15000/max(abs(v) for f in full+low for v in f)
        for k,fs in enumerate((full,low)):
            result[k]+=' /* '+name+'; Chordian CC0 wave shapes */\n'
            for frame in fs:
                q=[round(v*gain) for v in frame]
                assert max(map(abs,q))<=15000
                result[k]+='  {\n'+''.join('   '+','.join(map(str,q[i:i+16]))+',\n' for i in range(0,len(q),16))+'  },\n'
    return result
p=src/'sillage_wt_frames.h';s=p.read_text();assert '#define WT_NBANKS 5u' in s
s=s.replace('#define WT_NBANKS 5u','#define WT_NBANKS 7u\n#define WT_ORIGINAL_BANKS 5u').replace('[WT_NBANKS][WT_NFRAMES]', '[WT_ORIGINAL_BANKS][WT_NFRAMES]').replace('"SPECTRAL","STRINGS"','"SPECTRAL","STRINGS","OMNI CHORD","OMNI HARP"')
s=s.replace('/* Original Sillage expressive tables, generated offline. No commercial wave data. */','/* Original Sillage expressive tables, plus Chordian CC0 wave shapes via FoMni. */')
full,low=emit()
# Five unique new cycles: one shared chord and four harp frames. 128/64 points retain 16/8 harmonics.
s+='\nstatic const int16_t OMNI_FULL[5][128]={\n'+full+'};\nstatic const int16_t OMNI_LOW[5][64]={\n'+low+'};\n'
p.write_text(s)
p=src/'eng_wavetable.c';s=p.read_text();anchor='static const preset_t WT_PRESETS[]={'
assert s.count(anchor)==1
# Original waveform fetches are unchanged; compact new cycles share the same mip and interpolation path.
old='static inline int32_t wt_frame(uint32_t bank,uint32_t frame,uint32_t ph){return wt_read(WT_FRAMES[bank][frame],ph,8);}'
new='''static inline int32_t wt_frame(uint32_t bank,uint32_t frame,uint32_t ph){
 if(bank>=WT_ORIGINAL_BANKS)return wt_read(OMNI_FULL[bank==5u?0u:frame+1u],ph,7);
 return wt_read(WT_FRAMES[bank][frame],ph,8);
}
static inline int32_t wt_low_frame(uint32_t bank,uint32_t frame,uint32_t ph){
 if(bank>=WT_ORIGINAL_BANKS)return wt_read(OMNI_LOW[bank==5u?0u:frame+1u],ph,6);
 return wt_read(WT_LOW_FRAMES[bank][frame],ph,6);
}'''
assert s.count(old)==1;s=s.replace(old,new)
old='int32_t a=wt_read(WT_LOW_FRAMES[bank][f],ph,6),b=wt_read(WT_LOW_FRAMES[bank][g],ph,6);'
assert s.count(old)==1;s=s.replace(old,'int32_t a=wt_low_frame(bank,f,ph),b=wt_low_frame(bank,g,ph);')
end=s.index('\n};',s.index(anchor))
# 3.74 Hz shimmer, centered on the two adjacent modulation frames; no new render path.
# Dry presets; normal FX available. Envelopes and cutoff approximate the source's chord/pluck articulation.
s=s[:end]+'''
 {"OMNI CHORD",{5,0,0,0,127,0,0,0},{0,60,121,71},0,0,FX(0,0,0,0),TAG(PT_KEYS)},
 {"OMNI HARP",{6,85,82,41,103,0,0,0},{0,98,0,102},24,0,FX(0,0,0,0),TAG(PT_PLUCK)},
 {"OMNI PURE",{6,0,0,0,103,0,0,0},{0,98,0,102},24,0,FX(0,0,0,0),TAG(PT_PLUCK)},'''+s[end:]
p.write_text(s)
p=src/'ui_draw.c';s=p.read_text();assert s.count('#define FG_VERSION "BETA 6.1"')==1;p.write_text(s.replace('#define FG_VERSION "BETA 6.1"','#define FG_VERSION "BETA 6.2"'))
