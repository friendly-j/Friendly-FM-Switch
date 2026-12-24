// SPDX-License-Identifier: GPL-3.0-only
// Exercise the production mixer separately from accelerated sequencer checks.
static void stacked(unsigned k,int hot){
    track_t *t=&trk[k];
    t->p[P_MUTE]=0;t->p[P_LEVEL]=80;
    t->p[P_DIST]=hot?127:72;t->p[P_CHOR]=hot?127:82;
    t->p[P_DLY]=hot?127:64;t->p[P_REV]=hot?127:72;
    for(int j=0;j<4;j++){rack_knob[k][j]=hot?127:36;clean_knob[k][j]=20;}
    t->p[P_EQ_G0]=3;t->p[P_EQ_G1]=-2;t->p[P_EQ_G2]=4;
    t->p[P_ITYPE]=IT_JUNO;t->p[P_IMIX]=hot?127:42;
    t->p[P_SLCR]=SL_GATE;t->p[P_SLDEPTH]=48;
    ae_mode[k]=1+k%4;
}
static unsigned marker(unsigned k,unsigned p,unsigned i){return 32+k+6*p+(i%12);}
static unsigned four;
static void fill_pair(unsigned a,unsigned b){
    host_storage=0;bank_boot();project_new();transport_req=0;
    go_home();ui.home_scope=0;frame();
    for(unsigned k=0;k<6;k++){
        track_select(k);frame();
        for(int z=1;z>=0;z--){
            unsigned p=z?b:a;
            dial(EN_K3,(int)p-(int)live_pattern(k));assert(live_pattern(k)==p);
            dial(EN_K4,112);assert(chain_summary_total(k)==128);
            for(unsigned h=0;h<2;h++){
                assert(!ent_go(k,2*p+h));
                for(unsigned i=0;i<64;i++){
                    uint8_t pitch=marker(k,p,h*64+i);
                    uint8_t note[4]={pitch,pitch+3,pitch+7,pitch+12};
                    put_step(TSEL,i,four?4:1,note,ST_NOTE,0);
                }
                assert(!trk_keep(k));
            }
            assert(!ent_go(k,2*p));
        }
        stacked(k,0);
    }
    assert(occupied()==24);song.master_q12=4096;
}
static void select_lane(unsigned k,unsigned p){
    track_select(k);frame();
    dial(EN_K3,(int)p-(int)live_pattern(k));
}
static void verify_lane(unsigned k,unsigned p,unsigned i){
    track_t *t=&trk[k];
    if(live_pattern(k)!=p||lists.cur[k]%2!=i/64||t->seq_idx!=i%64){
        fprintf(stderr,"T%u expected %u:%u got %u:%u msg %s\n",k+1,p,i,live_pattern(k),64*(lists.cur[k]&1)+t->seq_idx,ui.msg);
        abort();
    }
    assert(t->step[i%64].note[0]==marker(k,p,i));
    if(four)assert(t->step[i%64].n==4&&t->step[i%64].note[3]==marker(k,p,i)+12);
    assert(chain_summary_total(k)==128&&song.playing&&occupied()==24);
    assert(t->p[P_DIST]&&t->p[P_CHOR]&&t->p[P_DLY]&&t->p[P_REV]&&t->p[P_ITYPE]&&t->p[P_SLCR]&&ae_mode[k]&&clean_on(k));
    for(int j=0;j<4;j++)assert(rack_knob[k][j]);
}
static void stress_test(void){
    for(unsigned a=0;a<5;a++)for(unsigned b=a+1;b<6;b++){
        fill_pair(a,b);song.g[G_BPM]=(a+b)%2?10:240;seq_start();frame();
        unsigned dest[6]={a,a,a,a,a,a};
        for(unsigned i=0;i<384;i++){
            for(unsigned k=0;k<6;k++){
                if(i==8+k||i==26+k||i==63||i==64||i==65||i==88||i==127||i==128){
                    dest[k]=dest[k]==a?b:a;select_lane(k,dest[k]);
                }
            }
            live_tick();
            for(unsigned k=0;k<6;k++)verify_lane(k,dest[k],i%128);
        }
        seq_stop();frame();
    }
    puts("PASS 15 pairs, 30 directions, 720 individual lane changes including simultaneous launches");
    for(unsigned run=0;run<3;run++){
        four=run==2;fill_pair(0,1);song.g[G_BPM]=four?240:run?149:120;
        for(unsigned k=0;k<6;k++)stacked(k,run);
        seq_start();frame();unsigned active=0,blocks=0,nonzero=0,steps=0,p=0,prev=999;
        int32_t buf[CTL*2];
        while(steps<390){
            if(four){
                unsigned variant=(steps/16)%20;
                for(int k=0;k<6;k++){
                    trk[k].p[P_ITYPE]=1+variant%10;trk[k].p[P_IA]=variant%10==9?1:64;
                    trk[k].p[P_SLCR]=1+variant/10;
                    rack_knob[k][2]=variant%2?-80:80;
                }
            }
            mix_block(buf,CTL);blocks++;assert(blocks<100000&&song.playing);
            if(blocks%16==0)frame();
            for(unsigned j=0;j<CTL*2;j++)if(buf[j]){nonzero++;break;}
            for(unsigned k=0;k<6;k++)if(trk[k].peak&&rack[k].running)active|=1u<<k;
            if(trk[0].seq_idx!=prev){
                frame();prev=trk[0].seq_idx;
                for(unsigned k=0;k<6;k++)verify_lane(k,p,steps%128);
                steps++;
                if(steps==12||steps==64||steps==127||steps==128||steps==195||steps==352){
                    p^=1;for(unsigned k=0;k<6;k++)select_lane(k,p);
                }
            }
        }
        printf("BPM %d: %u steps, %u of %u mixer blocks nonzero, FX mask %x\n",song.g[G_BPM],steps,nonzero,blocks,active);
        assert(active==63&&nonzero);seq_stop();frame();
    }
}
