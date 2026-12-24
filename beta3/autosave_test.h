// SPDX-License-Identifier: GPL-3.0-only
// Test actual persistence scheduling/serialization with an isolated object
// store and the existing simulated NOR pattern bank.
static void beta3_autosave_test(void){
    memset(bk_ram,255,sizeof bk_ram);bank_boot();project_new();transport_req=0;
    memset(&as,0,sizeof as);fg_test_len=fg_test_writes=0;
    assert(!autosave_boot(1));
    uint8_t note=51;
    put_step(&trk[0],0,1,&note,ST_NOTE,0);
    trk[0].p[P_REV]=43;song.g[G_BPM]=97;
    track_select(1);
    uint32_t sig=autosave_sig();
    rack_knob[0][0]=41;assert(autosave_sig()!=sig);sig=autosave_sig();
    clean_knob[0][0]=35;assert(autosave_sig()!=sig);sig=autosave_sig();
    ae_mode[0]=1;assert(autosave_sig()!=sig);sig=autosave_sig();
    groove_punch[0][0]=12;assert(autosave_sig()!=sig);
    song.playing=1;
    for(unsigned i=0;i<30;i++){fm1_ms+=250;autosave_poll();}
    assert(!fg_test_writes);
    song.playing=0;transport_req=0;
    for(unsigned k=0;k<NTRK;k++)memset(trk[k].v,0,sizeof trk[k].v);
    for(unsigned i=0;i<120;i++){fm1_ms+=250;autosave_poll();}
    assert(fg_test_writes&&fg_test_len);
    unsigned n=fg_test_writes;
    // Change ONLY a new rack effect; it must independently trigger autosave.
    rack_knob[0][0]=56;
    for(unsigned i=0;i<120;i++){fm1_ms+=250;autosave_poll();}
    assert(fg_test_writes==n+1);
    project_new();transport_req=0;bank_boot();memset(&as,0,sizeof as);
    assert(autosave_boot(1));
    assert(song.g[G_BPM]==97&&song.sel==1&&trk[0].p[P_REV]==43);
    assert(trk[0].step[0].n==1&&trk[0].step[0].note[0]==51);
    assert(rack_knob[0][0]==56&&clean_knob[0][0]==35&&ae_mode[0]==1&&groove_punch[0][0]==12);
    puts("PASS actual autosave scheduling: zero playback writes, idle commit, FX-only dirty detection, reboot restore of notes, BPM, selected track and effects");
}
