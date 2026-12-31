#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
#define BOARD_SMK37 0
#ifdef __APPLE__
#define __attribute__(...)
#endif
#include "storage.c"
static uint8_t nor[0x100000];
static int st_read(uint32_t off,void *d,uint32_t n){assert(off+n<=sizeof nor);memcpy(d,nor+off,n);return 0;}
static int st_erase(uint32_t off){assert(!(off&4095)&&off+4096<=sizeof nor);memset(nor+off,255,4096);return 0;}
static int st_prog(uint32_t off,const void *s,uint32_t n){assert(off+n<=sizeof nor);const uint8_t*p=s;for(unsigned i=0;i<n;i++){assert((nor[off+i]&p[i])==p[i]);nor[off+i]&=p[i];}return 0;}
int main(void){
 memset(nor,255,sizeof nor);uint8_t a[ST_PAYLOAD_MAX],b[ST_PAYLOAD_MAX],out[ST_PAYLOAD_MAX];
 for(unsigned i=0;i<sizeof a;i++){a[i]=i*31u;b[i]=i*73u+1;}
 unsigned objs[]={OBJ_SETTINGS,OBJ_PROJECT0,OBJ_PROJECT0+1,OBJ_PROJECT0+2,OBJ_UPRESET0,OBJ_UPRESET0+1,OBJ_AUTOSAVE};
 for(unsigned j=0;j<sizeof objs/sizeof *objs;j++){
  unsigned obj=objs[j];assert(!st_save(obj,a,sizeof a));assert(st_load(obj,out,sizeof out)==sizeof a&&!memcmp(out,a,sizeof a));
  assert(!st_save(obj,b,sizeof b));assert(st_load(obj,out,sizeof out)==sizeof b&&!memcmp(out,b,sizeof b));
  st_hdr_t h;int current=st_current(obj,&h);assert(current>=0);
  nor[st_sector(obj,current)+ST_PAYLOAD_OFF]^=1;
  assert(st_load(obj,out,sizeof out)==sizeof a&&!memcmp(out,a,sizeof a));
 }
 puts("PASS full 3840-byte A/B records across both user banks, three project slots, settings and autosave; corrupt latest payload falls back");
}
