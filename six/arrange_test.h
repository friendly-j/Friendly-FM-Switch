// SPDX-License-Identifier: GPL-3.0-only
static void arrangement_test(const char *board){
    project_new();transport_req=0;go_home();ui.home_scope=0;frame();
    memcpy(sections[0],"INTRO",5);memcpy(sections[1],"VERSE",5);
    for(int k=0;k<6;k++){
        track_select(k);frame();
        for(int j=0;j<2;j++){
            if(j)dial(EN_K3,1);
            int n=j?32:k==0?128:k==1?80:16;
            dial(EN_K4,n-16);assert(chain_summary_total(k)==n);
            uint8_t note=40+k+12*j;put_step(TSEL,0,1,&note,ST_NOTE,0);
            if(n>64){assert(!ent_go(k,1));note+=30;put_step(TSEL,0,1,&note,ST_NOTE,0);}
        }
    }
    go_page(GR_ROLL);press(B_SEQ);frame();
    assert(cur_page()->graph==GR_CHAIN_SIMPLE);
    dial(EN_K2,1);dial(EN_K3,1);
    dial(EN_K4,1);press(B_OCTUP);
    assert(arr_count()==2&&form.order[1]==2);
    dial(EN_K2,1);dial(EN_K3,-1);
    assert(form.order[1]==17);
    dial(EN_K4,2);press(B_OCTUP);assert(form.order[0]==17);
    dial(EN_K4,3);press(B_OCTUP);assert(form.order[1]==17);
    press(B_OCTUP);assert(arr_count()==3);
    dial(EN_K4,4);press(B_OCTUP);assert(arr_count()==2&&form.order[1]==17);
    dial(EN_K1,-1);frame();capture(board,"arranger");
    assert(!project_save(0));memset(&form,0,sizeof form);
    bank_boot();project_load(0);transport_req=0;frame();
    assert(form.order[0]==2&&form.order[1]==17);
    go_page(GR_CHAIN_SIMPLE);
    press(B_PLAY);assert(transport_req==1&&ar.run);
    seq_start();transport_req=0;
    for(unsigned i=0;i<=288;i++){
        unsigned dt=i?div_samples(2):CTL;
        launch_clock(dt);arr_clock();
        for(unsigned k=0;k<6;k++)seq_tick(&trk[k],dt);
        frame();
        if(i==288){assert(!song.playing);break;}
        assert(song.playing&&ar.row==(i>=256)&&ar.pass==(i>=128&&i<256));
        for(unsigned k=0;k<6;k++){
            unsigned pos=i%128;
            unsigned part=i>=256?2:k==0?pos>=64:k==1?(pos>=64&&pos<80):0;
            if(lists.cur[k]!=part)fprintf(stderr,"i=%u k=%u cur=%d expected=%d\n",i,k,lists.cur[k],part);
            assert(lists.cur[k]==part&&trk[k].step[0].note[0]==40+k+(part==2?12:part*30));
        }
    }
    dial(EN_K1,-1);dial(EN_K4,5);press(B_OCTUP);assert(form.loop);
    press(B_PLAY);assert(transport_req==1);events_block(CTL);frame();
    assert(ar.run&&ar.row==0);
    dial(EN_K1,1);press(B_OCTUP);assert(ar.next==1);
    for(unsigned i=1;i<=160;i++){
        launch_clock(div_samples(2));arr_clock();
        for(unsigned k=0;k<6;k++)seq_tick(&trk[k],div_samples(2));
        frame();assert(song.playing&&ar.row==(i>=128&&i<160));
    }
    seq_stop();frame();
    puts("PASS PLAY, queued jump, loop and stop");
    for(int i=0;i<32;i++)form.order[i]=1+i*3;
    form.order[31]=96;form.loop=1;
    assert(!project_save(0));memset(&form,0,sizeof form);bank_boot();project_load(0);
    assert(form.loop&&arr_count()==32&&form.order[31]==96);
    puts("PASS LIVE arrangement synced 16/80/128, repeats, once, 32 rows and reload");
}
