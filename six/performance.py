# SPDX-License-Identifier: GPL-3.0-only
# LIVE owns every pixel below its header. Never clear the old card edges first.
change('ui_draw.c','static void draw_frame(void)\n{','static void draw_frame(void)\n{\n    if(live_rows())return;')
change('ui_graph.c','        cv_begin(240,2,T_BG);cv_blit(0,198);','')
change('ui_home.c','    cv_begin(240,40,T_BG);','    cv_begin(240,42,T_BG);')
change('ui_home.c','    cv_blit(0,200);','    cv_blit(0,198);')
f='chain_simple.c'
change(f,'    if(transport_busy()||lists.song||trk_keep(k))return 0;', '''    if(launch_q[k].done||trk_keep(k))return 0;''')
change(f,'        lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=0;', '''        lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=0;
        if(lists.cur[k]==e&&!trk_pid[k]){trk_pid[k]=id+1;trk_sig[k]=0;}''')
change(f,'    if(!entry_go(k,dest*2)&&!BK_ON)ui_message("RAM ONLY");ui.cursor=0;ui.force=1;', '''    if(song.playing){
        launch_t *q=&launch_q[k];
        unsigned g=motion_guard();
        q->armed=0;chain_go[k]=0;
        motion_unguard(g);
        bank_poll_trk(k);
        if(trk_keep(k)||stage_entry(k,dest*2,LAUNCH_NOW,0,0)==4){
            ui_message("RAM FULL");return;
        }
    }else if(entry_go(k,dest*2))return;
    ui.cursor=0;ui.force=1;''')
change(f,'        if(!bank_used(k,a)||!bank_used(k,a+1)){\n            ui_message("STOP TO CREATE");return;', '''        if(!section_prepare(k,a)){
            ui_message("RAM FULL");return;''')
change(f,'ui_message(transport_busy()?"STOP TO CREATE":"BANK BUSY");','ui_message("RAM FULL");')
# A manual selection lasts to the next arrangement pass. Other lanes keep their clocks.
change('seq.c','    uint32_t end,when;', '    uint32_t end,when,start[6];')
change('launch.c','            track_t *t=&trk[k];\n            launch_swap(t);','            track_t *t=&trk[k];\n            ar.start[k]=q->at;\n            launch_swap(t);')
change('bank.c','    uint32_t f, l, j;\n    k %= NTRK;', '''    uint32_t f, l, j;
    if(k<6&&e<12&&resize_to[k][e/2]&&bank_used(k,e)){
        unsigned n=resize_to[k][e/2];
        return ((e&1)?(n>64?n-64:0):(n>64?64:n))*DIV_48[pool_div(ent_pat(k,e))];
    }
    k %= NTRK;''')
change(f,'        ar.when=q->at+ent_len48(k,e);','        ar.when=ar.start[k]+ent_len48(k,e);')
change(f,'static void live_pick(int delta){\n    if(ar.run)return;', '''static void live_pick(int delta){
    bank_poll_trk(song.sel);
    if(ar.run&&ar.run!=1)return;''')
change(f,'    if(song.playing){\n        launch_t *q=&launch_q[k];\n        unsigned g=motion_guard();','''    if(song.playing){
        launch_t *q=&launch_q[k];
        if(trk_keep(k)){ui_message("RAM FULL");return;}
        unsigned g=motion_guard();
        unsigned arranged=ar.run;
        if(q->done||!song.playing||(arranged&&arranged!=1)){motion_unguard(g);return;}
        if(arranged)ar.run=4;''')
change(f,'        bank_poll_trk(k);\n        if(trk_keep(k)||stage_entry(k,dest*2,LAUNCH_NOW,0,0)==4){\n            ui_message("RAM FULL");return;\n        }','''        if(arranged){
            unsigned now=launch_steps*12u+launch_pos*12u/div_samples(2);
            ar.when=(now+24>=ar.end)?ar.end:(now/12+1)*12;
        }
        int rc=stage_entry(k,dest*2,LAUNCH_NOW,arranged?3:0,0);
        if(arranged){RING_PUBLISH();if(ar.run==4)ar.run=1;}
        if(rc==4||rc==1){ui_message("CHECK PATTERN");return;}''')
change(f,'static void groove_steps(int32_t delta){\n    if(ar.run)return;', '''static void groove_steps(int32_t delta){
    bank_poll_trk(song.sel);
    if(ar.run&&ar.run!=1)return;''')
change(f,'        if(lists.song||user_staged(k)||poly_pending_len[k]||poly_live_len[k]||q->done){','''        if(user_staged(k)&&q->slot<12&&!q->done){
            unsigned b=q->slot&~1u;
            int old=resize_to[k][b/2];
            if(!old)old=pool_len(ent_pat(k,b))+(ent_link(k,b)?pool_len(ent_pat(k,b+1)):0);
            unsigned n=clamp(old+delta,1,128),g=motion_guard();
            if(q->armed&&!q->done){
                resize_to[k][b/2]=n;lists.ent[k][b][1]=n>64?REPS_CHAIN:0;
                ui.force=1;
            }
            motion_unguard(g);return;
        }
        if(poly_pending_len[k]||poly_live_len[k]||q->done){''')
change(f,'            if(n<=64&&!part&&q->adv)q->armed=0;', '''            if(ar.run==1&&q->adv==3){
                unsigned now=launch_steps*12u+launch_pos*12u/div_samples(2);
                if(now+24<ar.end){
                    ar.run=4;q->armed=0;
                    if(part&&n<=64)ar.start[k]=now;
                }
            }else if(n<=64&&!part&&q->adv)q->armed=0;''')
change(f,'        motion_unguard(guard);\n        return;\n    }\n    if(transport_busy())return;', '''        motion_unguard(guard);
        if(ar.run==4){arr_poll();RING_PUBLISH();if(ar.run==4)ar.run=1;}
        return;
    }
    if(transport_busy())return;''')
change('ui_home.c','    fmt_int(steps,chain_summary_total(song.sel));','''    unsigned queued=bank_next(song.sel)/2;
    fmt_int(steps,user_staged(song.sel)&&queued<6&&resize_to[song.sel][queued]?
        resize_to[song.sel][queued]:chain_summary_total(song.sel));''')
# A queued manual override in ARRANGE is also a K3/K4 target until its step arrives.
change('bank.c','launch_q[k % NTRK].armed && !launch_q[k % NTRK].adv','launch_q[k % NTRK].armed && (!launch_q[k % NTRK].adv || (launch_q[k % NTRK].adv==3&&launch_q[k % NTRK].mode==LAUNCH_NOW))')
change(f,'    if(dest==cur){bank_cancel(k);return;}', '''    if(dest==cur){
        if(ar.run&&user_staged(k)){
            unsigned g=motion_guard();
            if(ar.run==1&&user_staged(k)){ar.run=4;launch_q[k].armed=0;}
            motion_unguard(g);
            if(ar.run==4){arr_poll();RING_PUBLISH();if(ar.run==4)ar.run=1;}
        }else bank_cancel(k);
        ui.force=1;return;
    }''')
# A cleared step must compare equal to a fresh rest in ram_put.
change('ui.c','static void step_clear(step_t *st)\n{','static void step_clear(step_t *st)\n{\n    memset(st->note,0,sizeof st->note);')
# A NOW change in mid-pass must still take the upcoming 64/65 boundary.
change('launch.c','    take_p0[k] = take_pass[k];                     /* (phase 5)', '    take_p0[k] = (uint16_t)(take_pass[k] - (now && !ar.run && !launch_q[k].adv)); /* (phase 5)')
change(f,'        int rc=stage_entry(k,dest*2,LAUNCH_NOW,arranged?3:0,0);','''        unsigned target=dest*2;
        if(!arranged && !lists.song && trk[k].p[P_DIR]==DIR_FWD &&
           chain_summary_total(k)==128 && ent_link(k,target) &&
           (resize_to[k][dest]?resize_to[k][dest]==128:
            pool_len(ent_pat(k,target))==64&&pool_len(ent_pat(k,target+1))==64)){
            unsigned pos=(lists.cur[k]&1u)*64+trk[k].seq_idx;
            target+=((pos+1)&127u)>=64;
        }
        int rc=stage_entry(k,target,LAUNCH_NOW,arranged?3:0,0);''')
