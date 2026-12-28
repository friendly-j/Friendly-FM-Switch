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
banks=[('OMNI CHORD',[data['CHORD']]*4),('OMNI HARP',[data['HARP']]+[[a+m*b for a,b in zip(data['HARP_BASE'],data['HARP_MOD'])] for m in (0,.61,1.22)])]

def cycle(x,n,harmonics):
    coeff=[sum(v*cmath.exp(-2j*math.pi*k*i/len(x)) for i,v in enumerate(x))/len(x) for k in range(1,harmonics+1)]
    return [2*sum((a*cmath.exp(2j*math.pi*k*i/n)).real for k,a in enumerate(coeff,1)) for i in range(n)]

def emit():
    result=['','']
    for name,frames in banks:
        full=[cycle(x,256,16) for x in frames]; low=[cycle(x,64,8) for x in frames]
        # One shared gain per bank, preserving relative shimmer levels across frames and mips.
        gain=15000/max(abs(v) for f in full+low for v in f)
        for k,fs in enumerate((full,low)):
            result[k]+=' { /* '+name+'; Chordian CC0 wave shapes */\n'
            for frame in fs:
                q=[round(v*gain) for v in frame]
                assert max(map(abs,q))<=15000
                result[k]+='  {\n'+''.join('   '+','.join(map(str,q[i:i+16]))+',\n' for i in range(0,len(q),16))+'  },\n'
            result[k]+=' },\n'
    return result
p=src/'sillage_wt_frames.h';s=p.read_text();assert '#define WT_NBANKS 5u' in s
s=s.replace('#define WT_NBANKS 5u','#define WT_NBANKS 7u').replace('"SPECTRAL","STRINGS"','"SPECTRAL","STRINGS","OMNI CHORD","OMNI HARP"')
s=s.replace('/* Original Sillage expressive tables, generated offline. No commercial wave data. */','/* Original Sillage expressive tables, plus Chordian CC0 wave shapes via FoMni. */')
full,low=emit()
for symbol,rows in [('WT_FRAMES',full),('WT_LOW_FRAMES',low)]:
    a=s.index('static const int16_t '+symbol+'[');end=s.index('\n};',a);s=s[:end]+'\n'+rows.rstrip('\n')+s[end:]
p.write_text(s)
p=src/'eng_wavetable.c';s=p.read_text();anchor='static const preset_t WT_PRESETS[]={'
assert s.count(anchor)==1
end=s.index('\n};',s.index(anchor))
# 3.74 Hz shimmer, centered on the two adjacent modulation frames; no new render path.
# Dry presets; normal FX available. Envelopes and cutoff approximate the source's chord/pluck articulation.
s=s[:end]+'''
 {"OMNI CHORD",{5,0,0,0,127,0,0,0},{0,60,121,71},0,0,FX(0,0,0,0),TAG(PT_KEYS)},
 {"OMNI HARP",{6,85,82,41,103,0,0,0},{0,98,0,102},24,0,FX(0,0,0,0),TAG(PT_PLUCK)},
 {"OMNI PURE",{6,0,0,0,103,0,0,0},{0,98,0,102},24,0,FX(0,0,0,0),TAG(PT_PLUCK)},'''+s[end:]
p.write_text(s)
p=src/'ui_draw.c';s=p.read_text();assert s.count('#define FG_VERSION "BETA 6.1"')==1;p.write_text(s.replace('#define FG_VERSION "BETA 6.1"','#define FG_VERSION "BETA 6.2"'))
