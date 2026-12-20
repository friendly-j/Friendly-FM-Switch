#include "library.h"
#include <stdio.h>
#include <string.h>
static FILE *input;
static int block(uint8_t *b){
    memset(b,0,512);size_t n=fread(b,1,512,input);
    return ferror(input)||!n;
}
int main(int argc,char **argv){
    if(argc!=3)return 2;
    enum model m=!strcmp(argv[1],"FM1")?FM1:!strcmp(argv[1],"SMK37")?SMK37:UNKNOWN;
    input=fopen(argv[2],"rb");if(!input||fseek(input,0,SEEK_END))return 2;
    long n=ftell(input);if(n<0||n>2097152)return 2;rewind(input);
    struct info out;int r=package_file(block,(uint32_t)n,m,&out);fclose(input);
    printf("%s | %s | %u flash bytes | %s\n",argv[1],out.identity,out.flash_size,result_text(r));return r;
}
