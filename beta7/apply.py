# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import json, math, cmath, re
base=Path(__file__).resolve().parent
src=Path('firmware/src')
def edit(f,a,b):
 p=src/f;s=p.read_text();assert s.count(a)==1,(f,a,s.count(a));p.write_text(s.replace(a,b))
# Remove only the eight built-in studio zones; the piano and break remain byte-identical.
p=Path('generated/felucca_samples.h');s=p.read_text()
m=re.search(r'(static const uint8_t SMP_DATA\[)78534(\] = \{)([^}]+)\};',s)
assert m
a=[int(x) for x in re.findall(r'\d+',m[3])];assert len(a)==78534
new=m[1]+'47236'+m[2]+'\n'+''.join('    '+','.join(map(str,a[i:min(i+32,47236)]))+',\n' for i in range(0,47236,32))+'};'
s=s[:m.start()]+new+s[m.end():]
m=re.search(r'(static const smp_zone_t SMP_ZONES\[\] = \{\n)(.*?)(\n\};)',s,re.S)
zones=re.findall(r'\{[^}]+\}',m[2]);assert len(zones)==19 and zones[11].startswith('{47236,')
s=s[:m.start()]+m[1]+''.join('    '+z+',\n' for z in zones[:11])+m[3]+s[m.end():]
s=s.replace('#define SMP_STUDIO_COUNT 8u','#define SMP_STUDIO_COUNT 0u');p.write_text(s)
# Legacy acoustic preset IDs alias the synthesized DRUM KIT, without shifting saved IDs.
p=src/'eng_drum.c';s=p.read_text()
s=re.sub(r'#if SMP_STUDIO_COUNT && !BOARD_SMK37\n.*?#endif\n','',s,flags=re.S)
s=re.sub(r'#if SMP_STUDIO_COUNT && BOARD_SMK37\n.*?#endif\n','',s,flags=re.S)
a=s.index('    {"ACCOUSTIC"');b=s.index('\nstatic const engine_t ENG_DRUM',a)
s=s[:a]+'''};
static const uint8_t DRUM_PRESETS_MAP[]={0,1,2,3,4,5,6,7,8,9,10,11,12,255,13,14,15,16,17,18,19,20,21,255,255,255,255,255,255};
'''+s[b:]
s=s.replace('.npresets = NELEM(DRUM_PRESETS),','.npresets = NELEM(DRUM_PRESETS_MAP), .preset_map=DRUM_PRESETS_MAP, .preset_first=0,')
s=s.replace('static uint32_t drum_kit_plays(int32_t v) { return DK_PLAYS[clamp(v, 0, DK_COUNT - 1)]; }','''static uint32_t drum_kit_plays(int32_t v) {
    unsigned k=DK_PLAYS[clamp(v,0,DK_COUNT-1)];
    return k>=DK_USR1 && k<=DK_USR3 && (fg_room_slots&(1u<<(k-DK_USR1))) ? DK_STD:k;
}''')
p.write_text(s)
edit('eng_sample.c','static uint8_t usr_nz[SMP_USER_SLOTS];','static uint8_t fg_room_slots;\nstatic uint8_t usr_nz[SMP_USER_SLOTS];')
edit('eng_sample.c','    usr_nz[k] = 0;\n    slc_user_scan(k, 0);','    fg_room_slots &= (uint8_t)~(1u<<k);\n    usr_nz[k] = 0;\n    slc_user_scan(k, 0);')
edit('eng_sample.c','    usr_nz[k] = (uint8_t)nz;','    usr_nz[k] = (uint8_t)nz;\n    if(nz==8u && !memcmp(h->name,"LIVEROOM",8))fg_room_slots|=(uint8_t)(1u<<k);')
edit('editor.c','    usr_nz[k] = 0;\n    for (i = 0; i < 16u; i++)','    fg_room_slots &= (uint8_t)~(1u<<k);\n    usr_nz[k] = 0;\n    for (i = 0; i < 16u; i++)')
edit('params.c','    v = clamp(v, d->min, d->max);\n    return d->names == N_DRUM_KIT ? enum_orig(d, v) : v;','    if(d->names==N_DRUM_KIT && v==DK_STUDIO_DRY)return DK_STD;\n    v = clamp(v, d->min, d->max);\n    return d->names == N_DRUM_KIT ? enum_orig(d, v) : v;')
edit('ui.c','    if(e==&ENG_DRUM && pi>=ROOM_START)p[P_E0]=groove_room();\n','')
edit('ui.c','    if(e==&ENG_DRUM && pi>=ROOM_START && t==TSEL && t->p[P_E0]==DK_STUDIO_DRY)\n        ui_message("USING STUDIO DRY");\n','')
# Append new engine ID, retain all prior IDs and the fixed settings format.
edit('core.h','#define NENGINES 16u','#define NENGINES 17u\n#define ENGI_OMNI 16u')
edit('engines.c','#include "eng_wavetable.c"','#include "eng_wavetable.c"\n#include "eng_omni.c"')
edit('engines.c','    &ENG_WAVETABLE,              /* 15: appended */','    &ENG_WAVETABLE,              /* 15: appended */\n    &ENG_OMNI,                   /* 16: new, no legacy ID reuse */')
edit('engines.c','    ENGI_WAVETABLE,\n','    ENGI_WAVETABLE, ENGI_OMNI,\n')
edit('fx.c','129, 120, 200};','129, 120, 200, 250};')
edit('fx.c','_Static_assert(NENGINES == 16,','_Static_assert(NENGINES == 17,')
# Use unused high bits of retired WHEEL favourites row, leaving all existing settings bytes unmoved.
edit('favorites.c','    uint32_t pos=preset+(engine==ENGI_WAVETABLE?64u:0u);','    if(engine==16u){engine=7u;preset+=240u;}\n    uint32_t pos=preset+(engine==ENGI_WAVETABLE?64u:0u);')
edit('favorites.c','preset >= UP_SLOTS : engine >= 16u || preset >= 256u','preset >= UP_SLOTS : engine >= NENGINES || preset >= 256u')
edit('favorites.c','        preset+=engine==ENGI_WAVETABLE?64u:0u;','        if(engine==16u){engine=7u;preset+=240u;}\n        preset+=engine==ENGI_WAVETABLE?64u:0u;')
# Legacy WT patches retain their sound and stored IDs, including per-pattern preset references.
# Hide them only in lists for choosing new presets.
edit('ui.c','static uint32_t preset_rank(const engine_t *e, uint32_t k)','static int preset_available(const engine_t *e,uint32_t k){return !(e==&ENG_WAVETABLE && k>=6u)&&preset_orig(e,k)==k;}\nstatic uint32_t preset_rank(const engine_t *e, uint32_t k)')
edit('ui.c','    if (!e->preset_map) return k;','    if (!e->preset_map && e!=&ENG_WAVETABLE) return k;')
p=src/'ui.c';s=p.read_text()
for a,b in [('preset_orig(e, i) == i','preset_available(e,i)'),('preset_orig(ENGINES[e], k) != k','!preset_available(ENGINES[e],k)'),('preset_orig(ENGINES[e], i) != i','!preset_available(ENGINES[e],i)'),('preset_orig(en, k) != k','!preset_available(en,k)'),('preset_orig(en,k)==k&&browse_n','preset_available(en,k)&&browse_n')]:
 assert a in s,a
 s=s.replace(a,b)
p.write_text(s)
# Preserve MIDI CC mapping for WAVETABLE, introduce brightness for OMNI.
edit('midi_control.c','    0x30,                                             /* DRUM-X TONE */','    0x30,                                             /* DRUM-X TONE */\n    0x00, 0x50,                                       /* WAVETABLE, OMNI BRIGHT */')
# Existing KBD HOLD is independent of ARP. Make the label unambiguous while mode is OFF.
# Normal parameters and saved track format stay unchanged.
edit('ui_draw.c','#define FG_VERSION "BETA 6.2"','#define FG_VERSION "BETA 7"')
# New clean demo imports the synth kit instead of retired acoustic preset 23.
edit('stress_song.inc','presets[6]={23,7,7,25,2,1}','presets[6]={0,7,7,25,2,1}')
# Fixed source oscillator tables, preserving relative amplitudes; full-band and high-note mip.
waves=json.loads((base/'waves.json').read_text())
keys=['HARP','HARP_BASE','HARP_MOD','CHORD','BASS_BASE','BASS_MOD']
def cycle(x,n,harmonics):
 coeff=[sum(v*cmath.exp(-2j*math.pi*k*i/len(x)) for i,v in enumerate(x))/len(x) for k in range(1,harmonics+1)]
 return [round(24576*2*sum((a*cmath.exp(2j*math.pi*k*i/n)).real for k,a in enumerate(coeff,1))) for i in range(n)]
def tab(name,v,typ='int16_t'):
 return 'static const '+typ+' '+name+'['+str(len(v))+']={'+','.join(map(str,v))+'};\n'
s='/* Chordian CC0 wave shapes via FoMni; generated. */\n'
for name,n,nh in [('OM_FULL',128,48),('OM_LOW',64,8)]:
 s+='static const int16_t '+name+'[6]['+str(n)+']={\n'
 for k in keys:
  v=cycle(waves['OM_WAVE_'+k],n,nh);assert max(map(abs,v))<32767
  s+='{'+','.join(map(str,v))+'},\n'
 s+='};\n'
s+=tab('OM_SHAPE',[round(32767*math.copysign(abs(math.sin(2*math.pi*i/128))**.6,math.sin(2*math.pi*i/128))) for i in range(128)])
s+=tab('OM_CUTOFF',[round(32767*max((18-2**((n-69)/12))/18*.31+.34,.05)**2.85) for n in range(128)])
s+=tab('OM_SHIM_INC',[round(v*(2**32)/44100) for v in [3.761,2.91,4.275,4.565,5.05,6.333,2.843,3.125,3.162,3.419,3.667,3.953]],'uint32_t')
s+=tab('OM_RATE',[round((1<<24)*32/44100/(.366+2.734*i/127)) for i in range(128)],'int32_t')
s+=tab('OM_RELEASE',[round((1<<24)*32/44100/(.04+.28*i/127)) for i in range(128)],'int32_t')
s+=f'#define OM_CHORD_DEC {round((1<<24)*32/44100/.333)}\n#define OM_BASS_DEC {round((1<<24)*32/44100/1.222)}\n'
(src/'fg_omni_tables.h').write_text(s)
(src/'eng_omni.c').write_text((base/'eng_omni.c').read_text())
print('Beta 7: removed 31298 sample bytes; dedicated engine ID 16; preserved original engine/preset identifiers.')
