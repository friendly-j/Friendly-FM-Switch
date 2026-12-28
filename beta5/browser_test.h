// SPDX-License-Identifier: GPL-3.0-only
static void beta4_browser_test(void){
    uint32_t total,cur,e,k,prev=0;
    go_home();track_select(0);ui.preset_lists[0]=1;browse_eng[0]=0;
    preset_pos(&total);assert(total==267);assert(browse_n==267);
    assert(eng_retired(ENGI_GRAIN));assert(eng_ok(ENGI_LOFI)&&eng_ok(ENGI_NOISE));
    assert(eng_ok(ENGI_SLICE)&&eng_ok(5));
    for(unsigned i=0;i<total;i++){
        e=preset_at(i,&k);assert(e<NENGINES&&e!=ENGI_GRAIN&&k<ENGINES[e]->npresets);
        uint32_t id=(e<<8)|k;if(i)assert(browse_cmp(prev,id)<0);prev=id;
    }
    for(unsigned r=0;r<=NENG_SHOWN;r++)for(unsigned cat=0;cat<=PT_N;cat++){
        ui.preset_lists[0]=(uint8_t)(1+cat);browse_eng[0]=(uint8_t)r;
        preset_pos(&total);uint32_t expected=0;
        for(unsigned i=0;i<browse_n;i++){
            uint32_t id=browse_ids[i],ee=id>>8,pp=id&255u;
            if(r&&ee!=eng_vis(r-1))continue;
            if(cat==1&&!favorite_has(ee,pp))continue;
            if(cat>1&&preset_get(ENGINES[ee],pp)->tag!=cat-1)continue;
            assert(expected<total);e=preset_at(expected++,&k);assert(e==ee&&k==pp);
        }
        assert(expected==total);
    }
    ui.preset_lists[0]=1;browse_eng[0]=1+eng_rank(ENGI_LOFI);
    preset_pos(&total);assert(total==11);preset_go(0);cur=preset_pos(&total);assert(cur==0&&TSEL->eng_req==ENGI_LOFI);
    preset_step(1);assert(preset_pos(&total)==1);
    preset_mark(1);ui.preset_lists[0]=2;assert(preset_pos(&total)==0&&total==1);
    browse_eng[0]=1+eng_rank(ENGI_NOISE);preset_pos(&total);assert(!total);
    ui.preset_lists[0]=1;preset_pos(&total);assert(total==6);
    song.master_q12=4096;
    for(unsigned j=0;j<2;j++){
        unsigned ee=j?ENGI_NOISE:ENGI_LOFI;
        browse_eng[0]=1+eng_rank(ee);preset_pos(&total);assert(total==(j?6:11));
        for(unsigned i=0;i<total;i++){
            preset_go(i);assert(TSEL->eng_req==ee);TSEL->p[P_MUTE]=0;TSEL->p[P_LEVEL]=100;
            int32_t out[CTL*2];for(unsigned b=0;b<50;b++)mix_block(out,CTL);
            trk_note_on(TSEL,60,105);unsigned sound=0;
            for(unsigned b=0;b<200;b++){mix_block(out,CTL);for(unsigned z=0;z<CTL*2;z++)sound|=out[z]!=0;}
            if(!sound)fprintf(stderr,"silent %s %s engine=%u req=%u\n",ENGINES[ee]->name,preset_get(ENGINES[ee],TSEL->preset)->name,TSEL->engine,TSEL->eng_req);
            assert(sound);trk_note_off(TSEL,60);for(unsigned b=0;b<24;b++)mix_block(out,CTL);
        }
    }
    // User slots must participate in the alphabetic browser and ENG filtering.
    up_store(0,"000 USER");assert(up_used(0));browse_eng[0]=0;preset_pos(&total);assert(total==268);
    e=preset_at(0,&k);assert(e==NENGINES&&k==0);
    up_rename(0,"ZZZ USER");preset_pos(&total);e=preset_at(total-1,&k);assert(e==NENGINES&&k==0);
    up_put(0,0);preset_pos(&total);assert(total==267);
    for(unsigned p=0;p<6;p++){
        groove_advanced=0;palette_set(p);uint16_t bg=ux.bg,txt=ux.text,theme=ux.theme,accent=ux.accent;
        groove_advanced=1;palette_set(p);assert(bg==ux.bg&&txt==ux.text&&theme==ux.theme&&accent==ux.accent);
    }
    unsigned basic=0,fxpage=0;
    for(unsigned i=0;i<NELEM(PAGES);i++){
        if(live_eq(PAGES+i)){basic++;groove_advanced=0;assert(!page_visible(i));groove_advanced=1;assert(page_visible(i));}
        if(groove_fx3(PAGES+i)){fxpage++;groove_advanced=0;assert(page_visible(i));groove_advanced=1;assert(page_visible(i));}
    }
    assert(basic==1&&fxpage==1);
    for(unsigned k=0;k<NTRK;k++){
        for(unsigned j=0;j<4;j++)fx3_knob[k][j]=127;
        ae_mode[k]=1+k%3;int gain=ae_gain(trk+k,0);
        int32_t b[CTL];for(unsigned z=0;z<CTL;z++)b[z]=z*450;
        for(unsigned i=0;i<160;i++)fx3_run(k,b,0,0,CTL);
        assert(fx3[k].ready&&ae_gain(trk+k,0)==gain);
        memset(fx3_knob[k],0,4);fx3_run(k,b,0,0,CTL);
        assert(!fx3[k].ready&&!fx3[k].gain);
    }
    puts("PASS FX3 all tracks, fixed EQ and LIVE/PRO page visibility");
    puts("PASS Beta 5: 267 sorted factory presets, all CAT/ENG combinations, favorites, 17 chip presets render, user sort/rename/delete, same palette in LIVE/PRO");
}
