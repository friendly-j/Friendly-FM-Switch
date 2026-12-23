// SPDX-License-Identifier: GPL-3.0-only
// Nonzero row = 16*section + passes. No pattern data is copied.
static unsigned arr_count(void){
    unsigned n=0;while(n<32&&form.order[n])n++;return n;
}
static unsigned arr_slot(unsigned i){return (form.order[i]-1u)/16*2;}
static unsigned arr_reps(unsigned i){return (form.order[i]-1u)%16+1;}
static unsigned arr_len(unsigned e){
    unsigned max=0;
    for(unsigned k=0;k<6;k++)if(bank_used(k,e)){
        unsigned duration=ent_len48(k,e)+(ent_link(k,e)?ent_len48(k,e+1):0);
        if(duration>max)max=duration;
    }
    return max?max:192;
}
static void arr_poll(void){
    unsigned planning=ar.run==2;
    if(planning){
        ar.end+=arr_len(arr_slot(ar.row));
        ar.next=ar.row;ar.repeat=ar.pass+1;
        if(ar.repeat>=arr_reps(ar.row)){
            ar.repeat=0;
            if(++ar.next>=arr_count())ar.next=form.loop?0:32;
        }
        ar.cursor=ar.row;
        ui.force=1;
    }
    for(unsigned k=0;k<6;k++){
        launch_t *q=&launch_q[k];
        if(q->armed||q->done)continue;
        unsigned e=lists.cur[k]%NENT;
        ar.when=q->at+ent_len48(k,e);
        if(ar.run==3||!ent_link(k,e&~1u)||ar.when>=ar.end){
            if(ar.next>=32)continue;
            ar.when=ar.end;e=arr_slot(ar.next);
        }else e^=1;
        if(stage_entry(k,e,LAUNCH_LOOP,3,0)){transport_req=2;ui_message("CHECK BANK");return;}
    }
    RING_PUBLISH();if(planning&&ar.run==2)ar.run=1;
}
static void arr_play(void){
    if(!arr_count()){ui_message("K2 ADD SECTION");return;}
    if(lists.song||song.rec){ui_message("REC AND SONG OFF");return;}
    if(keep_all()){ui_message("CHECK BANK");return;}
    ar.end=ar.when=ar.repeat=0;
    ar.next=ar.cursor<arr_count()?ar.cursor:0;
    for(unsigned k=0;k<6;k++){
        if(stage_entry(k,arr_slot(ar.next),LAUNCH_LOOP,3,0)){
            song_cancel_advance();ui_message("CHECK BANK");return;
        }
    }
    ar.run=1;transport_req=1;
}
static const char *const arr_actions[]={"INSERT","COPY","UP","DOWN","DELETE","LOOP","ONCE"};
static void arr_turn(unsigned slot,int steps){
    int n=arr_count();
    if(transport_busy()){
        if(!slot&&ar.run){ar.cursor=clamp(ar.cursor+steps,0,n-1);ui.force=1;}
        return;
    }
    uint8_t *p=&form.order[ar.cursor];
    if(!slot)ar.cursor=clamp(ar.cursor+steps,0,n<32?n:31);
    if(slot==1)*p=*p?16*clamp((int)arr_slot(ar.cursor)/2+steps,0,5)+arr_reps(ar.cursor):1;
    if(slot==2&&*p)*p=8*arr_slot(ar.cursor)+clamp((int)arr_reps(ar.cursor)+steps,1,16);
    if(slot==3)ar.action=clamp(ar.action+steps,0,6);
    ui.force=1;
}
static void arr_action(void){
    if(transport_busy()){
        unsigned f=motion_guard();
        if(ar.run!=1||ar.cursor>=arr_count()){motion_unguard(f);return;}
        ar.run=3;ar.next=ar.cursor;ar.repeat=0;
        for(unsigned k=0;k<6;k++)if(launch_q[k].at==ar.end)launch_q[k].armed=0;
        motion_unguard(f);
        arr_poll();RING_PUBLISH();if(ar.run==3)ar.run=1;
        ui.force=1;return;
    }
    unsigned n=arr_count(),i=ar.cursor,a=ar.action;
    uint8_t *p=form.order,v=p[i];
    if(a>=5)form.loop=a==5;
    else if(a<2){
        if(n==32||(!v&&a))return;
        i+=a;
        for(unsigned j=n;j>i;j--)p[j]=p[j-1];
        p[i]=a?v:1;
    }else if(!v)return;
    else if(a==4){
        for(unsigned j=i;j+1<n;j++)p[j]=p[j+1];
        p[n-1]=0;
        if(i&&i==n-1)i--;
    }else{
        unsigned j=a==2?i-1:i+1;if(j>=n)return;
        p[i]=p[j];p[j]=v;i=j;
    }
    ar.cursor=i;ar.action=0;ui.force=1;
}
static void arr_draw(void){
    unsigned n=arr_count(),total=0;
    char b[16];
    unsigned lengths[6]={0};
    for(unsigned i=0;i<n;i++){
        unsigned e=arr_slot(i);
        if(!lengths[e/2])lengths[e/2]=arr_len(e);
        total+=lengths[e/2]*arr_reps(i);
    }
    cv_begin(240,60,T_BG);groove_seq_badge();
    fmt_int(b,(total*5u/4u)/song.g[G_BPM]);str_cpy(b+str_len(b),"s",3);
    cv_text(112,HEAD_SY,&AF_S,"ARRANGE",T_THEME);
    cv_text_r(232,HEAD_SY,&AF_S,b,T_TEXT,T_BG);
    cv_text(6,31,&AF_S,form.loop?"LOOP":"ONCE",T_THEME);
    cv_text(45,31,&AF_S,"PART    REPS",T_TEXT);
    cv_text_r(233,31,&AF_S,ar.run?"JUMP":arr_actions[ar.action],T_THEME,T_BG);
    cv_blit(0,0);
    unsigned base=clamp((int)ar.cursor-2,0,26);
    for(unsigned half=0;half<2;half++){
        cv_begin(240,90,T_BG);
        for(unsigned j=0;j<3;j++){
            unsigned i=base+half*3+j,y=j*30;
            if(i>n)break;
            unsigned sel=i==ar.cursor,bg=sel?T_THEME:T_SURF,fg=sel?T_INK:T_TEXT;
            cv_rect(2,y,236,28,bg);y+=CAP_IN(M,28);
            if(ar.run&&i==ar.row)cv_rect(3,j*30,4,28,T_TRK(1));
            fmt_int(b,i+1);cv_text_on(8,y,&AF_M,b,fg,bg);
            if(i==n){cv_text_on(44,y,&AF_M,"+ ADD",fg,bg);continue;}
            unsigned s=arr_slot(i)/2;
            b[0]='A'+s;b[1]=0;cv_text_on(42,y,&AF_M,b,fg,bg);
            memcpy(b,sections[s],8);b[8]=0;cv_text_on(65,y,&AF_M,b,fg,bg);
            b[0]='X';fmt_int(b+1,arr_reps(i));cv_text_r(228,y,&AF_M,b,fg,bg);
        }
        cv_blit(0,60+90*half);
    }
    ui.force=0;
}
