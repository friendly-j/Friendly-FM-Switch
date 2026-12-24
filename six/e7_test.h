// SPDX-License-Identifier: GPL-3.0-only
static void blank_live_test(void){
    memset(bk_ram,255,sizeof bk_ram);bank_boot();project_new();
    transport_req=0;go_home();ui.home_scope=0;frame();
    seq_start();frame();
    unsigned top=bk.top;
    for(unsigned k=0;k<6;k++){
        track_select(k);frame();
        uint8_t n=44+k;put_step(TSEL,0,1,&n,ST_NOTE,0);
        for(unsigned j=1;j<=10;j++){
            dial(EN_K3,j>5?-1:1);
            for(int t=0;t<6;t++)seq_tick(&trk[t],div_samples(2));
            frame();assert(live_pattern(k)==(j>5?10-j:j));
        }
        assert(TSEL->step[0].note[0]==n);
    }
    assert(bk.top==top&&blank_first()!=BK_POOL&&song.playing);
    seq_stop();frame();
    host_fail_program=3;
    assert(keep_all()==2&&keep_waiting());
    assert(!project_save(0));assert(!keep_waiting()&&section_store_ok());
    bank_boot();project_load(0);frame();
    for(unsigned k=0;k<6;k++){
        assert(trk[k].step[0].note[0]==44+k);
        for(unsigned j=0;j<12;j++)assert(bank_used(k,j));
    }
    puts("PASS 72 live allocations, zero playback commits, interrupted flush, retry and reload");
}
static void full_live_test(int slot){
    go_home();ui.home_scope=0;frame();song.master_q12=4096;song.g[G_BPM]=149;
    for(int k=0;k<6;k++){
        assert(!ent_go(k,0));
        trk[k].p[P_MUTE]=0;trk[k].p[P_LEVEL]=80;
        trk[k].p[P_DIST]=72;trk[k].p[P_CHOR]=82;trk[k].p[P_DLY]=64;trk[k].p[P_REV]=72;
        for(int j=0;j<4;j++){rack_knob[k][j]=36;clean_knob[k][j]=20;}
        ae_mode[k]=1+k%4;trk[k].p[P_ITYPE]=IT_JUNO;trk[k].p[P_IMIX]=42;
        trk[k].p[P_SLCR]=SL_GATE;trk[k].p[P_SLDEPTH]=48;
        trk[k].p[P_EQ_G0]=3;trk[k].p[P_EQ_G1]=-2;trk[k].p[P_EQ_G2]=4;
    }
    unsigned top=bk.top,blocks=0,steps=0,prev=999,active=0,pass=0;
    int32_t buf[CTL*2];
    seq_start();frame();
    while(steps<768){
        mix_block(buf,CTL);assert(++blocks<150000&&song.playing);
        if(blocks%16==0)frame();
        for(unsigned k=0;k<6;k++)if(trk[k].peak&&rack[k].running)active|=1u<<k;
        if(trk[0].seq_idx!=prev){
            prev=trk[0].seq_idx;frame();
            for(int k=0;k<6;k++){
                unsigned part=pass*2+(steps%128)/64;
                step_t *s=trk[k].step+prev;
                if(lists.cur[k]!=part||trk[k].seq_idx!=steps%64)
                    fprintf(stderr,"song %d track %d step %u expected %u got %u:%u msg %s\n",slot,k,steps,part,lists.cur[k],trk[k].seq_idx,ui.msg);
                assert(lists.cur[k]==part&&trk[k].seq_idx==steps%64&&s->n==4);
                assert(s->note[0]==24+k&&s->note[1]==40+part&&s->note[2]==60+prev&&s->note[3]==125+slot);
            }
            if(++steps%128==0&&steps<768){
                pass++;for(unsigned k=0;k<6;k++){track_select(k);frame();dial(EN_K3,1);}
            }
        }
    }
    assert(bk.top==top&&active==63);seq_stop();frame();
    for(unsigned k=0;k<6;k++)assert(!ent_go(k,0));
    printf("PASS full song %d, 768 steps x 6 tracks, stacked FX, no flash commits while playing\n",slot+1);
}
