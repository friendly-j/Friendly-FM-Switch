// SPDX-License-Identifier: GPL-3.0-only
#include <assert.h>
#define audio_peak_us 0
#include "host.inc"
#include "chain_simple.c"
static void dial(unsigned role,int s){
    host_enc[panel.enc[role]]+=s*panel.dir[role];
    frame();
}
static void capture(const char *board,const char *view){
    if(!getenv("GROOVE_CAPTURE"))return;
    char file[80];
    snprintf(file,sizeof file,"%s-%s.rgb565",board,view);
    FILE *f=fopen(file,"wb");assert(f);
    assert(fwrite(host_screen,1,sizeof host_screen,f)==sizeof host_screen);
    fclose(f);
}
static void mode_hold(void){
    uint32_t bit=1u<<panel.btn[B_LFO];
    int before=groove_advanced;
    fm1_in.buttons|=bit;host_pressed|=bit;frame();
    frames(2976);assert(groove_advanced==before);
    frames(64);assert(groove_advanced!=before);
    frames(3200);assert(groove_advanced!=before);
    fm1_in.buttons&=~bit;frame();assert(groove_advanced!=before);
}
static void mode_test(const char *board){
    assert(!groove_advanced && groove_tabs()==3);
    press(B_LFO);assert(!ui.home && cur_page()->graph==GR_LFO);
    press(B_HOME);assert(ui.home);
    uint32_t key=1u<<panel.btn[B_LFO];
    fm1_in.buttons=key;host_pressed=key;frame();dial(EN_K1,1);
    frames(3152);fm1_in.buttons=0;frame();frames(2000);
    assert(!groove_advanced && ui.home);
    key=1u<<panel.btn[B_HOME];fm1_in.buttons=key;host_pressed=key;frame();
    frames(3300);fm1_in.buttons=0;frame();assert(ui.menu && !groove_advanced);
    press(B_HOME);assert(!ui.menu && ui.home);
    press(B_GLO);assert(cur_page()->graph==GR_TRK);
    press(B_GLO);assert(cur_page()->graph==GR_GLOBAL);
    press(B_HOME);
    for(unsigned i=0;i<NPAGES;i++)
        if(PAGES[i].graph==GR_SONG || PAGES[i].graph==GR_MOD || PAGES[i].graph==GR_TRACK_EQ)assert(!page_visible(i));
    song.playing=1;
    int16_t old=TSEL->p[P_EQ_G0];TSEL->p[P_EQ_G0]=3;
    mode_hold();assert(ui.home && groove_tabs()==MTAB_COUNT && song.playing);
    capture(board,"advanced");
    ui.menu=1;ui.force=1;frame();capture(board,"menu");ui.menu=0;ui.force=1;
    go_page(GR_SONG);assert(!ui.home && cur_page()->graph==GR_SONG);
    ui.menu_sel=MI_RESET;mode_hold();
    assert(ui.home && !ui.menu && song.playing && TSEL->p[P_EQ_G0]==3 && menu_tab()==MTAB_DISPLAY);
    TSEL->p[P_EQ_G0]=old;song.playing=0;
    frames(1600);puts("PASS long LFO, tap, momentary edits, HOME and mode continuity");
}

static void groove_shift_dial(int role,int steps){
    unsigned b=1u<<panel.btn[B_HOME];
    fm1_in.buttons|=b;host_pressed|=b;frame();dial(role,steps);
    fm1_in.buttons&=~b;frame();assert(!ui.menu);
}
static void stage_test(const char *board){
    ui_power_on();frame();ui_prefs&=~PREF_BPM_LOCK;
    song.g[G_BPM]=2;dial(EN_SELECT,-1);dial(EN_SELECT,-1);
    assert(song.g[G_BPM]==1 && beat_samples()==60*FS && div_samples(2)==15*FS);
    TSEL->p[P_SDIV]=2;TSEL->p[P_SLEN]=16;TSEL->p[P_SSWING]=0;song.g[G_SWING]=0;
    seq_start();seq_tick(TSEL,CTL);assert(!TSEL->seq_idx);
    for(unsigned i=0;i<60u*FS;i+=CTL){
        seq_tick(TSEL,CTL);
        assert(TSEL->seq_idx==(i+CTL)/(FS*15));
    }
    seq_stop();frame();
    for(int bpm=1;bpm<=240;bpm++){
        song.g[G_BPM]=bpm;TSEL->p[P_SSWING]=100;
        for(int d=0;d<10;d++){
            uint32_t p=div_samples(d),l=step_samples(TSEL,p,0);
            assert(l==p+(uint64_t)p*100/250 && l+step_samples(TSEL,p,1)==2*p);
            assert(groove_gate(l,127)==(uint64_t)l*127/128);
        }
    }
    TSEL->p[P_SSWING]=0;song.g[G_BPM]=120;
    puts("PASS 1 BPM clock and 240 tempos x 10 divisions");
    press(B_SCL);assert(cur_page()->graph==GR_CHORD);dial(EN_SELECT,1);assert(cur_page()->graph==GR_SCALE);
    press(B_HOME);press(B_ARP);assert(cur_page()->graph==GR_ARP);
    dial(EN_SELECT,1);assert(cur_page()->graph==GR_ARP2);
    press(B_HOME);press(B_FX);assert(cur_page()->graph==GR_FX);
    dial(EN_SELECT,1);assert(groove_quick(cur_page()));
    for(int i=0;i<4;i++){
        dial(EN_K1+i,12);assert(TSEL->p[P_ITYPE]==groove_fx[i]);
        if(!i)capture(board,"fx2");
        groove_shift_dial(EN_K1+i,1);assert(!TSEL->p[P_ITYPE]);
    }
    press(B_HOME);groove_shift_dial(EN_PRESET,1);assert(cur_page()->graph==GR_BROWSE && list_mode()==1);
    dial(EN_K3,1);assert(preset_favorite());dial(EN_K4,1);assert(groove_favs && list_mode()==1);
    dial(EN_K1,1);assert(list_mode()==1);
    int base=TSEL->p[P_ATK];TSEL->p[P_ATK]=117;groove_shift_dial(EN_K1,1);
    assert(TSEL->p[P_ATK]==base);
    dial(EN_K4,-1);assert(!groove_favs);press(B_HOME);
    puts("PASS chord, scale, arp 2, quick FX, resets, category and favourites");
    track_select(2);host_preset(TSEL,0,1);press(B_HOME);
    for(int i=0;i<3;i++)trk_note_on(TSEL,60+(int[]){0,4,7}[i],99);
    int32_t buf[CTL*2];for(int i=0;i<480;i++){mix_block(buf,CTL);for(int j=0;j<CTL;j++)scope_buf[scope_w++ & (SCOPE_N-1)]=(buf[j*2]+buf[j*2+1])>>1;}
    frames(1400);capture(board,"notes");press(B_HOME);
    track_select(0);TSEL->p[P_SLEN]=16;
    seq_start();seq_tick(TSEL,CTL);dial(EN_K3,1);
    seq_tick(TSEL,div_samples(2));assert(TSEL->p[P_SLEN]==17);
    for(int j=17;j<65;j++)dial(EN_K3,1);
    frame();assert(chain_summary_total(0)==65);
    for(int j=0;j<63;j++){seq_tick(TSEL,div_samples(2));frame();}
    assert(lists.cur[0]==1 && TSEL->p[P_SLEN]==1);
    dial(EN_K3,-1);seq_tick(TSEL,div_samples(2));frame();
    assert(!lists.cur[0] && TSEL->p[P_SLEN]==64);
    dial(EN_K3,-1);seq_tick(TSEL,div_samples(2));frame();
    seq_stop();frame();assert(chain_summary_total(0)==63);
    puts("PASS playing resize from 16 through 65 and back to 63");
}
int main(int argc,char **argv){
    setvbuf(stdout,NULL,_IONBF,0);
    if(argc==3){stage_test(argv[1]);return 0;}
    ui_power_on();draw_splash();capture(argv[1],"boot");ui.force=1;frame();
    assert(NTRK==8 && ui.home);
    assert(palette_from_stored(UI_THEME_TAG+2)==1);
    menu_put(MI_COLOR,0);
    assert(menu_get(MI_COLOR)==0 && T_TEXT==0xffff && !ux.light);
    assert(palette_stored_ok(palette_to_stored(2)) && palette_from_stored(palette_to_stored(2))==2);
    mode_test(argv[1]);
    track_select(4);
    for(unsigned i=0;i<NTRK;i++)for(unsigned j=i%4;j<16;j+=i+2)trk[i].step[j].hit=1;
    ui.force=1;frames(1200);capture(argv[1],"contrast");
    ui.menu=1;ui.menu_sel=MI_COLOR;ui.force=1;frame();capture(argv[1],"palette");
    ui.menu=0;
    for(unsigned i=0;i<NTRK;i++)for(unsigned j=0;j<16;j++)trk[i].step[j].hit=0;
    menu_put(MI_COLOR,0);track_select(0);ui.force=1;frame();
    for(unsigned j=0;j<SCOPE_N;j++)scope_buf[j]=(int16_t)(j*49-12000);
    press(B_HOME);assert(ui.home_scope);
    frames(80);
    go_page(GR_ADSR);frame();cv_begin(240,124,T_BG);cr_adsr(TSEL);
    int16_t envelope[217];
    memcpy(envelope,eg_lv,sizeof envelope);
    go_home();ui.home_scope=1;ui.force=1;frames(80);
    assert(memcmp(envelope,eg_lv,sizeof envelope)!=0);
    go_page(GR_ADSR);frame();cv_begin(240,124,T_BG);cr_adsr(TSEL);
    assert(!memcmp(envelope,eg_lv,sizeof envelope));
    go_home();ui.home_scope=0;frame();
    ui_prefs &= ~PREF_BPM_LOCK;
    song.g[G_BPM]=120;
    for(int i=0;i<8;i++)dial(EN_SELECT,1);
    assert(song.g[G_BPM]==128);
    ui_prefs |= PREF_BPM_LOCK;
    dial(EN_SELECT,-1);assert(song.g[G_BPM]==128);
    ui_prefs &= ~PREF_BPM_LOCK;
    frames(2000);
    dial(EN_PRESET,1);
    assert(!ui.home && cur_page()->graph==GR_BROWSE);
    dial(EN_K1,PT_DRUM+1);
    printf("%s list %u\n",argv[1],list_mode());
    assert(list_mode()==PT_DRUM+1);
    dial(EN_PRESET,1);
    frames(1200);
    capture(argv[1],"drums");
    assert(TSEL->p[P_SLEN]==16);
    unsigned total, pos=preset_pos(&total);
    assert(pos==0 && total>=23);
    dial(EN_K2,1);assert(preset_pos(&total)==8);
    dial(EN_K2,-1);assert(preset_pos(&total)==0);
    unsigned d=0,x=0;
    for(unsigned i=0;i<total;i++){
        unsigned k,e=preset_at(i,&k);
        if(i)dial(EN_PRESET,1);
        assert(preset_pos(&total)==i);
        if(e==ENGI_DRUM && !k){
            frames(1200);
            capture(argv[1],"kits");
        }
        assert(TSEL->eng_req==e && TSEL->preset==k);
        if(e==ENGI_DRUM && k<13)d|=1u<<k;
        if(e==ENGI_DRUMX && k<10)x|=1u<<k;
    }
    printf("%u drum entries, masks %x %x\n",total,d,x);
    assert(d==8191 && x==1023);
    press(B_HOME);assert(ui.home);
    mode_hold();assert(groove_advanced);
    go_page(GR_CHAIN_SIMPLE);
    song.playing=1; press(B_OCTDN); song.playing=0;
    assert(chain_summary_total(0)==16);
    assert(chain_summary_total(0)==16);
    TSEL->step[0].n=1;TSEL->step[0].note[0]=60;TSEL->step[0].vel=108;TSEL->step[0].time=ST_NOTE;
    for(unsigned i=0;i<5;i++){
        unsigned expected[]={32,64,128,16,32};
        press(B_OCTDN);
        printf("length %u\n",chain_summary_total(0));
        assert(chain_summary_total(0)==expected[i]);
        if(i==2){
            assert(chain_simple_go(0,1));
            TSEL->step[63].n=1;TSEL->step[63].note[0]=75;TSEL->step[63].vel=90;TSEL->step[63].time=ST_NOTE;
        }
    }
    song.playing=1;press(B_OCTDN);assert(chain_summary_total(0)==32);
    song.playing=0;
    press(B_OCTDN);press(B_OCTDN);
    assert(chain_summary_total(0)==128);
    assert(chain_simple_go(0,0));assert(TSEL->step[0].n==1 && TSEL->step[0].note[0]==60);
    assert(chain_simple_go(0,1));assert(TSEL->step[63].n==1 && TSEL->step[63].note[0]==75);
    puts("PASS first and last notes across resize");
    chain_simple_knob(2,64);
    assert(chain_summary_total(0)==192);
    press(B_OCTDN);
    assert(chain_summary_total(0)==192);
    chain_simple_knob(3,64);
    assert(chain_summary_total(0)==256);
    press(B_OCTDN);
    assert(chain_summary_total(0)==256);

    go_home();ui.home_scope=0;track_select(4);frame();
    for(int i=TSEL->p[P_SLEN];i>1;i--)dial(EN_K3,-1);
    for(int i=1;i<=128;i++){
        if(i>1)dial(EN_K3,1);
        if(chain_summary_total(4)!=i)printf("expected %d got %u\n",i,chain_summary_total(4));
        assert(chain_summary_total(4)==i);
    }
    frames(1200);capture(argv[1],"home");
    ui.force=1;chain_simple_draw();capture(argv[1],"chain");ui.force=1;
    seq_start();dial(EN_K3,-1);assert(chain_summary_total(4)==127);dial(EN_K3,1);seq_stop();frame();assert(chain_summary_total(4)==128);
    for(int i=127;i>=1;i--){dial(EN_K3,-1);assert(chain_summary_total(4)==i);}
    for(unsigned e=0;e<2;e++){
        go_home();track_select(3);host_preset(TSEL,e?ENGI_DRUMX:ENGI_DRUM,0);frame();
        press(B_EDIT);assert(!ui.home && cur_page()->graph==GR_LANES);
        *page_lane_p()=0;dial(EN_SELECT,1);assert(page_lane()==1);
        int v=TSEL->p[P_LN0+1],p=TSEL->p[P_LTUNE0+1],d=TSEL->p[P_LDECAY0+1],a=groove_punch[3][1];
        dial(EN_K1,-1);dial(EN_K2,1);dial(EN_K3,1);dial(EN_K4,-1);
        printf("controls %d %d %d %d\n",TSEL->p[P_LN0+1]-v,groove_punch[3][1]-a,TSEL->p[P_LTUNE0+1]-p,TSEL->p[P_LDECAY0+1]-d);
        assert(TSEL->p[P_LN0+1]<v && groove_punch[3][1]>a && TSEL->p[P_LTUNE0+1]>p && TSEL->p[P_LDECAY0+1]<d);
        frames(1200);capture(argv[1],e?"drumx":"editor");
        press(B_SEQ);assert(grid_on() && ui.lane==1);ui.lane=2;
        press(B_SEQ);assert(cur_page()->graph==GR_LANES && page_lane()==2);
        static project_t q;static project_store_t record;
        project_capture(&q);
        assert(proj_pack4(&record,&q,&PROJ_SKF8));
        assert(proj_unpack4(&q,record.raw,&PROJ_SKF8));
        assert(q.punch[3][1]==groove_punch[3][1]);
        int ids[]={P_LN0+1,P_LTUNE0+1,P_LDECAY0+1};
        for(int i=0;i<3;i++)assert(q.t[3].p[ids[i]]==TSEL->p[ids[i]]);
        assert(!project_save(1));
        groove_punch[3][1]=0;
        for(int i=0;i<3;i++)TSEL->p[ids[i]]=0;
        project_load(1);
        assert(groove_punch[3][1]==q.punch[3][1]);
        for(int i=0;i<3;i++)assert(q.t[3].p[ids[i]]==trk[3].p[ids[i]]);
    }
    unsigned studio=0;
    for(unsigned i=0;i<NELEM(DRUM_PRESETS);i++)if(str_eq(DRUM_PRESETS[i].name,"STUDIO DRY"))studio=i;
    assert(studio);host_preset(TSEL,ENGI_DRUM,studio);
    assert(drum_sampled(TSEL->p) && !drum_user(TSEL->p));
    song.master_q12=4096;
    for(int lane=0;lane<8;lane++){
        const smp_zone_t *z=smp_zone(SMP_STUDIO_Z0+lane);
        assert(z->n && z->off+(z->n+1)/2<=sizeof(SMP_DATA));
        int32_t pcm[CTL*2];int peak=0;
        voice_t *voice=&TSEL->v[0];
        memset(voice,0,sizeof *voice);
        voice->note=DRUM_LANE_NOTE[lane];voice->vel=100;
        drum_note_on(TSEL,voice);assert(voice->s[5]==SMP_STUDIO_Z0+lane);
        vmod_t mod={.amp0=25000,.amp1=25000};
        for(int b=0;b<FS*2/CTL;b++){
            memset(pcm,0,sizeof pcm);drum_render(TSEL,voice,pcm,CTL,&mod);
            if(b<128)for(int j=0;j<2*CTL;j++)if(abs(pcm[j])>peak)peak=abs(pcm[j]);
        }
        printf("studio %d peak %d\n",lane,peak);assert(peak>100);
    }
    printf("PASS %s\n",argv[1]);
}
