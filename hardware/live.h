// SPDX-License-Identifier: GPL-3.0-only
static void live_tick(void){
    unsigned dt=div_samples(2);
    launch_clock(dt);if(ar.run)arr_clock();
    for(unsigned k=0;k<6;k++)seq_tick(&trk[k],dt);
    frame();assert(song.playing);
}
static void live_test(void){
    host_storage=0;bank_boot();project_new();transport_req=0;
    go_home();ui.home_scope=0;frame();
    for(unsigned k=0;k<6;k++){
        uint8_t note=55+k;put_step(&trk[k],0,1,&note,ST_NOTE,0);
    }
    seq_start();frame();
    for(int k=0;k<6;k++){
        track_select(k);frame();
        int lens[]={80,128,64,65,1,119};
        for(unsigned j=0;j<6;j++){
            dial(EN_K4,lens[j]-(int)chain_summary_total(k));live_tick();
            if(chain_summary_total(k)!=lens[j])fprintf(stderr,"K4 track %d expected %d got %u msg %s\n",k+1,lens[j],chain_summary_total(k),ui.msg);
            assert(chain_summary_total(k)==lens[j]);
            static uint16_t strip[42*240];
            memcpy(strip,host_screen+198*240,sizeof strip);
            memset(host_screen+198*240,0xab,sizeof strip);
            ui.force=1;frame();
            assert(!memcmp(strip,host_screen+198*240,sizeof strip));
        }
    }
    for(int k=0;k<6;k++){
        track_select(k);frame();
        for(int i=1;i<=10;i++){
            int p=i>5?10-i:i;
            dial(EN_K3,i>5?-1:1);live_tick();
            if(live_pattern(k)!=p)fprintf(stderr,"K3 track %d expected %d got %u msg %s\n",k+1,p,live_pattern(k),ui.msg);
            assert(live_pattern(k)==p);
            assert(chain_summary_total(k)==(p?16:119));
            if(!p)assert(TSEL->step[0].note[0]==55+k);
        }
    }
    dial(EN_K3,1);dial(EN_K3,1);dial(EN_K4,64);live_tick();
    assert(live_pattern(5)==2&&chain_summary_total(5)==80);
    dial(EN_K3,-2);live_tick();
    assert(live_pattern(5)==0&&chain_summary_total(5)==119);
    puts("PASS quick K3/K4 and 36 LIVE control strip pixel comparisons");
    for(int i=0;i<240;i++)live_tick();
    seq_stop();frame();
    for(int k=0;k<6;k++)assert(chain_summary_total(k)==119);
    puts("PASS live K3 A-F-A and K4 on all six sounding tracks, 119-step loops and stop");
}
static void arrange_live_test(void){
    host_storage=0;bank_boot();project_new();transport_req=0;go_home();ui.home_scope=0;frame();
    for(unsigned k=0;k<6;k++){
        track_select(k);frame();dial(EN_K4,112);dial(EN_K3,1);dial(EN_K3,-1);
    }
    form.order[0]=1;form.order[1]=17;form.loop=1;
    go_page(GR_CHAIN_SIMPLE);press(B_PLAY);events_block(CTL);frame();
    assert(ar.run&&ar.row==0);
    go_home();ui.home_scope=0;track_select(3);frame();
    dial(EN_K4,-48);live_tick();assert(chain_summary_total(3)==80);
    dial(EN_K3,1);dial(EN_K3,1);live_tick();assert(live_pattern(3)==2);
    dial(EN_K4,103);live_tick();assert(chain_summary_total(3)==119);
    for(int i=4;i<=128;i++){
        live_tick();assert(ar.run&&ar.row==(i==128));
        if(i==66)assert(lists.cur[3]==5);
    }
    for(unsigned k=0;k<6;k++)assert(live_pattern(k)==1);
    puts("PASS Home override during ARRANGE, 119 steps and next row on time");
}
static unsigned occupied(void){
    unsigned n=0;
    for(unsigned i=0;i<sizeof startup.ram.owner;i++)n+=!!startup.ram.owner[i];
    return n;
}
static void dense_test(void){
    host_storage=0;bank_boot();project_new();transport_req=0;
    go_home();ui.home_scope=0;frame();
    for(unsigned p=0;p<2;p++){
        for(unsigned k=0;k<6;k++){
            track_select(k);frame();
            if(p)dial(EN_K3,1);
            dial(EN_K4,112);
            assert(chain_summary_total(k)==128);
            for(unsigned half=0;half<2;half++){
                assert(!ent_go(k,2*p+half));
                for(unsigned i=0;i<64;i++){
                    uint8_t pitch=32+12*p+2*k+half;
                    put_step(TSEL,i,1,&pitch,ST_NOTE,0);
                }
                if(trk_keep(k)){
                    fprintf(stderr,"capacity reached at %u halves, pattern %u track %u half %u before FX\n",occupied(),p+1,k+1,half+1);
                    abort();
                }
            }
            assert(!ent_go(k,2*p));
        }
        assert(occupied()==12*(p+1));
        seq_start();frame();
        for(int k=5;k>=4;k--){
            track_select(k);frame();
            trk[k].p[P_DIST]=72;trk[k].p[P_CHOR]=82;trk[k].p[P_DLY]=64;trk[k].p[P_REV]=72;
            for(int j=0;j<4;j++){rack_knob[k][j]=36;clean_knob[k][j]=20;}
            ae_mode[k]=1;
            int32_t buf[CTL*2];
            for(int j=0;j<12;j++)mix_block(buf,CTL);
            assert(!trk_keep(k)&&occupied()==12*(p+1));
        }
        for(int k=0;k<6;k++){
            track_select(k);frame();dial(EN_K3,1);live_tick();assert(live_pattern(k)==p+1);
            dial(EN_K3,-1);live_tick();assert(live_pattern(k)==p);
        }
        for(int i=0;i<260;i++)live_tick();
        seq_stop();frame();
        for(int k=0;k<6;k++){
            for(int h=0;h<2;h++){
                assert(!ent_go(k,p*2+h));
                for(int j=0;j<64;j++)assert(trk[k].step[j].note[0]==32+12*p+2*k+h);
            }
            assert(!ent_go(k,p*2));
        }
    }
    assert(occupied()==24);
    track_select(0);frame();dial(EN_K3,1);uint8_t extra=99;
    put_step(TSEL,0,1,&extra,ST_NOTE,0);assert(trk_keep(0)&&TSEL->step[0].note[0]==99);
    for(int k=0;k<6;k++)for(int j=0;j<4;j++){
        assert(!pat_read(ent_pat(k,j),bk_rec));
        for(unsigned i=0;i<64;i++){step_t st;assert(step_get9(&st,bk_rec+BK_STEPS+i*9)&&st.note[0]==32+12*(j/2)+2*k+j%2);}
    }
    step_clear(&TSEL->step[0]);assert(!trk_keep(0));
    dial(EN_K3,-1);assert(live_pattern(0)==1);
    section_edit(0);assert(occupied()==22);
    dial(EN_K3,1);put_step(TSEL,0,1,&extra,ST_NOTE,0);assert(!trk_keep(0)&&occupied()==23);
    assert(!project_used(0));project_new();frame();assert(!occupied());
    puts("PASS full-bank clear, reuse and fresh session");
    puts("PASS two 6x128 patterns, stacked FX 6 then 5, live switches and capacity refusal");
}
