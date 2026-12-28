static void oct_test_page(unsigned g,unsigned fam,unsigned which){
    ui.home=0;ui.home_scope=0;ui.menu=ui.confirm=ui.lock=ui.layer=ui.ly=0;ui.undo_w=0;
    for(unsigned i=0;i<NPAGES;i++)if(PAGES[i].graph==g&&PAGES[i].fam==fam){
        if(!which--){ui.page=i;ui.force=1;frame();return;}
    }
    assert(0);
}
static void oct_test_combo(unsigned ms,int stagger){
    uint32_t dn=1u<<panel.btn[B_OCTDN],up=1u<<panel.btn[B_OCTUP];
    fm1_in.buttons|=dn;host_pressed|=dn;
    if(stagger)frame();
    fm1_in.buttons|=up;host_pressed|=up;frame();
    frames(ms);
    fm1_in.buttons&=~dn;frame();
    fm1_in.buttons&=~up;frame();
}
static void beta61_shortcuts_test(void){
    host_storage=1;project_new();transport_req=0;track_select(0);go_home();ui.home_scope=0;frame();
    uint8_t note=60;TSEL->p[P_SLEN]=64;TSEL->seq_idx=19;
    for(unsigned j=0;j<64;j++)put_step(TSEL,j,1,&note,ST_NOTE,0);
    put_step(trk+1,0,1,&note,ST_NOTE,0);
    int oct=song.octave;
    // staggered press and staggered release: only the 16-step home view, and no octave change.
    oct_test_combo(80,1);
    for(unsigned j=0;j<64;j++)assert((TSEL->step[j].n==0)==(j>=16&&j<32));
    assert(trk[1].step[0].n==1&&song.octave==oct);
    undo_step(0);for(unsigned j=0;j<64;j++)assert(TSEL->step[j].n==1);
    ui.undo_w=0;
    // A long hold never clears, not even if one OCT is released first.
    oct_test_combo(4100,1);
    for(unsigned j=0;j<64;j++)assert(TSEL->step[j].n==1);
    assert(song.octave==oct);
    oct_test_combo(2300,0);
    for(unsigned j=0;j<64;j++)assert(TSEL->step[j].n==1);
    assert(song.octave==oct);
    // Single button still shifts only once.
    press(B_OCTUP);assert(song.octave==oct+1);
    press(B_OCTDN);assert(song.octave==oct);
    // Melodic roll uses current displayed bank, not cursor/transport bar.
    oct_test_page(GR_ROLL,FAM_SEQ,0);
    ui.bank=2;ui.cursor=1;
    oct_test_combo(70,0);
    for(unsigned j=0;j<64;j++)assert((TSEL->step[j].n==0)==(j>=32&&j<48));
    undo_step(0);ui.undo_w=0;for(unsigned j=0;j<64;j++)assert(TSEL->step[j].n==1);
    // Drum grid: clear all eight lanes of the visible bank only.
    set_engine(ENGI_DRUM);TSEL->p[P_SLEN]=64;track_defaults_steps(TSEL);
    for(unsigned j=0;j<64;j++)for(unsigned lane=0;lane<NLANE;lane++)grid_hit(TSEL,j,lane,1);
    oct_test_page(GR_ROLL,FAM_SEQ,0);ui.bank=3;ui.cursor=0;
    oct_test_combo(80,1);
    for(unsigned j=0;j<64;j++)assert(step_lanes(&TSEL->step[j])==(j>=48?0:255));
    assert(song.octave==oct);
    undo_step(0);ui.undo_w=0;
    for(unsigned j=0;j<64;j++)assert(step_lanes(&TSEL->step[j])==255);
    // Factory mix original sends, all other FX untouched.
    set_engine(0);unsigned pi=TSEL->preset;
    int16_t orig[4];for(unsigned j=0;j<4;j++){orig[j]=TSEL->p[P_DIST+j];TSEL->p[P_DIST+j]=127;}
    for(unsigned j=0;j<4;j++){rack_knob[0][j]=64;fx3_knob[0][j]=80;clean_knob[0][j]=55;}
    oct_test_page(GR_FX,FAM_FX,0);oct_test_combo(90,1);
    for(unsigned j=0;j<4;j++)assert(TSEL->p[P_DIST+j]==orig[j]&&rack_knob[0][j]==64&&fx3_knob[0][j]==80&&clean_knob[0][j]==55);
    oct_test_page(GR_INS,FAM_FX,0);oct_test_combo(80,0);
    for(unsigned j=0;j<4;j++)assert(!rack_knob[0][j]&&fx3_knob[0][j]==80&&clean_knob[0][j]==55);
    oct_test_page(GR_INS,FAM_FX,1);oct_test_combo(80,0);
    for(unsigned j=0;j<4;j++)assert(!fx3_knob[0][j]&&clean_knob[0][j]==55);
    groove_advanced=1;oct_test_page(GR_INS,FAM_FX,2);oct_test_combo(80,1);
    for(unsigned j=0;j<4;j++)assert(!clean_knob[0][j]);
    oct_test_page(GR_TRACK_EQ,FAM_FX,0);
    for(unsigned j=0;j<4;j++)TSEL->p[P_EQ_G0+j]=8;
    ae_mode[0]=2;oct_test_combo(80,1);
    for(unsigned j=0;j<4;j++)assert(!TSEL->p[P_EQ_G0+j]);
    assert(!ae_mode[0]&&TSEL->preset==pi);
    // Explicitly verify prolonged hold does not reset FX.
    rack_knob[0][0]=75;oct_test_page(GR_INS,FAM_FX,0);
    oct_test_combo(4100,1);assert(rack_knob[0][0]==75);
    assert(FG_OCT_UPDATE_MS==4000u&&FG_OCT_SHORT_MS<FG_OCT_UPDATE_MS);
    puts("PASS Beta 6.1: staggered OCT pair, single octave, 16-step HOME and melodic/drum SEQ clear, undo, FX pages, long hold exclusion");
}
