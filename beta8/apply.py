from pathlib import Path
import shutil
root=Path('firmware/src')
here=Path(__file__).resolve().parent
def edit(f,a,b):
 p=root/f;s=p.read_text();assert s.count(a)==1,(f,a,s.count(a));p.write_text(s.replace(a,b))
for f in ('eng_fmini.c','eng_fmini_presets.h','eng_fmini_filter.h'):
 shutil.copyfile(here/f,root/f)
edit('core.h','#define NENGINES 17u','#define NENGINES 18u\n#define ENGI_MINI 17u')
edit('engines.c','#include "eng_omni.c"','#include "eng_omni.c"\n#include "eng_fmini.c"')
edit('engines.c','    &ENG_OMNI,                   /* 16: new, no legacy ID reuse */','    &ENG_OMNI,                   /* 16: new, no legacy ID reuse */\n    &ENG_MINI,                   /* 17: MINI, appended */')
edit('engines.c','ENGI_FM6, 3, 11, ENGI_OMNI','ENGI_FM6, 3, ENGI_MINI, 11, ENGI_OMNI')
edit('fx.c','200, 250};','200, 250, 620};')
edit('fx.c','NENGINES == 17','NENGINES == 18')
edit('midi_control.c','0x00, 0x50,                                       /* WAVETABLE, OMNI BRIGHT */','0x00, 0x50, 0x12,                                /* WAVETABLE, OMNI BRIGHT, MINI CUT EMPH */')
edit('favorites.c','    uint32_t pos=preset+(engine==ENGI_WAVETABLE?64u:0u);','    if(engine==ENGI_MINI){engine=7u;preset+=224u;}\n    uint32_t pos=preset+(engine==ENGI_WAVETABLE?64u:0u);')
edit('favorites.c','        preset+=engine==ENGI_WAVETABLE?64u:0u;','        if(engine==ENGI_MINI){engine=7u;preset+=224u;}\n        preset+=engine==ENGI_WAVETABLE?64u:0u;')
edit('seq.c','t->engine==ENGI_OMNI||t->engine==ENGI_FM6||','t->engine==ENGI_OMNI||t->engine==ENGI_MINI||t->engine==ENGI_FM6||')
edit('ui_draw.c','#define FG_VERSION "BETA 7.5"','#define FG_VERSION "BETA 8"')
edit('ui.c','#define BROWSE_CAP 320u','#define BROWSE_CAP 336u')
# Prune only the named sample presets. Retain their slots for old project references;
# the piano bank remains shared by piano and any existing edited sounds.
p=Path('generated/felucca_samples.h');s=p.read_text()
import re
s,n=re.subn(r'^    \{"(?:MUSIC BOX|PCM GLASS OR)",.*\n','',s,flags=re.M);assert n==2
s,n=re.subn(r'(static const uint8_t SMP_PRESET_TABLE_MAP\[\]=\{)[^}]+',lambda m:m[1]+','.join(['0']+['255']*30),s);assert n==1
p.write_text(s)
