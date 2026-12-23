# SPDX-License-Identifier: GPL-3.0-only
# E5 shares launch_q, the division table, song pool and section names.
edit('seq.c','static volatile uint8_t resize_to','''typedef struct {uint8_t order[32],loop;} form_t;
static form_t form __attribute__((section(".pool")));
static struct {
    volatile uint8_t run;
    uint8_t row,pass,next,repeat,cursor,action;
    uint32_t end,when;
} ar;
static volatile uint8_t resize_to''')
edit('seq.c','static void seq_stop(void)\n{','static void seq_stop(void)\n{\n    ar.run=0;')
edit('seq.c','        launch_clock(seq_n);','        launch_clock(seq_n);\n    if(song.playing && ar.run)arr_clock();')
edit('launch.c','    if (!launch_q[k].armed ||','    if (launch_q[k].adv==3 || !launch_q[k].armed ||')
edit('launch.c','static void launch_clock(uint32_t n)', '''static __attribute__((noinline)) void arr_clock(void){
    unsigned now=launch_steps*12u+launch_pos*12u/div_samples(2);
    int edge=now>=ar.end;
    if(ar.run!=1)return;
    if(edge){
        if(ar.next>=32){seq_stop();return;}
        for(unsigned k=0;k<6;k++)if(!launch_q[k].armed||launch_q[k].adv!=3||launch_q[k].at!=ar.end){seq_stop();return;}
    }
    for(unsigned k=0;k<6;k++){
        launch_t *q=&launch_q[k];
        if(q->armed&&q->adv==3&&q->at<=now){
            track_t *t=&trk[k];
            launch_swap(t);
            t->seq_pos=0x7fffffff;t->seq_idx=t->p[P_SLEN]-1;t->seq_cnt=0;
            take_p0[k]=take_pass[k];
        }
    }
    if(edge){ar.row=ar.next;ar.pass=ar.repeat;RING_PUBLISH();ar.run=2;}
}
static void launch_clock(uint32_t n)''')
edit('bank.c','    q->at = launch_at(m);','    q->at = adv==3?ar.when:launch_at(m);')
edit('bank.c','static void song_poll(void)\n{','''static void arr_poll(void);
static void song_poll(void)
{
    if(ar.run){if(song.playing)arr_poll();return;}''')
# Remove stale four-part UI from the former chain prototype.
edit('chain_simple.c','static void chain_simple_restore(void){','''static void chain_simple_restore(void){ui.force=1;}
''','static void chain_simple_links(')
edit('ui.c','case GR_LANES: case GR_ROLL: case GR_STEPS:', 'case GR_CHAIN_SIMPLE: case GR_LANES: case GR_ROLL: case GR_STEPS:')
edit('ui.c','static void chain_simple_knob(uint32_t,int32_t);','''static void arr_play(void);
static void arr_action(void);
static void chain_simple_knob(uint32_t,int32_t);''')
edit('ui_input.c','    if (lists.song == SONG_ONCE && !song.playing && !seq_counting()) {','''    if(!groove_advanced&&!ui.home&&cur_page()->graph==GR_CHAIN_SIMPLE&&!transport_busy()){arr_play();return;}
    if (lists.song == SONG_ONCE && !song.playing && !seq_counting()) {''')
edit('ui_input.c','        if ((pressed >> panel.btn[B_OCTDN]) & 1u) { if(!transport_busy())groove_length();return; }','''        if(!groove_advanced){
            if((pressed>>panel.btn[B_OCTUP])&1u){arr_action();return;}
        }else{
        if ((pressed >> panel.btn[B_OCTDN]) & 1u) { if(!transport_busy())groove_length();return; }''')
edit('ui_input.c','{ chain_simple_edit(); return; }','{ chain_simple_edit(); return; }\n        }')
edit('chain_simple.c','    if(graph!=GR_CHAIN_SIMPLE||dir<0)return 0;', '    if(!groove_advanced||graph!=GR_CHAIN_SIMPLE||dir<0)return 0;')
edit('chain_simple.c','static void live_pick(int delta){','static void live_pick(int delta){\n    if(ar.run)return;')
edit('chain_simple.c','static void groove_steps(int32_t delta){','static void groove_steps(int32_t delta){\n    if(ar.run)return;')
f='project.c'
edit(f,'char section[6][8];','char section[6][8];form_t form;')
edit(f,'if(ae_at+64>PROJ_NAME_AT(f))return 0;', '''if(ae_at+64+sizeof form>PROJ_NAME_AT(f))return 0;
        memcpy(b+ae_at+64,&q->form,sizeof form);''')
edit(f,'        if(ae_at+64<=end', '''        memset(&q->form,0,sizeof form);
        if(ae_at+64+sizeof form<=end&&!memcmp(b+ae_at+12,"FG06",4)){
            memcpy(&q->form,b+ae_at+64,sizeof form);
            for(unsigned j=0;j<32;j++)if(q->form.order[j]>96||(!q->form.order[j]&&j<31&&q->form.order[j+1])){memset(&q->form,0,sizeof form);break;}
        }
        if(ae_at+64<=end''')
edit(f,'memcpy(p->section,sections,48);','memcpy(p->section,sections,48);p->form=form;')
edit(f,'memcpy(sections,p->section,48);','memcpy(sections,p->section,48);form=p->form;ar.cursor=ar.action=0;')
edit(f,'    memset(sections,0,48);','    memset(sections,0,48);memset(&form,0,sizeof form);ar.cursor=ar.action=0;')
edit(f,'    h = as_mix(h, dx_kit, sizeof dx_kit);','    h=as_mix(h,&form,sizeof form);h=as_mix(h,sections,48);\n    h = as_mix(h, dx_kit, sizeof dx_kit);')
edit('chain_simple.c','static void chain_simple_knob(uint32_t slot,int32_t steps){', (Path(__file__).parent/'arrange.c').read_text()+'''
static void chain_simple_knob(uint32_t slot,int32_t steps){
    if(!groove_advanced){arr_turn(slot,steps);return;}''')
edit('chain_simple.c','static void chain_simple_draw(void){','static void chain_simple_draw(void){\n    if(!groove_advanced){arr_draw();return;}')
# An extra display frame before the transport starts must not cancel the downbeat.
edit("bank.c","    if (q->armed && !song.playing) {","    if (q->armed && !song.playing && !ar.run) {")
edit("bank.c","static int bank_switch(uint32_t k, uint32_t e)\n{","static int bank_switch(uint32_t k, uint32_t e)\n{\n    if(ar.run)return 4;")
