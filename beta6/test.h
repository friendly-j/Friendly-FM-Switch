// Test the exact empty-track failure, full-bank blank reuse, and preset roundtrip.
static void beta6_test(void){
    host_storage=1;memset(bk_ram,255,sizeof bk_ram);bank_boot();project_new();transport_req=0;
    for(unsigned k=0;k<6;k+=3){
        track_select(k);section_edit(0);assert(!trk_pid[k]);
        for(unsigned p=0;p<6;p++){
            if(p)live_pick(1);assert(live_pattern(k)==p);
            groove_steps(128-chain_summary_total(k));assert(chain_summary_total(k)==128);
            groove_steps(16-128);assert(chain_summary_total(k)==16);
            section_edit(0);assert(seq_is_empty(TSEL));
        }
        for(int p=4;p>=0;p--){live_pick(-1);assert(live_pattern(k)==p);}
    }
    assert(pend_free()==PEND_N);assert(keep_waiting());assert(!keep_all());assert(!keep_waiting());
    // Six-track, 36-section pattern clear and preservation of each length.
    project_new();transport_req=0;
    for(unsigned k=0;k<6;k++){
        track_select(k);
        for(unsigned p=0;p<6;p++){
            if(p)live_pick(1);
            groove_steps(128-chain_summary_total(k));assert(chain_summary_total(k)==128);
            if(k==0||k==1){uint8_t note=60+k;put_step(TSEL,0,1,&note,ST_NOTE,0);
                assert(!ent_go(k,2*p+1));put_step(TSEL,63,1,&note,ST_NOTE,0);assert(!ent_go(k,2*p));}
        }
    }
    track_select(0);track_clear_all(0);
    for(int p=5;p>=0;p--){if(p<5)live_pick(-1);assert(chain_summary_total(0)==128&&seq_is_empty(TSEL));
        assert(!ent_go(0,p*2+1));assert(seq_is_empty(TSEL));assert(!ent_go(0,p*2));}
    track_select(1);assert(!seq_is_empty(TSEL));assert(!keep_all());
    bank_boot();assert(!pat_read(ent_pat(0,0),bk_rec)&&record_blank(bk_rec));
    // Test factory sound overlay and restore, including all added effects.
    track_select(0);set_engine(0);unsigned e=TSEL->eng_req,p=TSEL->preset;
    uint8_t note=66;put_step(TSEL,0,1,&note,ST_NOTE,0);TSEL->p[P_LEVEL]=77;TSEL->p[P_PAN]=-13;
    int factory=TSEL->p[P_ATK];TSEL->p[P_ATK]=factory==127?11:127;
    int altered=TSEL->p[P_ATK];
    rack_knob[0][2]=-63;clean_knob[0][1]=89;fx3_knob[0][3]=101;ae_mode[0]=3;TSEL->p[P_REV]=99;
    custom_save();unsigned slot=custom_slot(e,p);assert(slot<UP_SLOTS);
    assert(!TSEL->user&&TSEL->preset==p);
    custom_factory();assert(TSEL->p[P_ATK]==factory&&!rack_knob[0][2]&&!clean_knob[0][1]&&!fx3_knob[0][3]&&!ae_mode[0]);
    assert(TSEL->p[P_LEVEL]==77&&TSEL->p[P_PAN]==-13&&TSEL->step[0].note[0]==66);
    apply_preset(p);assert(TSEL->p[P_ATK]==altered&&rack_knob[0][2]==-63&&clean_knob[0][1]==89&&fx3_knob[0][3]==101&&ae_mode[0]==3&&TSEL->p[P_REV]==99);
    assert(TSEL->p[P_LEVEL]==77&&TSEL->p[P_PAN]==-13&&TSEL->step[0].note[0]==66);
    // Legacy bank upgrade retains the preset record, but does not invent FX metadata.
    unsigned bank=slot/UP_PER_BANK;up_bank_t saved=up_bank[bank];
    up_bank_check(bank,__builtin_offsetof(up_bank_t,fx));assert(up_used(slot)&&custom_slot(e,p)==UP_SLOTS);
    up_bank[bank]=saved;up_bank_check(bank,sizeof saved);assert(custom_slot(e,p)==slot);
    // Capacity limit must be genuine: all 16 nonempty buffers can be used, then clearing frees one.
    project_new();transport_req=0;host_storage=0;bank_boot();
    memset(bk_rec,0,BK_REC);rec_empty(bk_rec,TSEL);
    step_t st={0};step_clear(&st);st.n=1;st.note[0]=60;step_put9(bk_rec+BK_STEPS,&st);
    for(unsigned i=0;i<PEND_N;i++)assert(!pat_keep_rec(i,bk_rec));
    assert(pat_keep_rec(PEND_N,bk_rec));
    rec_empty(bk_rec,0);assert(!pat_keep_rec(0,bk_rec));
    step_put9(bk_rec+BK_STEPS,&st);assert(!pat_keep_rec(PEND_N,bk_rec));
    puts("PASS Beta 6: empty tracks 1/4, all A-F at 128, clear one track, custom/stock preset roundtrip, legacy records, actual 16-slot RAM limit");
}
