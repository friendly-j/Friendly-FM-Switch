#include <assert.h>
#include <string.h>
#include <stdint.h>
static unsigned lines;
static const char *rows[10];
static uint16_t colors[10];
static void draw(unsigned row,const char *s,uint16_t color){
    assert(row==lines++ && row<10 && strlen(s)<=20);
    rows[row]=s;
    colors[row]=color;
}
#include "menu.h"
static void check(struct menu m){
    lines=0;
    render(m);
    assert(lines==10 && !strcmp(rows[9],"NO USB OR WRITES"));
    if(m.page==LIST){
        for(unsigned i=0;i<3;i++)assert((colors[3+i]==0x67f5)==(i==m.item));
    }else assert(!strcmp(rows[4],((const char*[]){"SKIFF","SLOOP","FM1 DOCK"})[m.item]));
}
int main(void){
    struct menu m={0,0};
    assert(!press(&m,REC) && !press(&m,PLAY|NEXT));
    assert(press(&m,PREV) && m.item==2);
    assert(press(&m,NEXT) && !m.item);
    for(unsigned i=0;i<3;i++){
        assert(m.item==i && m.page==LIST); check(m);
        assert(press(&m,PLAY) && m.page==DETAIL); check(m);
        assert(!press(&m,NEXT) && !press(&m,PREV));
        assert(press(&m,PLAY) && m.page==RESULT); check(m);
        assert(press(&m,REC) && m.page==DETAIL);
        assert(press(&m,REC) && m.page==LIST && m.item==i);
        for(unsigned j=0;j<3;j++)assert(press(&m,PLAY));
        assert(m.page==LIST && m.item==i);
        assert(press(&m,NEXT));
    }
    assert(!m.item);
}
