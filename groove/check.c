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
int main(int argc,char **argv){
    setvbuf(stdout,NULL,_IONBF,0);
    ui_power_on();frame();
    assert(NTRK==8 && ui.home);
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
    printf("PASS %s\n",argv[1]);
}
