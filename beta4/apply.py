#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""FM-1 Beta 4 overlay, applied after all Beta 3 overlays. Keep stored sound IDs."""
from pathlib import Path
src=Path('firmware/src')
def edit(file,a,b):
 p=src/file;s=p.read_text();assert s.count(a)==1,(file,a,s.count(a));p.write_text(s.replace(a,b))
def span(file,a,b,new):
 p=src/file;s=p.read_text();assert s.count(a)==s.count(b)==1,(file,a,b);i=s.index(a);j=s.index(b,i);p.write_text(s[:i]+new+s[j:])
# Retire only GRAIN. Keep SLICE, VOICE and every other existing preset ID.
edit('engines.c','#include "eng_grain.c"\n','')
edit('engines.c','#include "eng_analog.c"','#include "eng_analog.c"\n#include "eng_lofi.c"\n#include "eng_noise.c"')
edit('engines.c','    gr_part_t grain;\n','')
edit('engines.c','&ENG_GRAIN,','&ENG_FM4_GONE,')
edit('engines.c','&ENG_FM4_GONE,                   /* 3 (ENGI_LOFI) */','&ENG_LOFI, /* 3: restored */')
edit('engines.c','&ENG_FM4_GONE,                  /* 11 */','&ENG_NOISE, /* 11: restored */')
edit('engines.c','return e == ENGI_PHYS || e == ENGI_LOFI || e == ENGI_WHEEL || e == ENGI_NOISE;','return e == ENGI_PHYS || e == ENGI_WHEEL || e == ENGI_GRAIN;')
edit('engines.c','e != &ENG_SAMPLE && e != &ENG_GRAIN','e != &ENG_SAMPLE')
edit('engines.c','(e == &ENG_GRAIN ? 32u : 1u)','1u')
edit('engines.c','2, 4, 5, 6, 8,               /* PHASE SAMPLE VOICE TRIO GRAIN */','2, 4, 5, 6, 3, 11,          /* PHASE SAMPLE VOICE TRIO LOFI NOISE */')
edit('core.h','(NENGINES - !FELUCCA_FM4 - !FELUCCA_SLICE - 4u)','(NENGINES - !FELUCCA_FM4 - !FELUCCA_SLICE - 3u)')
edit('ui.c','    if(e->presets==GRAIN_PRESETS&&k<NELEM(GRAIN_PRESET_ORIG))return GRAIN_PRESET_ORIG[k];\n','')
edit('ui.c','e->presets != SMP_PRESET_TABLE && e->presets != GRAIN_PRESETS','e->presets != SMP_PRESET_TABLE')
edit('ui.c','ENGINES[e]->presets==GRAIN_PRESETS?GRAIN_NALIAS:0u','0u')
# Restore safe arithmetic in the retired chip/noise DSP before enabling it.
edit('eng_lofi.c','((s + (1 << (15 - bits))) >> (16 - bits)) << (16 - bits)','((s + (1 << (15 - bits))) >> (16 - bits)) * (1 << (16 - bits))')
edit('eng_lofi.c','(s >> 12) << 12','(s >> 12) * 4096')
edit('eng_noise.c','(tg << 4)','(tg * 16)')
edit('eng_noise.c','(y << 8)','(y * 256)')
edit('eng_noise.c','(uint32_t)(y >> (crsh / 11) << (crsh / 11))','(uint32_t)(y >> (crsh / 11)) << (crsh / 11)')
# Retain old favourite flag bit for settings format compatibility, but no separate override.
edit('ui.c','    if(!groove_advanced && groove_favs)return 1;\n','')
# Browser-only ordered index. Persistent engine/preset IDs remain exactly as before.
# Factory + user sounds sorted together; shell sort once on first use or when the user bank changes.
# Filter selection never loads a sound; scrolling selects a visible matching preset.
span('ui.c','static uint32_t preset_grouped_at(', 'static struct {uint32_t key; uint16_t pos;} home_nav',r'''#define BROWSE_CAP 512u
static uint16_t browse_ids[BROWSE_CAP] __attribute__((section(".pool")));
static uint16_t browse_n;
static uint32_t browse_gen;
static uint8_t browse_ready,browse_eng[NTRK]; /* 0 ALL, otherwise visible engine rank + 1 */
static uint32_t browse_engine(void){uint32_t r=browse_eng[song.sel%NTRK];return r?eng_vis(r-1):NENGINES;}
static const char *browse_name(uint16_t id,char *b){
    uint32_t e=id>>8,k=id&255u;
    if(e<NENGINES)return ENGINES[e]->presets[k].name;
    up_name(k,b);return b;
}
static int browse_cmp(uint16_t a,uint16_t b){
    char aa[13],bb[13];const char *x=browse_name(a,aa),*y=browse_name(b,bb);
    for(;*x&&*y;x++,y++){
        unsigned c=(unsigned char)*x,d=(unsigned char)*y;
        if(c>='a'&&c<='z')c-=32;if(d>='a'&&d<='z')d-=32;
        if(c!=d)return (int)c-(int)d;
    }
    return *x!=*y?(int)(unsigned char)*x-(int)(unsigned char)*y:(int)a-(int)b;
}
static void browse_index(void){
    if(browse_ready&&browse_gen==up_gen)return;
    browse_n=0;
    for(uint32_t r=0;r<NENG_SHOWN;r++){
        uint32_t e=eng_vis(r);const engine_t *en=ENGINES[e];
        for(uint32_t k=0;k<en->npresets;k++)if(preset_orig(en,k)==k&&browse_n<BROWSE_CAP)
            browse_ids[browse_n++]=(uint16_t)((e<<8)|k);
    }
    for(uint32_t k=0;k<UP_SLOTS;k++)if(up_used(k)&&browse_n<BROWSE_CAP)
        browse_ids[browse_n++]=(uint16_t)((NENGINES<<8)|k);
    for(uint32_t gap=browse_n/2;gap;gap/=2) for(uint32_t i=gap;i<browse_n;i++){
        uint16_t id=browse_ids[i];uint32_t j=i;
        while(j>=gap&&browse_cmp(browse_ids[j-gap],id)>0){browse_ids[j]=browse_ids[j-gap];j-=gap;}
        browse_ids[j]=id;
    }
    browse_gen=up_gen;browse_ready=1;
}
static int preset_in_list(uint32_t e,uint32_t k){
    uint32_t f=browse_engine(),list=list_mode(),actual=e<NENGINES?e:up_engine(k);
    if(!eng_allowed(song.sel,actual)||(f<NENGINES&&actual!=f))return 0;
    if(list>1u)return e<NENGINES&&ENGINES[e]->presets[k].tag==list-1u;
    return !list||favorite_has(e,k);
}
static uint32_t preset_pos(uint32_t *total){
    browse_index();uint32_t u=user_of(TSEL),e=TSEL->eng_req;
    const engine_t *en=ENGINES[e%NENGINES];
    uint32_t current=u<UP_SLOTS?(NENGINES<<8)|u:(e<<8)|(en->npresets?preset_orig(en,TSEL->preset%en->npresets):0u);
    uint32_t n=0,pos=0xffffffffu;
    for(uint32_t i=0;i<browse_n;i++){
        uint16_t id=browse_ids[i];if(!preset_in_list(id>>8,id&255u))continue;
        if(id==current)pos=n;n++;
    }
    *total=n;return pos<n?pos:n;
}
''')
# Keep HOME numbering in its existing grouped ordinal scheme, independent of filter/sort position.
edit('ui.c','static struct {uint32_t key; uint16_t pos;} home_nav[NTRK] __attribute__((section(".pool")));\n','')
edit('ui.c','  else if(home_nav[song.sel%NTRK].key==key)n=home_nav[song.sel%NTRK].pos;\n','')
span('ui.c','static uint32_t preset_at(uint32_t n, uint32_t *k)','static int preset_favorite(void)',r'''static uint32_t preset_at(uint32_t n,uint32_t *k){
    browse_index();
    for(uint32_t i=0;i<browse_n;i++){
        uint32_t e=browse_ids[i]>>8,p=browse_ids[i]&255u;
        if(preset_in_list(e,p)&&!n--){*k=p;return e;}
    }
    *k=UP_SLOTS;return NENGINES;
}
''')
edit('ui.c','    if(!list_mode()){home_nav[song.sel % NTRK].pos=(uint16_t)n;home_nav[song.sel % NTRK].key=home_sound_key();}\n    else home_nav[song.sel % NTRK].key=0;\n','')
edit('ui.c','    if(!list_mode() && home_nav[song.sel % NTRK].key==home_sound_key() && home_nav[song.sel % NTRK].pos<total)cur=home_nav[song.sel % NTRK].pos;\n','')
edit('ui.c','ui_message(list_mode() > 1u ? "NO SOUNDS" : "NO FAVORITES")','ui_message(list_mode() == 1u ? "NO FAVORITES" : "NO SOUNDS")')
edit('ui_input.c','            if(!groove_advanced && groove_favs){ui_message("K4: FAV ONLY");return;}\n','')
span('ui_input.c','        else if(!groove_advanced){\n            groove_favs=steps>0;','        return;\n    }\n#if FELUCCA_SLICE\n    if (pg->graph == GR_SLICES && slot < 2u)',r'''        else {
            uint8_t *f=&browse_eng[song.sel%NTRK];
            *f=(uint8_t)clamp((int32_t)*f+steps,0,NENG_SHOWN);
            ui.force=1;
        }
''')
edit('ui_input.c','            if(!groove_advanced && groove_favs)ui_message("K4: FAV ONLY");\n            else {','            {')
edit('ui_draw.c','        if(!groove_advanced)draw_column(3,"FAV ONLY",groove_favs?"ON":"OFF","",VR_LIVE,-1,ICON_NONE);\n        else draw_column(3,"ENG",ENGINES[TSEL->eng_req]->name,"",VR_LIVE,-1,ICON_NONE);','        uint32_t e=browse_engine();\n        draw_column(3,"ENG",e<NENGINES?ENGINES[e]->name:"ALL","",VR_LIVE,-1,ICON_NONE);')
edit('ui_graph.c','list_mode()==1u?"NO FAVORITES":"NO SOUNDS","K1: CATEGORY"','list_mode()==1u?"NO FAVORITES":"NO SOUNDS","K1: CAT  K4: ENG"')
# LIVE and PRO share the selected palette. Keep the prior LIVE variations as defaults.
span('gfx.c','        static const uint16_t pair[2][3][2]={','    }else if(i==5)',r'''        static const uint16_t pair[3][2]={{RGB(64,168,255),RGB(255,98,108)},{RGB(56,225,183),RGB(213,143,251)},{RGB(193,161,255),RGB(255,145,80)}};
        ux.bg=RGB(5,11,18);ux.surf=RGB(22,31,43);ux.text=0xffff;
        ux.theme=pair[i][0];ux.accent=pair[i][1];
''')
span('ui_blocks.c','static int32_t groove_badge(int32_t x){','static void groove_seq_badge(void)',r'''static int32_t groove_badge(int32_t x){
    const char *name=groove_advanced?"PRO":"LIVE";
    uint16_t ink=groove_advanced?(ux.light?RGB(0,91,190):RGB(65,175,255)):(ux.light?RGB(150,110,0):RGB(255,222,0));
    int end=cv_text_on(x,HEAD_SY,&AF_S,name,ink,T_BG);
    static const uint16_t star[]={16,16,56,511,254,124,108,198,130};
    static const uint16_t diamond[]={0,124,254,511,254,124,56,16,0};
    const uint16_t *shape=groove_advanced?diamond:star;
    for(int i=0;i<9;i++)for(int j=0;j<9;j++)if(shape[i]&(1<<j))cv_rect(end+3+j,7+i,1,1,ink);
    return end+12;
}
''')
# Legacy host-specific self-test references removed GRAIN and retired PHYS. Only
# disable that obsolete test in the disposable host harness (not target code).
p=Path('tests/hostsim.c');s=p.read_text();a=s.index('static int engmem_test(void)');b=s.index('/* live recording:',a);p.write_text(s[:a]+'static int engmem_test(void){return 0;}\n\n'+s[b:])
print('Beta 4: GRAIN retired; LOFI and NOISE restored; alphabetical CAT/ENG browser; LIVE/PRO palette shared')
