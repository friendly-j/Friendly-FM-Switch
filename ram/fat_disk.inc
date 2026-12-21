// SPDX-License-Identifier: GPL-3.0-only
// Sparse model based on the capacity reported by the FM-1.
enum { TEST_BLOCKS=58674*2048, BASE=2048, DATA=BASE+32+2*16384 };
static unsigned reads;
static unsigned char pattern[PROBE_SIZE];
static int usb_host_connected(void){return mode!=7 && !(mode==20 && reads==6);}
static void put32(uint8_t *b,uint32_t x){
    for(int i=0;i<4;i++)b[i]=(uint8_t)(x>>(8*i));
}
static int usb_host_read_sectors(uint32_t lba,uint8_t *b,unsigned count){
    assert(off==1 && count==1 && lba<TEST_BLOCKS && (mode==6||mode>=15));
    if(!reads){
        FILE *file=fopen("drive/MBOOT/PROBE.BIN","rb");
        assert(file && fread(pattern,1,sizeof pattern,file)==sizeof pattern);
        fclose(file);
    }
    reads++;
    ms+=mode==21?5000:5;
    memset(b,0,512);
    if(!lba){
        b[510]=85;b[511]=170;b[450]=12;put32(b+454,BASE);put32(b+458,TEST_BLOCKS-BASE);
    }else if(lba==BASE){
        b[510]=85;b[511]=170;b[0]=235;b[12]=2;b[13]=mode==22?3:64;b[14]=32;b[16]=2;
        put32(b+32,TEST_BLOCKS-BASE);put32(b+36,16384);put32(b+44,2);
    }else if(lba==DATA){
        if(mode!=15){memcpy(b,"MBOOT      ",11);b[11]=16;b[26]=3;}
    }else if(lba==DATA+64){
        if(mode!=16){memcpy(b,"PROBE   BIN",11);b[11]=32;b[26]=4;put32(b+28,PROBE_SIZE-(mode==17));}
    }else if(lba==BASE+32){
        put32(b+16,mode==18?4:0xfffffff);
    }else{
        assert(lba>=DATA+128 && lba<DATA+192);
        memcpy(b,pattern+(lba-DATA-128)*512,512);
        if(mode==19 && lba==DATA+191)b[511]^=1;
    }
    return 0;
}
