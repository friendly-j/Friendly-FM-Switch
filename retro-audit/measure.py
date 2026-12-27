#!/usr/bin/env python3
"""Compile-only engine sizing experiment on a disposable Beta 3 checkout.
Never install these variants; compatibility and audio behaviour are not validated.
"""
from pathlib import Path
import sys
variant=sys.argv[1]
variants={'baseline':set(), 'no-grain':{'grain'},'no-voice':{'voice'},'no-slice':{'slice'},'no-three':{'grain','voice','slice'},'three-to-lofi':{'grain','voice','slice','lofi'},'three-to-retro':{'grain','voice','slice','lofi','noise'}}
f=variants[variant]
root=Path('firmware/src')
def replace(file,old,new):
 p=root/file
 s=p.read_text(); assert s.count(old)==1,(file,old,s.count(old))
 p.write_text(s.replace(old,new))
if not f:sys.exit(0)
# Keep the stored engine IDs; do not change project or sequencer structs.
retired=['e == ENGI_PHYS','e == ENGI_WHEEL']
if 'lofi' not in f:retired+=['e == ENGI_LOFI']
if 'noise' not in f:retired+=['e == ENGI_NOISE']
if 'grain' in f:retired+=['e == ENGI_GRAIN']
if 'voice' in f:retired+=['e == 5u']
if 'slice' in f:retired+=['e == ENGI_SLICE']
replace('engines.c','return e == ENGI_PHYS || e == ENGI_LOFI || e == ENGI_WHEEL || e == ENGI_NOISE;','return '+' || '.join(retired)+';')
count_delta=sum(k in f for k in ('lofi','noise'))-sum(k in f for k in ('grain','voice'))
replace('core.h','(NENGINES - !FELUCCA_FM4 - !FELUCCA_SLICE - 4u)',f'(NENGINES - !FELUCCA_FM4 - !FELUCCA_SLICE - 4u {count_delta:+d})')
order=[2,4]
if 'voice' not in f:order+=[5]
order+=[6]
if 'grain' not in f:order+=[8]
if 'lofi' in f:order+=[3]
if 'noise' in f:order+=[11]
replace('engines.c','2, 4, 5, 6, 8,               /* PHASE SAMPLE VOICE TRIO GRAIN */',', '.join(map(str,order))+', /* audit variant */')
if 'voice' in f:
 replace('engines.c','#include "eng_formant.c"\n','')
 replace('engines.c','&ENG_FORMANT,','&ENG_FM4_GONE,')
if 'grain' in f:
 replace('engines.c','#include "eng_grain.c"\n','')
 replace('engines.c','    gr_part_t grain;\n','')
 replace('engines.c','&ENG_GRAIN,','&ENG_FM4_GONE,')
 replace('engines.c','e != &ENG_SAMPLE && e != &ENG_GRAIN','e != &ENG_SAMPLE')
 replace('engines.c','(e == &ENG_GRAIN ? 32u : 1u)','1u')
 replace('ui.c','    if(e->presets==GRAIN_PRESETS&&k<NELEM(GRAIN_PRESET_ORIG))return GRAIN_PRESET_ORIG[k];\n','')
 replace('ui.c','e->presets != SMP_PRESET_TABLE && e->presets != GRAIN_PRESETS','e->presets != SMP_PRESET_TABLE')
 replace('ui.c','ENGINES[e]->presets==GRAIN_PRESETS?GRAIN_NALIAS:0u','0u')
if 'lofi' in f:
 replace('engines.c','#include "eng_analog.c"','#include "eng_analog.c"\n#include "eng_lofi.c"')
 replace('engines.c','&ENG_FM4_GONE,                   /* 3 (ENGI_LOFI) */','&ENG_LOFI, /* 3 */')
if 'noise' in f:
 replace('engines.c','#include "eng_analog.c"','#include "eng_analog.c"\n#include "eng_noise.c"')
 replace('engines.c','&ENG_FM4_GONE,                  /* 11 */','&ENG_NOISE, /* 11 */')
# Disable SLICE using its upstream feature flag (set in workflow).
print(f'Compile-only experiment {variant}: {sorted(f)}')
