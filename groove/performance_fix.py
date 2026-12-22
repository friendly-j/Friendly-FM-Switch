# SPDX-License-Identifier: GPL-3.0-only
# Reproduced while sweeping the full preset bank over a running pattern.
for f,old,new in [
 ('eng_analog.c','16000) << 1;', '16000) * 2;'),
 ('eng_analog.c','(uint32_t)((m->shape - (64 << 8)) << 15)','((uint32_t)(m->shape - (64 << 8)) << 15)'),
 ('eng_fm6.c','lvl << 16','lvl * 65536'),
 ('eng_formant.c','(x << 6)','(x * 64)'),
 ('eng_trio.c','voice_amp2(y << 1,','voice_amp2(y * 2,'),
 ('eng_sample.c','(s >> sh) << sh','(s >> sh) * (1 << sh)'),
 ('fm6_core.c','FM6_OP_LOOP(phase + in[i],','FM6_OP_LOOP((uint32_t)phase + (uint32_t)in[i],'),
 ('drum_voice.c','((int32_t)(e >> 1) * c->g[0]) >> 15','((int64_t)(e >> 1) * c->g[0]) >> 15'),
 ('drumx_voice.c','clamp((OUT) << 1,','clamp((OUT) * 2,')]:
    every(f,old,new)
# Use the existing nest-safe interrupt guard while publishing parameters,
# including the engine remaps made by SAMPLE and GRAIN factory sounds.
f='ui.c'
sub(f,'    if(replacement!=255u){t->eng_req=', '''    if(!e->npresets){load_end(t);return;}
    uint32_t guard=motion_guard();
    if(replacement!=255u){t->eng_req=''')
change(f,'    if (!e->npresets) {\n        load_end(t);','    pi = preset_orig(e, pi % e->npresets);','')
sub(f,'    if(e==&ENG_DRUM && pi>=ROOM_START && t==TSEL && t->p[P_E0]==DK_STUDIO_DRY)\n        ui_message("USING STUDIO DRY");','')
sub(f,'    fm6_track_loaded(t);                              /* FM6: the preset\'s patch (its SLOT) */','''    fm6_track_loaded(t);
    motion_unguard(guard);
    if(e==&ENG_DRUM && pi>=ROOM_START && t==TSEL && t->p[P_E0]==DK_STUDIO_DRY)
        ui_message("USING STUDIO DRY");''')
# Use the requested sound on an engine change, avoiding a second, intermediate load.
sub(f,'static int set_engine_of(track_t *t, uint32_t ei)\n{','static int engine_preset(track_t *t, uint32_t ei, uint32_t preset)\n{')
sub(f,'    apply_preset_to(t, 0);\n    fm1_irq_on();','    apply_preset_to(t, preset);\n    fm1_irq_on();')
sub(f,'static void apply_preset(uint32_t pi) {','''static int set_engine_of(track_t *t,uint32_t ei){return engine_preset(t,ei,0);}
static void apply_preset(uint32_t pi) {''')
change(f,'    } else if (e == TSEL->eng_req || !select_engine(e))','    if(!list_mode()){home_nav', '''    } else if(e<NENGINES && k<ENGINES[e]->npresets){
        if(e==TSEL->eng_req)apply_preset(k);
        else if(engine_preset(TSEL,e,k))return;
    }else return;
''')
# Apply a one-time preference migration for previously locked units. Respect
# deliberate menu changes saved after the migration.
sub(f,'    if (save)\n        settings_save();','''    if(ui_set_rev<4u){
        ui_prefs&=~PREF_BPM_LOCK;
        ui_set_rev=4u;
        save=1;
    }
    if (save)
        settings_save();''')
sub('ui_input.c','(fm1_ms-mode_since)>=3000u','(fm1_ms-mode_since)>=1500u')
sub('ui_draw.c','MODE   LFO 3S','MODE   LFO 1.5S')
sub('ui_draw.c','MODE   REPEAT 3S','MODE   REPEAT 1.5S')
# SEQ taps change pages. SELECT can still move between pattern halves.
sub('ui_input.c','if(lytap==LAYER_SEQ && !grid_on() && !ui.home','''if(lytap==LAYER_SEQ && !groove_advanced && groove_seq() && !name_on()){
            if(grid_on())*page_lane_p()=ui.lane;
            open_family(FAM_SEQ);
            ui.force=1;
        }else if(lytap==LAYER_SEQ && !grid_on() && !ui.home''')
# More differentiated voicings, with adaptive trim and the existing +/-12 dB cap.
sub('track_eq.c','{2,1,0,-2},{-1,-1,1,2},{3,-2,0,1}', '{5,2,-1,-5},{-3,-2,3,5},{6,-4,-1,3}')
every('track_eq.c','?-3:', '?-5:')
every('track_eq.c','?-1:s->','?-2:s->')
every('track_eq.c','?1:0;', '?3:0;')
sub('track_eq.c','-s->lift[j],-3,3','-s->lift[j],-6,6')
# Keep upstream authors and licensing. The old QR points at the upstream project.
sub('main.c','"SKIFF CRASH"','"FRIENDLY GROOVE CRASH"')
for old,new in [('Based on Sillage by T-TAURI','Firmware by friendly-j'),('Skiff: illuminus5','T-TAURI, illuminus5'),('github.com/illuminus5','github.com/friendly-j'),('/skiff','/Friendly-FM-Switch')]:
    every('ui_menu.c',old,new)
sub('ui_menu.c','        draw_about_qr(158, y + 122);','')
# Sample indices cannot be shared across synth/sample transitions. Invalid
# zones (including the empty-user sentinel) point to a silent descriptor.
sub('eng_sample.c','    return zi < 0x8000u ? &SMP_ZONES[zi] : &usr_zone[(zi >> 5) & 3u][zi & 31u];','''    static const smp_zone_t empty={0};
    if(zi<NELEM(SMP_ZONES))return &SMP_ZONES[zi];
    if(zi<0x8000u || zi>=0x8000u+SMP_USER_SLOTS*32u)return &empty;
    uint32_t slot=(zi-0x8000u)>>5,index=zi&31u;
    if(index>=16u || index>=usr_nz[slot])return &empty;
    return &usr_zone[slot][index];''')
sub('eng_drum.c','    if (L->role != role || L->v.type != dv_run_type(role))', '''    v->s[5]=0;v->s[6]=1;
    if (L->role != role || L->v.type != dv_run_type(role))''')
sub('eng_drum.c','if (sampled && v->env && L->owner == i + 1u && v->s[5] && v->s[6] != 1)', '''if (sampled && v->env && L->owner == i + 1u && v->s[5] && v->s[6]!=1 &&
        v->ph[1]<65536u && (uint32_t)v->s[7]<=16777216u && smp_zone((uint32_t)v->s[5])->n)''')
sub('eng_drum.c','    if (!v->s[5] || !z->n || v->s[6] == 1)', '    if (!v->s[5] || !z->n || v->s[6] == 1 || frac>=65536u || (uint32_t)v->s[7]>16777216u)')
# Clear engine-specific values once the outgoing sound has faded.
sub('voice.c','        t->engine = eng_idx(t->eng_req);','''        memset(t->v,0,sizeof t->v);
        t->engine = eng_idx(t->eng_req);''')
# HOME in LIVE uses two LCD strips, so the same small canvas covers 216 px.
sub('ui.c','static uint32_t large_kind(void)', '''static int live_rows(void){return groove_home()&&!groove_advanced&&!ui.home_scope;}
static uint32_t large_kind(void)''')
sub('ui_draw.c','    draw_columns();\r\n    felucca_dbg.stage = 5;', '    if(!live_rows())draw_columns();\n    felucca_dbg.stage = 5;')
sub('ui_draw.c','    draw_foot();\r\n    ui.force = 0;', '    if(!live_rows())draw_foot();\n    ui.force = 0;')
sub('ui_graph.c','    ui.graph_sig = sig;\n    cv_begin(240, graph_h(), T_BG);','''    ui.graph_sig = sig;
    if(live_rows()){
        cv_oy=0;
        for(unsigned base=0;base<8;base+=4){
            cv_begin(240,108,T_BG);track_rows(base,4,27);
            cv_blit(0,24+base*27);
        }
        return;
    }
    cv_begin(240, graph_h(), T_BG);''')
f='ui_home.c'
sub(f,'2166136261u ^ song.sel','2166136261u ^ pf.mute ^ song.sel')
p=src/f
edits[p]=edits[p].split('static void graph_tracks(void)')[0]+'''
static void track_rows(unsigned base,unsigned count,int h){
    int big=h>17;
    for(unsigned k=base;k<base+count;k++){
        const track_t *t=&trk[k];
        uint32_t n,first=hl_bar(t,&n);
        int y=(int)(k-base)*h,sel=k==song.sel;
        int muted=t->p[P_MUTE]||!t->p[P_LEVEL]||((pf.mute>>k)&1u);
        uint16_t col=T_TRK(k),bg=sel?col:T_SURF,fg=sel?0:T_TEXT;
        char name[40],num[5];
        sound_name(t,name);fmt_int(num,k+1);
        cv_rect(0,y,240,h-1,bg);
        if(!sel&&ux.light)cv_rect(0,y,17,h-1,col);
        cv_text_on(5,y+(big?CAP_IN(V,26):CAP_IN(S,16)),big?&AF_V:&AF_S,num,sel?fg:ux.light?0:col,!sel&&ux.light?col:bg);
        const char *label=trk_ext(k)?"EXT MIDI":name;
        int wide=big && text_w(&AF_M,label)<=85;
        if(muted && (sel||ux.light))cv_rect(18,y+1,big?89:81,h-3,0);
        cv_text_fit(20,y+(wide?CAP_IN(M,26):CAP_IN(S,16)),wide?&AF_M:&AF_S,label,
                    muted?RGB(255,42,42):fg,muted&&(sel||ux.light)?0:bg,big?85:78);
        for(unsigned i=0;i<n;i++){
            const step_t *st=&t->step[first+i];
            int x=hl_cell_x(i)+(big?8:0),hit=step_on(st)||st->hit;
            cv_rect(x,y+(big?4:2),6,big?17:11,hit?(sel?0:col):sel?ux_mix(bg,0,38):ux_mix(T_SURF,T_TEXT,16));
            if(song.playing && first+i==t->seq_idx)cv_rect(x,y+h-4,6,2,fg);
        }
    }
}
static void graph_tracks(void){track_rows(0,8,17);}
'''
# Provide a transient reading when adjusting hidden performance controls.
sub('ui_input.c','static void ui_input(void)\n{','''static void live_value(unsigned k){
    if(!live_rows())return;
    static const char *const key[]={"SWING ","VOL ","STEPS ","PAN "};
    char val[16];const char *unit="";
    int16_t *p;const param_desc_t *d=home_param(k,&p);
    if(k==2)fmt_int(val,chain_summary_total(song.sel));
    else if(k==3)pan_txt(val,*p);
    else param_format(d,*p,val,&unit);
    if(unit && *unit)str_cpy(val+str_len(val),unit,sizeof val-str_len(val));
    ui_say(key[k],val);ui.msg_t=40;
}
static void ui_input(void)
{''')
sub('ui_input.c','if(ui.home && k==2){if(!mom_down())groove_steps(s);continue;}','''if(ui.home && k==2){
            if(!mom_down()){
                unsigned was=chain_summary_total(song.sel);
                groove_steps(s);
                if(was!=chain_summary_total(song.sel)||!ui.msg_t)live_value(2);
            }
            continue;
        }''')
sub('ui_input.c','            ml_knob(TSEL, (uint32_t)(vp - TSEL->p));\n        } else {','            ml_knob(TSEL, (uint32_t)(vp - TSEL->p));live_value(k);\n        } else {')
change('ui_blocks.c','    cv_rect(x-2,19,text_w(&AF_S,name)+4,2,T_ACCENT);','\n}', '''    uint16_t ink=groove_advanced?RGB(255,39,39):RGB(25,163,255);
    int end=cv_text_on(x,HEAD_SY,&AF_S,name,ink,T_BG);
    if(!groove_advanced){
        static const uint16_t star[]={16,16,56,511,254,124,108,198,130};
        for(int i=0;i<9;i++)for(int j=0;j<9;j++)
            if(star[i]&(1<<j))cv_rect(end+3+j,7+i,1,1,RGB(255,222,0));
        end+=12;
    }
    return end;''')
