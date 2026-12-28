/* SPDX-License-Identifier: GPL-3.0-only */
/* Original diagnostic composition. No additional permanent RAM or pattern format. */
static int stress_song_import(unsigned slot)
{
    static const uint8_t engines[6]={10,0,3,12,2,6};
    static const uint8_t presets[6]={23,7,11,25,2,1};
    static const uint8_t roots[6][4]={{45,48,43,46},{45,41,48,43},{48,43,46,45},{41,46,45,43},{45,48,46,43},{45,43,41,45}};
    static const char names[6][8]={"INTRO","VERSE","CHORUS","BRIDGE","SOLO","OUTRO"};
    if (slot>=3 || project_used(slot)) {ui_message("USE EMPTY SLOT");return 1;}
    if (!BK_ON || transport_busy()) {ui_message("STOP / SAVES ON");return 1;}
    if (project_changed()) {ui_message("SAVE FIRST");return 1;}
    if (keep_all()) {ui_message("CHECK BANK");return 1;}
    unsigned free=0;
    for(unsigned i=0;i<NPAT;i++)free+=!pool_used(i);
    if(free<72){ui_message("NEED 72 FREE PARTS");return 1;}
    for(unsigned k=0;k<6;k++)if(!eng_allowed(k,engines[k]) || preset_orig(ENGINES[engines[k]],presets[k])!=presets[k]){ui_message("PRESET MISSING");return 1;}
    project_new();
    if(proj_cur!=PROJ_NO_SLOT){ui_message("NEW FAILED");return 1;}
    song.g[G_BPM]=128;
    undo_depth++;
    for(unsigned k=0;k<NTRK;k++){
        track_t *t=&trk[k];
        if(k>=6){t->p[P_MUTE]=1;continue;}
        if(set_engine_of(t,engines[k]))goto fail;
        apply_preset_to(t,presets[k]);
        t->p[P_SLEN]=64;t->p[P_SDIV]=2;t->p[P_SGATE]=90;
        t->p[P_LEVEL]=k==0?100:78;t->p[P_PAN]=(int)k*9-20;t->p[P_MUTE]=0;
        t->p[P_DIST]=100;t->p[P_CHOR]=100;t->p[P_DLY]=100;t->p[P_REV]=100;
        for(unsigned j=0;j<4;j++){rack_knob[k][j]=j==3?25:55;fx3_knob[k][j]=100;clean_knob[k][j]=18;}
        t->p[P_ITYPE]=IT_JUNO;t->p[P_IMIX]=64;
        t->p[P_SLCR]=SL_GATE;t->p[P_SLDEPTH]=24;
        t->p[P_EQ_G0]=3;t->p[P_EQ_G1]=-2;t->p[P_EQ_G2]=4;t->p[P_EQ_G3]=2;ae_mode[k]=1+k%3;
        for(unsigned e=0;e<12;e++){
            unsigned sec=e/2;
            for(unsigned i=0;i<64;i++){
                step_t *s=&t->step[i];step_clear(s);
                unsigned p=i+(e%2)*64, q=p%16, bar=p/16, root=roots[sec][bar/2], third=(root==45||root==43)?3:4;
                unsigned dense=sec>=2&&sec<=4;
                if(k==0){
                    if(q%4==0 || (dense&&q==14))s->hit|=1u<<0;
                    if(q==4||q==12||(sec==4&&q==15))s->hit|=1u<<1;
                    if(q%2==0||dense)s->hit|=1u<<3;
                    if(q==7||q==15)s->hit|=1u<<4;
                    if(dense&&q%8==3)s->hit|=1u<<2;
                    if(bar==7&&q>=12)s->hit|=1u<<5;
                    if(s->hit){s->time=ST_NOTE;s->vel=95;s->acc=s->hit&3;}
                    continue;
                }
                if(k==1 && (dense||q%2==0)){s->n=1;s->note[0]=root-12+(q%8==7?12:q%4==3?7:0);}
                if(k==2 && (dense||q%2==0)){static const uint8_t arp[8]={0,7,12,3,7,15,12,7};s->n=1;s->note[0]=root+24+arp[(q+bar+sec)%8];}
                if(k==3 && (q%4==0||(dense&&q%2==0))){s->n=4;s->note[0]=root+12;s->note[1]=root+12+third;s->note[2]=root+19;s->note[3]=root+24;}
                if(k==4 && (q%4==0||(dense&&q%2==0))){s->n=4;s->note[0]=root;s->note[1]=root+third;s->note[2]=root+7;s->note[3]=root+12;}
                if(k==5 && (dense||q%2==1)){static const uint8_t lead[8]={12,14,15,19,17,15,14,7};s->n=1;s->note[0]=root+12+lead[(q+bar*3+sec)%8];}
                if(s->n){s->time=ST_NOTE;s->vel=80+(q%4==0?20:0);}
            }
            unsigned id=pool_alloc();
            if(id>=NPAT||!bk_pack(bk_rec,t)||pat_keep_now(id,bk_rec))goto fail;
            lists.ent[k][e][0]=id+1;lists.ent[k][e][1]=(e%2==0)?REPS_CHAIN:0;
            fm1_wdt_feed();
        }
        for(unsigned i=0;i<NSTEP;i++)step_clear(&t->step[i]);
        trk_pid[k]=0;
        if(ent_go(k,0))goto fail;
    }
    memcpy(sections,names,sizeof names);
    for(unsigned s=0;s<6;s++)form.order[s]=16*s+1;
    form.loop=1;lists.song=SONG_OFF;
    undo_depth--;
    if(project_save_as(slot,"STRESS 6.1"))goto error;
    ui_message("STRESS SONG SAVED");return 0;
fail:
    undo_depth--;
error:
    ui_message("IMPORT FAILED");return 2;
}
