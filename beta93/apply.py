from pathlib import Path
import re
src=Path('firmware/src')
def edit(f,a,b):
 p=src/f;s=p.read_text();assert a in s,(f,a);p.write_text(s.replace(a,b))
def sub(f,a,b):
 p=src/f;s,n=re.subn(a,b,p.read_text(),flags=re.S);assert n,(f,a);p.write_text(s)
def cut(f,a,b,repl=''):
 p=src/f;s=p.read_text();i=s.index(a);j=s.index(b,i);p.write_text(s[:i]+repl+s[j:])
edit('ui_draw.c','#define FG_VERSION "BETA 9.2"','#define FG_VERSION "BETA 9.3"')
cut('fx.c','static uint8_t fx3_knob','typedef struct { int32_t low,lp1')
edit('fx.c','dl=fx3_echo(k,dl);r=fx3_wall(k,r);c=fx3_wall(k,c);','')
edit('fx.c','    if(fx3_on(k))AUDIO_FAR(fx3_run)(k,b,d,e,n);','')
edit('fx.c','+(fx3_on(track)?200u:0u)','')
edit('fx.c','(fx3_knob[track][0]?255:(t->p[P_ITYPE] || rack_on(track)) ? 64 : 16)','((t->p[P_ITYPE] || rack_on(track)) ? 64 : 16)')
edit('fx.c',' | fx3_knob[track][0]','')
sub('fx.c',r'^NOTMATCH$','') if False else None
edit('fx.c','        fx3[track].ready=fx3[track].phase=fx3[track].pos=0;fx3[track].low=fx3[track].peak=fx3[track].gain=0;','')
edit('fx.c','        d=fx3_echo(track,d);r=fx3_wall(track,r);c=fx3_wall(track,c);','')
edit('fx.c','        if(fx3_on(track))AUDIO_FAR(fx3_run)(track,b,0,0,n);','')
sub('params.c',r'    \{"FX 3"[^\n]*\n','')
sub('ui.c',r'static int groove_fx3[^\n]*\n','')
cut('ui_draw.c','    if(groove_fx3(cur_page()))','    if(groove_clean(cur_page()))')
cut('ui_graph.c','            if(groove_fx3(cur_page()))','if(groove_clean(cur_page()))','            ')
cut('ui_input.c','    if(groove_fx3(pg))','    }','');edit('ui_input.c','    }\n    if(groove_clean(pg))','    if(groove_clean(pg))') if '    }\n    if(groove_clean(pg))' in (src/'ui_input.c').read_text() else None
edit('ui_input.c','if(groove_fx3(p))fx3_knob[song.sel][k]=0;\n        else if(groove_clean(p))','if(groove_clean(p))')
edit('upreset.c','memcpy(meta.fx3,fx3_knob[song.sel],4);','memset(meta.fx3,0,4);')
edit('upreset.c','fx3_knob[song.sel][j]=m->fx3[j]&127;','')
edit('upreset.c','if(groove_fx3(p)){for(unsigned j=0;j<4;j++)fx3_knob[k][j]=m?m->fx3[j]&127:0;}\n    else if(groove_clean(p))','if(groove_clean(p))')
edit('upreset.c','memset(fx3_knob[song.sel],0,4);','')
edit('project.c','memcpy(p->fx3_values,fx3_knob,sizeof fx3_knob);','memset(p->fx3_values,0,sizeof p->fx3_values);')
sub('project.c',r'memcpy\(fx3_knob,p->fx3_values,sizeof fx3_knob\);for\(unsigned i=0;i<NPART;i\+\+\)\{fx3\[i\].*?\}','')
edit('project.c','h=as_mix(h,fx3_knob,sizeof fx3_knob);','')
edit('project.c','memset(fx3_knob,0,sizeof fx3_knob);','')
sub('project.c',r'        if\(ae_at\+68\+sizeof form\+sizeof q->fx3_values<=end&&!memcmp\(b\+ae_at\+64\+sizeof form,"FX03",4\)\)\{.*?\n        \}','')
edit('project.c','memcpy(b+ae_at+64+sizeof form,"FX03",4);memcpy(b+ae_at+68+sizeof form,q->fx3_values,sizeof q->fx3_values);','/* retired FX03 payload reserved for compatibility */')
# compact factory tables, keeping old public IDs; no renumbering.
names=set('OMNI CHIME|OMNI PURE|OMNI CHIP|OMNI DULCIMR|EMBER CHORD|LOW TRI|ORBIT SAW|PULSE KEYS|QUANTA|REED CHORD|SOFT MALLET|ROUND SUB|VA RUBBER PU|VA SUB WEIGH|WARM POLY|FM GLIDE WIR|GLASS PICK|HARD MALLET|FM REED SOLO|BELL SPARK|BRIGHT REED|BRONZE TICK|DARK MATTER|CZ SUB WEIGH|SOFT KEYS|CZ SLOW BRAS|AN DUST GAT|AN GLITCH|AN RADIO DR|AN ORBIT BE|AN REED SOL|AN RUBBER P|AN SYNC BAR|DIRTY BASS|FAT BASS|TRI GLIDE WI|TRI HOLLOW S|TRI RUBBER P|VOX RUBBER P'.split('|'))
found=set()
for fn,table in [('eng_analog.c','ANALOG_PRESETS'),('eng_fm6.c','FM6_PRESETS'),('eng_phase.c','PHASE_PRESETS'),('eng_trio.c','TRIO_PRESETS'),('eng_formant.c','FORMANT_PRESETS'),('eng_omni.c','OMNI_PRESETS')]:
 p=src/fn;s=p.read_text();start=s.index('{',s.index('static const preset_t '+table+'[]'))+1;end=s.index('\n};',start)
 body=re.sub(r'/\*.*?\*/|//[^\n]*','',s[start:end],flags=re.S)
 ents=[];i=0
 while i<len(body):
  if body[i]!='{':i+=1;continue
  st=i;d=1;i+=1
  while d:
   d+=(body[i]=='{')-(body[i]=='}');i+=1
  e=body[st:i];m=re.match(r'\{\s*"([^"]+)"',e);assert m,(table,e);ents.append((m[1],e))
 gone={j for j,(n,e) in enumerate(ents) if n.upper() in names}
 found.update(ents[j][0].upper() for j in gone)
 if not gone:continue
 mp=re.search(r'(static const uint8_t '+table+r'_MAP\[\]\s*=\s*\{)([^}]+)',s)
 old=list(map(int,mp[2].split(','))) if mp else list(range(len(ents)))
 keep=[j for j in range(len(ents)) if j not in gone]
 new=[keep.index(j) if j in keep else 255 for j in old]
 s=s[:start]+'\n'+',\n'.join('    '+ents[j][1] for j in keep)+',\n'+s[end:]
 if mp:s=re.sub(r'(static const uint8_t '+table+r'_MAP\[\]\s*=\s*\{)[^}]+',lambda m:m[1]+','.join(map(str,new)),s)
 else:
  s=s.replace('_Static_assert(NELEM(OMNI_PRESETS)==16, "OMNI favorites reserve exactly 16 stable indices");','static const uint8_t OMNI_PRESETS_MAP[]={'+','.join(map(str,new))+'};')
  s=s.replace('.presets=OMNI_PRESETS,.npresets=NELEM(OMNI_PRESETS)', '.presets=OMNI_PRESETS,.npresets=16,.preset_map=OMNI_PRESETS_MAP,.preset_first=0')
 # update fallback stable ID only if removed
 s=re.sub(r'\.preset_first\s*=\s*\d+',lambda m:'.preset_first = '+str(next(i for i,v in enumerate(new) if v!=255)),s)
 p.write_text(s);print(fn,len(gone),'removed',len(keep),'remain')
assert found==names,(names-found,found-names)
edit('eng_fmini.c','.name="MINI"','.name="MINI-M"')
edit('eng_omni.c','.name="OMNI"','.name="S-OMNI"')
edit('engines.c','11, ENGI_OMNI, 2, 4,','11, 2, 4, ENGI_OMNI,') # S-OMNI before SLICE by neither punctuation? S- sorts before SL
edit('ui.c','#define BROWSE_CAP 336u','#define BROWSE_CAP 300u')
# separate ARP rates: keep other division tables and stored IDs intact.
edit('params.c','static const char *const N_DIV[]', 'static const char *const N_ARATE[] = {"1/4","1/8","1/16","1/32","8T","16T","1/2","1/1","2BAR","4BAR","1/64","1/128"};\nstatic const char *const N_DIV[]')
edit('params.c','PE("RATE", N_DIV, 2)','PE("RATE", N_ARATE, 2)')
edit('params.c','static const uint8_t DIV_ORDER','static const uint8_t ARATE_ORDER[]={9,8,7,6,0,1,4,2,5,3,10,11};\nstatic const uint8_t DIV_ORDER')
edit('params.c','return d->names == N_DIV ?','return d->names == N_ARATE ? ARATE_ORDER : d->names == N_DIV ?')
edit('seq.c','period = div_samples((uint32_t)t->p[P_ARATE]);','unsigned rate=(unsigned)t->p[P_ARATE];\n    period = rate>=10u ? div_samples(3) >> clamp(rate-9u,1u,2u) : div_samples(rate);')
edit('seq.c','    t->arp_pos += n;\n    if (t->arp_pos < period + (uint32_t)((t->arp_idx & 1u) ? sw : -sw) && t->arp_pos != 0xFFFFFFF + n)\n        return;\n    t->arp_pos = 0;','''    uint32_t target=period + (uint32_t)((t->arp_idx & 1u) ? sw : -sw);
    if(t->arp_pos==0xFFFFFFF) t->arp_pos=0;
    else {
        t->arp_pos+=n;
        if(t->arp_pos<target)return;
        t->arp_pos-=target;
        if(t->arp_pos>=target)t->arp_pos%=target; /* tempo change: no catch-up burst */
    }''')
# LFO global hold retains the current underlying page.
edit('ui_input.c','fm1_in.notes||ui.menu||ui.confirm||ui.layer||ui.lock||fr.on||ui.ml.on||name_on()||ui.uboot','ui.uboot')
# warn without executing on the way to update mode.
edit('ui_input.c','uint8_t chord, valid, kind, track, entry, pid, page, first, end, released;','uint8_t chord, valid, kind, track, entry, pid, page, first, end, released, warning;')
edit('ui_input.c','        if(held!=mask&&!oct_pair.released){','''        if(held==mask&&oct_pair.valid&&kind==OCT_HOME){
            unsigned elapsed=fm1_ms-oct_pair.since;
            unsigned warning=elapsed>=2000u?2:elapsed>=500u?1:0;
            if(warning>oct_pair.warning&&elapsed<3000u){
                oct_pair.warning=warning;
                ui_message(warning==2?"RELEASE: CLEAR TRACK":"HOLD 2S: CLEAR TRACK");
            }
        }
        if(held!=mask&&!oct_pair.released){''')
edit('ui_input.c','oct_pair.pending=0;oct_pair.released=0;','oct_pair.pending=0;oct_pair.released=0;oct_pair.warning=0;')
# REC long press, short press dispatches through the existing tap/double tap logic.
edit('ui_input.c','    pressed=oct_pair_input(pressed);','''    pressed=oct_pair_input(pressed);
    static uint32_t rec_hold_since;
    static uint8_t rec_hold_state;
    if((pressed&rec_bit)&&fm1_in.buttons==rec_bit&&!ui.menu&&!ui.confirm&&!ui.lock&&!name_on()&&!ui.uboot){
        rec_hold_since=fm1_ms;rec_hold_state=1;pressed&=~rec_bit;
    }
    if(rec_hold_state){
        if(fm1_in.buttons&rec_bit){
            if(rec_hold_state==1&&fm1_ms-rec_hold_since>=1500u){
                rec_hold_state=2;rec_pending=0;rec_immediate=0;
                layer_shift_lock(rec_bit,now);
                if(ui.lock==LAYER_REC){rec_grid_page=1;ui.force=1;}
            }
            pressed&=~rec_bit;
        }else{
            if(rec_hold_state==1)pressed|=rec_bit;
            rec_hold_state=0;
        }
    }''')
edit('ui_layer.c','            else if (k == 3u)\n                track_select((uint32_t)clamp((int32_t)song.sel + s, 0, NTRK - 1));','''            else if(k==2u){fg_rec_start=(uint8_t)clamp((int)fg_rec_start+s,0,2);settings_save();}
            else if (k == 3u)
                track_select((uint32_t)clamp((int32_t)song.sel + s, 0, NPART - 1));''')
edit('ui_layer.c','draw_column(2, "", "", "", VR_THEME, -1, ICON_NONE);\n            draw_column(3, "TRACK", track','draw_column(2, "START", fg_rec_start==FG_REC_KEY?"KEY":fg_rec_start==FG_REC_COUNT?"COUNT":"INSTANT", "", VR_LIVE, -1, ICON_NONE);\n            draw_column(3, "TRACK", track')
print('Beta 9.3 overlay applied')
# Correct lexical engine order (S-OMNI before SAMPLE, preserving stable IDs).
edit('engines.c','11, 2, 4, ENGI_OMNI,','11, 2, ENGI_OMNI, 4,')
# Use longer, matched piano loops and declick the wrap without storing new PCM.
edit('eng_sample.c','{0,9922,6448,7056,19661,576,-6006,56,0,42,1},\n {4962,9922,4908,5515,19661,768,9353,60,43,54,1},\n {9924,9922,7312,7969,19661,960,4182,46,55,66,1},\n {14886,9922,7256,8117,19661,1152,-1162,59,67,78,1},\n {19848,9922,7384,8105,19661,1344,-315,43,79,127,1}', '''{0,9922,5880,7832,19661,576,7808,56,0,42,1},
 {4962,9922,6359,8215,19661,768,-6726,46,43,54,1},
 {9924,9922,6640,8439,19661,960,-2813,57,55,66,1},
 {14886,9922,6678,8478,19661,1152,-5270,52,67,78,1},
 {19848,9922,6257,8105,19661,1344,-1214,46,79,127,1}''')
edit('eng_sample.c','    int32_t sample=v->s[0];\n    if (pos > z->le','''    int32_t sample=v->s[0];
    /* At a loop seam, fade the discontinuity over the next decoded samples.
     * Decoder state remains untouched: no accumulating predictor error. */
    int32_t correction=(int32_t)v->ph[2];
    if(correction==(int32_t)0x80000000u)correction=v->s[3]-sample;
    if(correction){
        sample=clamp(sample+correction,-32768,32767);
        correction-=(correction>>4)+(correction>0);
    }
    v->ph[2]=(uint32_t)correction;
    if (pos > z->le''')
edit('eng_sample.c','        v->s[1] = z->idx;\n    }','        v->s[1] = z->idx;\n        v->ph[2]=0x80000000u;\n    }')
edit('eng_sample.c','    v->ph[1] = 0;\n    v->s[0] = 0;','    v->ph[1] = 0;\n    v->ph[2] = 0;\n    v->s[0] = 0;')
# Keep diagnostics available after automatic fallback, distinguish mailbox from timeout.
edit('main.c','ui_message("CORE 2 FAILED: 1 CORE");','ui_message(fm1_c1_gave_up==1?"CORE 2: MAILBOX FAIL":"CORE 2: TIMEOUT");')
edit('ui_menu.c','    cv_text(8,75,&AF_S,fg_save_ready()?','''#if defined(FG_HW_METRICS) && FELUCCA_CPU2
    if(fm1_c1_gave_up)cv_text(8,72,&AF_S,fm1_c1_gave_up==1?"CORE 2: MAILBOX FAIL":"CORE 2: TIMEOUT",T_ACCENT);
    else
#endif
    cv_text(8,75,&AF_S,fg_save_ready()?''')
# Disable irrelevant LFO page gesture on releasing a mode-hold. Keep REC start preference change effective immediately.
edit('ui_layer.c','fg_rec_start+s,0,2);settings_save();','fg_rec_start+s,0,2);rp_apply();lys.rp_dirty=1;')
# ARP transport phase option, per track, using reserved retired FX03 project bytes.
edit('seq.c','static uint8_t fg_rec_start;','static uint8_t fg_rec_start;\nstatic uint8_t fg_arp_sync[NTRK];')
edit('seq.c','            t->seq_cnt = 0;\n            take_pass[trk_index(t)]++;','''            t->seq_cnt = 0;
            if(fg_arp_sync[trk_index(t)]&&fg_arp_mode(t)&&t->nheld){
                arp_off(t);t->arp_pos=0xFFFFFFF;t->arp_idx=0xFFFFFFFFu;
            }
            take_pass[trk_index(t)]++;''')
edit('params.c','    {"ARP 2", FAM_ARP, SC_TRACK, GR_ARP2, {P_ASWING, P_APROB, P_AHOLD, P_AORDER}},','    {"ARP 2", FAM_ARP, SC_TRACK, GR_ARP2, {P_ASWING, P_APROB, P_AHOLD, P_AORDER}},\n    {"ARP SYNC", FAM_ARP, SC_TRACK, GR_ARP2, {0xFF,0xFF,0xFF,0xFF}},')
edit('ui.c','static int groove_visible(const page_t *pg){','static int groove_arp_sync(const page_t *pg){return pg->fam==FAM_ARP&&pg->graph==GR_ARP2&&pg->id[0]==0xff;}\nstatic int groove_visible(const page_t *pg){')
edit('ui_input.c','    if(live_eq(pg)){','    if(groove_arp_sync(pg)){if(slot==0){fg_arp_sync[song.sel]=steps>0;autosave_soon();ui.force=1;}return;}\n    if(live_eq(pg)){')
edit('ui_draw.c','    if(live_eq(cur_page())){','    if(groove_arp_sync(cur_page())){draw_column(0,"PHASE",fg_arp_sync[song.sel]?"SYNC":"FREE","",VR_LIVE,-1,ICON_NONE);return;}\n    if(live_eq(cur_page())){')
# Reset shortcut on the custom page.
p=src/'upreset.c';s=p.read_text();s=s.replace('if(groove_clean(p)){for(unsigned j=0;j<4;j++)clean_knob','if(groove_arp_sync(p)){fg_arp_sync[k]=0;}\n    else if(groove_clean(p)){for(unsigned j=0;j<4;j++)clean_knob');p.write_text(s)
edit('project.c','/* retired FX03 payload reserved for compatibility */','memcpy(b+ae_at+64+sizeof form,"AS93",4);memcpy(b+ae_at+68+sizeof form,q->fx3_values,sizeof q->fx3_values);')
edit('project.c','memset(q->fx3_values,0,sizeof q->fx3_values);','''memset(q->fx3_values,0,sizeof q->fx3_values);
        if(ae_at+68+sizeof form+sizeof q->fx3_values<=end&&!memcmp(b+ae_at+64+sizeof form,"AS93",4))
            for(unsigned j=0;j<NTRK;j++)q->fx3_values[j][0]=b[ae_at+68+sizeof form+j*4]&1u;''')
edit('project.c','memset(p->fx3_values,0,sizeof p->fx3_values);','memset(p->fx3_values,0,sizeof p->fx3_values);for(unsigned j=0;j<NTRK;j++)p->fx3_values[j][0]=fg_arp_sync[j];')
edit('project.c','memcpy(ae_mode,p->auto_eq,NTRK);','memcpy(ae_mode,p->auto_eq,NTRK);for(unsigned j=0;j<NTRK;j++)fg_arp_sync[j]=p->fx3_values[j][0]&1u;')
edit('project.c','h=as_mix(h,ae_mode,sizeof ae_mode);','h=as_mix(h,ae_mode,sizeof ae_mode);h=as_mix(h,fg_arp_sync,sizeof fg_arp_sync);')
edit('project.c','memset(ae_mode,0,NTRK);','memset(ae_mode,0,NTRK);memset(fg_arp_sync,0,sizeof fg_arp_sync);')
# Keep the original restore-on-release behaviour for the medium chord; warning precedes it.
edit('ui_input.c','static void edit_param(uint32_t slot, int32_t steps)\n{','static void autosave_soon(void);\nstatic void edit_param(uint32_t slot, int32_t steps)\n{')
# FM6 feedback phase is modular; signed overflow is undefined and can be miscompiled.
edit('fm6_core.c','fm6_sin(phase + s)','fm6_sin((uint32_t)phase + (uint32_t)s)')
# LOFI can produce intentionally DC-corrected pulses wider than signed Q15.
# Keep the filter's product exact via high/low decomposition, no 64-bit multiply.
edit('eng_lofi.c','lp += mulq15(held - lp, lpk);','int32_t d=held-lp;\n        lp += (d>>15)*lpk + (((d&32767)*lpk)>>15);')
# Locked performance/settings layers used to close on the initial LFO edge.
# Defer that edge until a short release; the long mode gesture must retain them.
edit('ui_input.c','    static uint8_t mode_pending;\n    if(pressed&mode_bit){mode_since=fm1_ms;mode_pending=1;}','''    static uint8_t mode_pending,mode_layer_press;
    if(pressed&mode_bit){
        mode_since=fm1_ms;mode_pending=1;
        if(ui.lock&&fm1_in.buttons==mode_bit){mode_layer_press=1;pressed&=~mode_bit;}
    }
    if(mode_layer_press&&!(fm1_in.buttons&mode_bit)){
        if(mode_pending)pressed|=mode_bit;
        mode_layer_press=0;
    }''')
edit('ui_input.c','        mode_pending=0;ui.pg_down &= (uint16_t)~mode_bit;','        mode_pending=mode_layer_press=0;ui.pg_down &= (uint16_t)~mode_bit;')
# Preserve the current PRO-only menu tab while toggling, not a blank tab strip.
edit('ui_menu.c','static uint32_t groove_tabs(void){return groove_advanced?MTAB_COUNT:MTAB_SYSTEM;}','static uint32_t groove_tabs(void){unsigned t=MI_TAB[ui.menu_sel%MI_COUNT];return groove_advanced?MTAB_COUNT:t>=MTAB_SYSTEM?t+1u:MTAB_SYSTEM;}')
# Also retire the already-hidden legacy Wavetable OMNI PURE alias without
# changing the old Wavetable stored ID range or the WAVETABLE sound engine.
sub('eng_wavetable.c',r' \{"OMNI PURE"[^\n]*\n','')
edit('eng_wavetable.c','static const engine_t ENG_WAVETABLE={','static const uint8_t WT_PRESETS_MAP[]={0,1,2,3,4,5,6,7,255};\nstatic const engine_t ENG_WAVETABLE={')
edit('eng_wavetable.c','.presets=WT_PRESETS,.npresets=NELEM(WT_PRESETS),','.presets=WT_PRESETS,.npresets=9,.preset_map=WT_PRESETS_MAP,.preset_first=0,')
