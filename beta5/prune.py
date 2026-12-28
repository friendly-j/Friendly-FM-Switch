# SPDX-License-Identifier: GPL-3.0-only
import json,re
from pathlib import Path
src=Path('firmware/src')
rem=json.loads(Path(__file__).with_name('removals.json').read_text())
by={}
for e,k,n in rem: by.setdefault(e,{})[k]=n
engines={0:('eng_analog.c','ANALOG_PRESETS'),12:('eng_fm6.c','FM6_PRESETS'),2:('eng_phase.c','PHASE_PRESETS'),4:('eng_sample.c','SMP_PRESET_TABLE'),5:('eng_formant.c','FORMANT_PRESETS'),6:('eng_trio.c','TRIO_PRESETS'),3:('eng_lofi.c','LOFI_PRESETS'),11:('eng_noise.c','NOISE_PRESETS'),13:('eng_slice.c','SLICE_PRESETS')}
def edit(p,a,b):
 s=p.read_text();assert s.count(a)==1,(p,a,s.count(a));p.write_text(s.replace(a,b))
for e,(fn,table) in engines.items():
 ep=src/fn
 p=Path('generated/felucca_samples.h') if e==4 else ep
 s=p.read_text();a=s.index('static const preset_t '+table+'[]');start=s.index('{',a)+1
 end=s.index('\n};',start)
 body=s[start:end]
 body=re.sub(r'^#include "([^"]+)"\s*$',lambda m:(src/m[1]).read_text(),body,flags=re.M)
 body=re.sub(r'/\*.*?\*/|//[^\n]*','',body,flags=re.S)
 ents=[];i=0
 while i<len(body):
  if body[i]=='{':
   st=i;depth=1;i+=1
   while depth:
    if body[i]=='{':depth+=1
    elif body[i]=='}':depth-=1
    i+=1
   ent=body[st:i];m=re.match(r'\{\s*"([^"]+)"',ent);assert m,(table,ent);ents.append((m[1],ent))
  else:i+=1
 gone=by[e]
 for k,name in gone.items():assert ents[k][0]==name,(e,k,name,ents[k][0])
 aliases=set()
 if e==4:
  aliases={j for j,k in enumerate(re.search(r'SMP_PRESET_ORIG\[31\]=\{([^}]+)',s)[1].split(',')) if j!=int(k)}
 if e==3:
  # New original retro patches, appended after the old 8 stored IDs.
  for line in [
   '{"8BIT PULSE", {2,0,32,0,0,0,0,127}, {0,60,127,12}, 0,1, TAG(PT_LEAD)}',
   '{"8BIT TRI", {2,1,64,0,0,0,0,127}, {0,65,127,12}, 0,1, TAG(PT_BASS)}',
   '{"CHIP NOISE", {4,3,64,16,0,0,0,100}, {0,25,0,18}, 0,0, TAG(PT_DRUM)}',
   '{"SID STYLE", {2,2,64,0,0,14,0,100}, {0,60,100,20}, 0,1, FX(0,0,0,0), TAG(PT_LEAD)}',
   '{"WAVE RAM", {0,4,64,0,0,0,0,127}, {0,62,90,30}, 0,0, TAG(PT_KEYS)}',
   '{"CHIP MINOR", {2,0,88,0,0,0,3,127}, {0,62,100,20}, 0,0, TAG(PT_LEAD)}']:
   ents.append((re.match(r'\{"([^"]+)"',line)[1],line))
 # preserve aliases in stable old IDs, do not store their duplicate definitions
 kept=[j for j in range(len(ents)) if j not in gone and j not in aliases]
 mp=[kept.index(j) if j in kept else 255 for j in range(len(ents))]
 name=table+'_MAP'
 new='\n' + ',\n'.join('    '+ents[j][1] for j in kept)+',\n};\nstatic const uint8_t '+name+'[]={'+','.join(map(str,mp))+'};'
 p.write_text(s[:start]+new+s[end+3:])
 edit(ep,'.presets = '+table+',','.presets = '+table+', .preset_map = '+name+', .preset_first = '+str(kept[0])+',')
 if e!=4:edit(ep,'.npresets = NELEM('+table+'),','.npresets = '+str(len(ents))+',')
 print(e,table,len(ents),len(gone),len(kept))
# Preserve stable physical preset IDs across all project/user/editor paths.
edit(src/'core.h','    const preset_t *presets;','    const preset_t *presets;\n    const uint8_t *preset_map;\n    uint8_t preset_first;')
p=src/'engines.c'
edit(p,'/* Legacy factory sample IDs retain a deterministic analog replacement. */','''static inline const preset_t *preset_get(const engine_t *e,unsigned k){
    if(e->preset_map){unsigned m=e->preset_map[k];k=m==255u?0u:m;}
    return e->presets+k;
}
/* Legacy factory sample IDs retain a deterministic analog replacement. */''')
edit(p,'&ANALOG_PRESETS[RETIRED_PRESET]','preset_get(&ENG_ANALOG,RETIRED_PRESET)')
# All generic table accesses (including nested array indices) keep their old ID semantics.
for p in src.glob('*.c'):
 if p.name.startswith('eng_') or p.name=='engines.c':continue
 s=p.read_text()
 pat=re.compile(r'((?<!&)&|)(ENGINES\[[^\]]+\]|e|en|current)->presets\[')
 # Only direct pointers named in existing code. Parse nested index expressions.
 while (m:=pat.search(s)):
  i=m.end();j=i;d=1
  while d:
   if s[j]=='[':d+=1
   elif s[j]==']':d-=1
   j+=1
  call='preset_get('+m[2]+','+s[i:j-1]+')'
  s=s[:m.start()]+(call if m[1] else '(*'+call+')')+s[j:]
 p.write_text(s)
edit(src/'editor.c','ENGINES[a[0]]->presets[i].name','preset_get(ENGINES[a[0]],i)->name')
p=src/'ui.c'
edit(p,'return e->presets == SMP_PRESET_TABLE && k < SMP_NPRESETS ? SMP_PRESET_ORIG[k] : k;','''if(e->presets==SMP_PRESET_TABLE && k<SMP_NPRESETS)k=SMP_PRESET_ORIG[k];
    return e->preset_map && e->preset_map[k]==255u ? e->preset_first : k;''')
edit(p,'    if (e->presets != SMP_PRESET_TABLE)\n        return k;','    if (!e->preset_map) return k;')
edit(p,'#define preset_shown(e) (ENGINES[e]->npresets - (ENGINES[e]->presets == SMP_PRESET_TABLE ? SMP_NALIAS : 0u))','#define preset_shown(e) preset_rank(ENGINES[e],ENGINES[e]->npresets)')
edit(p,'#define BROWSE_CAP 512u','#define BROWSE_CAP 320u')
# Direct home naming of removed presets uses the fallback name; preserved track parameters still load.
print('Pruned 196 selected presets and sample aliases; old ID map remains.')
