// SPDX-License-Identifier: MIT
// VFAT fragments precede the short entry in reverse order. Retain state
// across sectors and clusters, but never across unrelated short entries.
struct long_name {
    unsigned next, checksum, length;
    char text[260];
};
static void fragment(struct long_name *l,const uint8_t *e){
    static const uint8_t pos[]={1,3,5,7,9,14,16,18,20,22,24,28,30};
    unsigned seq=e[0]&63;
    if(e[0]&64){
        l->next=seq;
        l->checksum=e[13];
        l->length=seq*13;
    }
    if(!seq || seq>20 || (e[0]&128) || l->next!=seq || e[12] ||
       word(e+26) || l->checksum!=e[13]){
        l->next=21;return;
    }
    unsigned base=(seq-1)*13;
    for(unsigned j=0;j<13;j++){
        unsigned k=base+j,v=word(e+pos[j]);
        if(k>=l->length){
            if(v!=65535){l->next=21;return;}
        }else if(!v){
            if(!(e[0]&64) || !j){l->next=21;return;}
            l->length=k;
        }else if(v==65535 || v<32 || v=='/' || v=='\\'){
            l->next=21;return;
        }else l->text[k]=(v<=126)?(char)v:'?';
    }
    l->next=seq-1;
}
static int firmware_name(struct long_name *l,const uint8_t *e,char *out){
    unsigned state=l->next;
    l->next=22; // no preceding long name
    if(e[0]==229 || e[0]=='.' || e[0]==' ' || (e[11]&0x1e))return 0;
    if(state==22){
        if(e[8]!='F'||e[9]!='W'||e[10]!='S')return 0;
        unsigned n=0;
        while(n<8 && e[n]!=' '){
            out[n]=(e[n]>=33 && e[n]<=126)?(char)e[n]:'?';
            n++;
        }
        for(unsigned j=0;j<5;j++)out[n+j]=".FWS"[j];
        return 1;
    }
    if(state || l->length>255 || l->length<5 || l->text[0]=='.')return 0;
    unsigned sum=0;
    for(unsigned i=0;i<11;i++)sum=(((sum&1)<<7)+(sum>>1)+e[i])&255;
    if(sum!=l->checksum)return 0;
    unsigned n=l->length;
    const char *s=l->text;
    if((s[n-1]|32)=='c')n--;
    if(n<5 || s[n-4]!='.' || (s[n-3]|32)!='f' ||
       (s[n-2]|32)!='w' || (s[n-1]|32)!='s')return 0;
    n=l->length;
    if(n>60){
        for(unsigned j=0;j<28;j++)out[j]=s[j];
        for(unsigned j=28;j<31;j++)out[j]='.';
        for(unsigned j=31;j<60;j++)out[j]=s[n-60+j];
        n=60;
    }else for(unsigned j=0;j<n;j++)out[j]=s[j];
    out[n]=0;
    return 1;
}
