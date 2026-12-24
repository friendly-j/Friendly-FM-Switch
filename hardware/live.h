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
