/* SPDX-License-Identifier: GPL-3.0-only */
/* Original clean synth-pop composition. No additional permanent RAM or pattern format. */
static int stress_song_import(unsigned slot)
{
    static const uint8_t engines[6]={10,0,3,12,2,6};
    static const uint8_t presets[6]={23,7,7,25,2,1};
    /* A minor, Fmaj7, C, G, Dm7, Em. Eight bars per section. */
    static const uint8_t progression[6][4]={{0,1,2,3},{0,1,2,3},{1,2,3,0},{4,1,5,3},{0,2,1,3},{0,1,3,0}};
    static const uint8_t roots[6]={45,41,48,43,50,52};
    static const uint8_t harmony[6][4]={{57,60,64,67},{57,60,64,65},{55,60,64,67},{55,59,62,67},{57,60,62,65},{55,59,64,67}};
    /* Original motif: melodic chord tones, with antecedent/answer phrasing. */
    static const uint8_t motif[6][4]={{69,72,76,79},{69,72,77,76},{67,72,76,79},{67,71,74,79},{69,72,74,77},{67,71,76,79}};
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
    song.g[G_BPM]=120;
    undo_depth++;
    for(unsigned k=0;k<NTRK;k++){
        track_t *t=&trk[k];
        if(k>=6){t->p[P_MUTE]=1;continue;}
        if(set_engine_of(t,engines[k]))goto fail;
        apply_preset_to(t,presets[k]);
        t->p[P_SLEN]=64; /* two native parts = 128 steps; other timing and mix defaults unchanged */
        for(unsigned j=0;j<4;j++)t->p[P_DIST+j]=0; /* some factory patches ship with nonzero sends */
        t->p[P_ITYPE]=0;t->p[P_SLCR]=0;
        for(unsigned j=0;j<4;j++)t->p[P_EQ_G0+j]=0;
        /* project_new() cleared all rack, FX3, noise reduction, and auto-EQ settings. */
        for(unsigned e=0;e<12;e++){
            unsigned sec=e/2;
            for(unsigned i=0;i<64;i++){
                step_t *s=&t->step[i];step_clear(s);
                unsigned p=i+(e%2)*64,q=p%16,bar=p/16;
                unsigned chord=progression[sec][bar/2],root=roots[chord];
                unsigned chorus=sec==2||sec==4;
                unsigned ending=sec==5&&bar==7;
                if(k==0){
                    if(q%4==0 && (!ending||q<8))s->hit|=1u<<0;
                    if(q==4||q==12)s->hit|=1u<<1;
                    if(q%2==0 || (chorus&&q%4==3))s->hit|=1u<<3;
                    if(chorus&&(q==7||q==15))s->hit|=1u<<4;
                    if(chorus&&q==12)s->hit|=1u<<2;
                    if(bar%4==3&&q>=12&&q%2==1)s->hit|=1u<<5;
                    if(ending&&q>8)s->hit=0;
                    if(s->hit){s->time=ST_NOTE;s->vel=(q%4==0?96:72);s->acc=s->hit&1;}
                    continue;
                }
                if(k==1 && (q==0||q==3||q==6||q==8||q==11||q==14)){
                    s->n=1;s->note[0]=root-12+(q==6||q==14?7:q==11?12:0);s->vel=q==0?88:76;
                }
                if(k==2 && (q==2||q==6||q==10||q==14||(chorus&&(q==4||q==12)))){
                    s->n=1;s->note[0]=motif[chord][(q/4+bar+sec)%4]+(q==14&&chorus?12:0);s->vel=56+(q==2?8:0);
                }
                if(k==3 && (q==0||q==6||q==12||(chorus&&q==8))){
                    s->n=3;for(unsigned j=0;j<3;j++)s->note[j]=harmony[chord][j+1];s->vel=q==0?68:57;
                }
                if(k==4){
                    if(q==0){s->n=2;s->note[0]=harmony[chord][0];s->note[1]=harmony[chord][2];s->vel=54;}
                    else if(q<=11)s->time=ST_TIE; /* sustained harmony without retriggering each step */
                }
                if(k==5){
                    /* A singable two-bar question/answer; chorus and solo have quicker replies. */
                    unsigned degree=4;
                    if(q==0)degree=bar%2?2:0;
                    if(q==3&&chorus)degree=1;
                    if(q==4)degree=bar%2?1:2;
                    if(q==7&&chorus)degree=3;
                    if(q==8)degree=bar%2?0:1;
                    if(q==12)degree=bar%2?0:2;
                    if(q==14&&sec==4)degree=1;
                    if(ending&&q>=8)degree=4;
                    if(degree<4){s->n=1;s->note[0]=motif[chord][degree];s->vel=(chorus?76:65);}
                    else if(q==1||q==5||q==9||q==13||(ending&&q<=7))s->time=ST_TIE;
                }
                if(s->n)s->time=ST_NOTE;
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
    if(project_save_as(slot,"CLEAN DEMO"))goto error;
    ui_message("CLEAN SONG SAVED");return 0;
fail:
    undo_depth--;
error:
    ui_message("IMPORT FAILED");return 2;
}
