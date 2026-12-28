# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
src=Path('firmware/src')
def edit(file,a,b):
 p=src/file;s=p.read_text();assert s.count(a)==1,(file,a,s.count(a));p.write_text(s.replace(a,b))
def span(file,a,b,new):
 p=src/file;s=p.read_text();i=s.index(a);j=s.index(b,i);p.write_text(s[:i]+new+s[j:])
# Static profiles retain the previous IDs 2/3/4 for migration; mode 1 (BAL) maps to OFF.
span('track_eq.c','enum { AE_OFF,','static void eq_reset',r'''enum { AE_OFF,AE_WARM,AE_CLEAR,AE_PUNCH,AE_COUNT };
static const char *const ae_name[AE_COUNT]={"OFF","WARM","CLEAR","PUNCH"};
static uint8_t ae_mode[NTRK];
static const int8_t ae_curve[AE_COUNT][4]={{0,0,0,0},{8,2,-2,-7},{-5,-3,4,8},{9,-5,-2,5}};
static int ae_gain(const track_t *t,unsigned band){
    unsigned k=(uint32_t)(t-trk)%NTRK,mode=ae_mode[k];
    return clamp((t->p[P_EQ_G0+band]+ae_curve[mode<AE_COUNT?mode:0][band])*256,-3072,3072);
}
''')
edit('track_eq.c','    memset(&ae[track],0,sizeof(ae_t));eq_live[track] = 0;','    eq_live[track] = 0;')
edit('track_eq.c','    ae_analyse(k,dry,n);\n','')
# PRO-only Basic EQ distinct from the detailed four-band EQ.
edit('params.c','    {"EQ GAIN", FAM_FX, SC_TRACK, GR_TRACK_EQ, {P_EQ_G0, P_EQ_G1, P_EQ_G2, P_EQ_G3}},','''    {"BASIC EQ", FAM_FX, SC_TRACK, GR_TRACK_EQ, {P_EQ_G0, P_EQ_G1, P_EQ_G3, 0xFF}},
    {"EQ GAIN", FAM_FX, SC_TRACK, GR_TRACK_EQ, {P_EQ_G0, P_EQ_G1, P_EQ_G2, P_EQ_G3}},''')
edit('params.c','    {"NOISE REDUCE", FAM_FX','    {"FX 3", FAM_FX, SC_TRACK, GR_INS, {P_IMIX,P_IMIX,0xFF,0xFF}},\n    {"NOISE REDUCE", FAM_FX')
edit('ui.c','static int live_eq(const page_t *pg){\n    return !groove_advanced && pg->graph==GR_TRACK_EQ && pg->id[0]==P_EQ_G0;\n}','''static int live_eq(const page_t *pg){
    return pg->graph==GR_TRACK_EQ && pg->id[0]==P_EQ_G0 && pg->id[3]==0xff;
}
static int groove_fx3(const page_t *pg){return pg->graph==GR_INS && pg->id[0]==P_IMIX && pg->id[1]==P_IMIX && pg->id[2]==0xff;}''')
edit('ui.c','    if(live_eq(pg))return 1;','    if(live_eq(pg))return 0;')
edit('ui_input.c','    if(groove_clean(pg)){','''    if(groove_fx3(pg)){
        uint8_t *v=&fx3_knob[song.sel][slot];*v=(uint8_t)clamp(*v+steps*4,0,127);ui.force=1;return;
    }
    if(groove_clean(pg)){''')
edit('ui_input.c','        if(groove_clean(p))clean_knob[song.sel][k]=0;','        if(groove_fx3(p))fx3_knob[song.sel][k]=0;\n        else if(groove_clean(p))clean_knob[song.sel][k]=0;')
edit('ui_draw.c','draw_column(3,"AUTO EQ",','draw_column(3,"EQ PRESET",')
edit('ui_draw.c','    if(groove_clean(cur_page())){','''    if(groove_fx3(cur_page())){
        static const char *const names[]={"REVERSE","ECHO","WALL","COMPRESS"};
        for(int j=0;j<4;j++){
            int a=fx3_knob[song.sel][j];fmt_int(val,(a*100+63)/127);
            draw_column(j,names[j],a?val:"OFF",a?"%":"",VR_LIVE,a*1000/127,ICON_NONE);
        }
        return;
    }
    if(groove_clean(cur_page())){''')
edit('ui_graph.c','            if(groove_clean(cur_page())){','''            if(groove_fx3(cur_page())){
                static const char *const label[]={"REVERSE","ECHO","WALL OF SOUND","COMPRESSOR"};
                for(int j=0;j<4;j++){
                    int a=fx3_knob[song.sel][j],y=6+j*27;
                    cv_text(6,y,&AF_S,label[j],a?T_TEXT:T_DIM);
                    cv_rect(100,y+4,128,9,T_RAISE);
                    if(a)cv_rect(100,y+4,128*a/127,9,T_THEME);
                }
            }else if(groove_clean(cur_page())){''')
# FX3 DSP: bounded reverse audio grains (quarter-rate 93 ms at 44.1 kHz), shared echo/reverb
# sends, parallel saturation and compressor. No changes to note sequence.
edit('fx.c','static int8_t rack_knob[NTRK][4] __attribute__((section(".pool")));',r'''static int8_t rack_knob[NTRK][4] __attribute__((section(".pool")));
static uint8_t fx3_knob[NTRK][4] __attribute__((section(".pool")));
#define RV_LEN 1024u
typedef struct {int16_t grain[2][RV_LEN];uint16_t pos;uint8_t bank,phase,ready;int32_t low,peak,gain;} fx3_t;
static fx3_t fx3[NTRK] __attribute__((section(".pool")));
static inline int fx3_on(unsigned k){return fx3_knob[k][0]|fx3_knob[k][1]|fx3_knob[k][2]|fx3_knob[k][3]|fx3[k].ready|fx3[k].pos|fx3[k].gain;}
static __attribute__((noinline)) void fx3_run(unsigned k,int32_t *b,int32_t *d,int32_t *e,uint32_t n){
    fx3_t *s=fx3+k;const uint8_t *p=fx3_knob[k];
    int rv=p[0],wall=p[2],comp=p[3],peak=0;
    for(unsigned j=0;j<n;j++){
        int x=clamp(b[j],-1048575,1048575);
        if(rv){
            s->low+=(x-s->low)>>2;
            if(!s->phase)s->grain[s->bank][s->pos]=(int16_t)clamp(s->low/16,-32768,32767);
            unsigned z=s->pos,edge=z<RV_LEN/2?z:RV_LEN-1-z;
            int w=edge<32?(int)edge*1024:32768;
            int y=s->ready?s->grain[1-s->bank][RV_LEN-1-z]*16:0;
            x=pf_mix(x,y,mulq15(w,ins_mixq(rv)));
            if(++s->phase==4){s->phase=0;if(++s->pos==RV_LEN){s->pos=0;s->bank^=1;s->ready=1;}}
        }else{s->pos=s->phase=s->ready=0;s->low=0;}
        if(wall){
            int driven=clamp(x*(128+wall*3)/128,-32768,32768);
            x=pf_mix(x,driven,ins_mixq(wall));
        }
        b[j]=x;int a=x<0?-x:x;if(a>peak)peak=a;
    }
    if(comp){
        int fall=s->peak/128+1;s->peak=s->peak-fall>peak?s->peak-fall:peak;
        int threshold=32768-comp*220;
        int target=32768;
        if(s->peak>threshold){
            int limited=threshold+(s->peak-threshold)*(128-comp)/128;
            target=(int)((int64_t)limited*32768/s->peak);
        }
        if(!s->gain)s->gain=32768;
        for(unsigned j=0;j<n;j++){
            s->gain+=clamp(target-s->gain,-512,64);
            int g=s->gain;
            b[j]=mulq16(b[j],(uint32_t)g*2);
            if(d)d[j]=mulq16(d[j],(uint32_t)g*2);
            if(e)e[j]=mulq16(e[j],(uint32_t)g*2);
        }
    }else{s->gain=s->peak=0;}
}
static inline int fx3_echo(unsigned k,int orig){return clamp(orig+fx3_knob[k][1]*258,0,32766);}
static inline int fx3_wall(unsigned k,int orig){return clamp(orig+fx3_knob[k][2]*180,0,32766);}
''')
# Keep extra effects outside RAM code bodies by AUDIO_FAR, avoid extending tail work when off.
edit('fx.c','    if(rack_on(k))AUDIO_FAR(rack_run)(k,b,n);','    if(rack_on(k))AUDIO_FAR(rack_run)(k,b,n);\n    if(fx3_on(k))AUDIO_FAR(fx3_run)(k,b,d,e,n);')
edit('fx.c','        if(rack_on(track))AUDIO_FAR(rack_run)(track,b,n);','        if(rack_on(track))AUDIO_FAR(rack_run)(track,b,n);\n        if(fx3_on(track))AUDIO_FAR(fx3_run)(track,b,0,0,n);')
edit('fx.c','    int32_t xmax = c > dl ? c : dl;\n    xmax =','    dl=fx3_echo(k,dl);r=fx3_wall(k,r);c=fx3_wall(k,c);\n    int32_t xmax = c > dl ? c : dl;\n    xmax =')
edit('fx.c','    int32_t xmax = c > dl ? c : dl;\n    uint32_t i;', '    unsigned k=(uint32_t)(t-trk);dl=fx3_echo(k,dl);r=fx3_wall(k,r);c=fx3_wall(k,c);\n    int32_t xmax = c > dl ? c : dl;\n    uint32_t i;')
edit('fx.c','        int32_t xmax = c > d ? c : d;','        d=fx3_echo(track,d);r=fx3_wall(track,r);c=fx3_wall(track,c);\n        int32_t xmax = c > d ? c : d;')
edit('fx.c','(ae_mode[track]?220u:eq?180u:0u)','(eq?180u:0u)+(fx3_on(track)?200u:0u)')
edit('fx.c','(t->p[P_ITYPE] || rack_on(track)) ? 64 : 16','(fx3_knob[track][0]?255:(t->p[P_ITYPE] || rack_on(track)) ? 64 : 16)')
edit('fx.c','t->p[P_DIST] | t->p[P_ITYPE] | rack_on(track)','t->p[P_DIST] | t->p[P_ITYPE] | rack_on(track) | fx3_knob[track][0]')
edit('fx.c','        if(rack[track].running)memset(&rack[track],0,sizeof(rack_t));','        if(rack[track].running)memset(&rack[track],0,sizeof(rack_t));\n        fx3[track].ready=fx3[track].phase=fx3[track].pos=0;fx3[track].low=fx3[track].peak=fx3[track].gain=0;')
# Infrequent panned drum-lane path goes through the same XIP trampoline
# used by track inserts. Keep the rest of the hot mixer in RAM.
edit('fx.c','static __attribute__((noinline)) AUDIO_RAM void lpan_mix(', 'static __attribute__((noinline)) void lpan_mix(')
edit('fx.c','        lpan_mix(t, b, d, e, n SM_ARG(sm));','        AUDIO_FAR(lpan_mix)(t, b, d, e, n SM_ARG(sm));')
# Persistence: add bounded tagged extension after arrangement; old files default to OFF.
edit('project.c','clean_values[NTRK][4],auto_eq[NTRK];','clean_values[NTRK][4],auto_eq[NTRK],fx3_values[NTRK][4];')
edit('project.c','if(ae_at+64+sizeof form>PROJ_NAME_AT(f))return 0;','if(ae_at+64+sizeof form+4+sizeof q->fx3_values>PROJ_NAME_AT(f))return 0;\n        memcpy(b+ae_at+64+sizeof form,"FX03",4);memcpy(b+ae_at+68+sizeof form,q->fx3_values,sizeof q->fx3_values);')
edit('project.c','memcpy(b+ae_at,"AE01",4);','memcpy(b+ae_at,"AE02",4);')
edit('project.c','        if(ae_at+4+NTRK<=end && !memcmp(b+ae_at,"AE01",4))\n            for(unsigned j=0;j<NTRK;j++)if(b[ae_at+4+j]<AE_COUNT)q->auto_eq[j]=b[ae_at+4+j];','''        memset(q->fx3_values,0,sizeof q->fx3_values);
        if(ae_at+68+sizeof form+sizeof q->fx3_values<=end&&!memcmp(b+ae_at+64+sizeof form,"FX03",4)){
            memcpy(q->fx3_values,b+ae_at+68+sizeof form,sizeof q->fx3_values);
            for(unsigned i=0;i<NTRK;i++)for(unsigned j=0;j<4;j++)q->fx3_values[i][j]&=127;
        }
        if(ae_at+4+NTRK<=end){
            if(!memcmp(b+ae_at,"AE02",4)){
                for(unsigned j=0;j<NTRK;j++)if(b[ae_at+4+j]<AE_COUNT)q->auto_eq[j]=b[ae_at+4+j];
            }else if(!memcmp(b+ae_at,"AE01",4)){
                for(unsigned j=0;j<NTRK;j++)if(b[ae_at+4+j]>=2 && b[ae_at+4+j]<=4)q->auto_eq[j]=b[ae_at+4+j]-1;
            }
        }''')
edit('project.c','memcpy(p->auto_eq,ae_mode,NTRK);','memcpy(p->auto_eq,ae_mode,NTRK);memcpy(p->fx3_values,fx3_knob,sizeof fx3_knob);')
edit('project.c','memcpy(ae_mode,p->auto_eq,NTRK);','memcpy(ae_mode,p->auto_eq,NTRK);memcpy(fx3_knob,p->fx3_values,sizeof fx3_knob);for(unsigned i=0;i<NTRK;i++){fx3[i].ready=fx3[i].phase=fx3[i].pos=0;fx3[i].low=fx3[i].peak=fx3[i].gain=0;}')
edit('project.c','    h=as_mix(h,ae_mode,sizeof ae_mode);','    h=as_mix(h,ae_mode,sizeof ae_mode);h=as_mix(h,fx3_knob,sizeof fx3_knob);')
edit('project.c','memset(ae_mode,0,NTRK);','memset(ae_mode,0,NTRK);memset(fx3_knob,0,sizeof fx3_knob);')
# Version is a single compile-time string, visible both with and without storage.
if 'E7 EMULATOR ONLY' in (src/'ui_draw.c').read_text():
 edit('ui_draw.c','"E7 EMULATOR ONLY"','FG_VERSION " - SIMULATOR"')
else:
 edit('ui_draw.c','flash_ok?"BETA 3 - SAVES ON":"BETA 3 - RAM ONLY"','flash_ok?FG_VERSION " - SAVES ON":FG_VERSION " - RAM ONLY"')
p=src/'ui_draw.c';p.write_text('#define FG_VERSION "BETA 5"\n'+p.read_text())
print('Beta 5 FX3, fixed EQ presets, versioned startup')
