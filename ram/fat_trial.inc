// SPDX-License-Identifier: GPL-3.0-only
// The verified drive test links probe.c without SWITCH_LIBRARY.
static struct probe fat_volume;
static uint8_t fat_scratch[PROBE_SIZE] __attribute__((aligned(4)));
static uint32_t read_start;
static int read_timeout;
static int fat_read_one(uint32_t block,uint8_t *buf){
    fm1_wdt_feed();
    if((uint32_t)(boot_ms()-read_start)>=20000u){read_timeout=1;return -1;}
    if(!usb_host_connected())return -1;
    return usb_host_read_sectors(block,buf,1);
}
static int fat_check(uint32_t blocks){
    usb_text(4,"READING FAT32");
    read_timeout=0;
    read_start=boot_ms();
    return probe_run(&fat_volume,fat_read_one,blocks,fat_scratch);
}
static void fat_result(int rc){
    usb_text(4,"FAT32 CHECK ENDED");
    const char *stage;
    switch(fat_volume.stage){
    case FIND_FOLDER:stage="FIND MBOOT";break;
    case FIND_PATTERN:stage="FIND PROBE.BIN";break;
    case CHECK_PATTERN:stage="CHECK PROBE.BIN";break;
    default:stage="MOUNT FAT32";break;
    }
    usb_text(7,rc?stage:"MBOOT/PROBE.BIN");
    const char *reason;
    switch(rc){
    case OK_PROBE:reason="32 KIB VERIFIED";break;
    case BAD_MEDIA:reason="BAD PARTITION";break;
    case BAD_FAT:reason="FAT32 NOT FOUND";break;
    case NOT_FOUND:reason=fat_volume.stage==FIND_FOLDER?"MBOOT MISSING":"PROBE.BIN MISSING";break;
    case BAD_LENGTH:reason="WRONG FILE SIZE";break;
    case BAD_CHAIN:reason="BAD FAT CHAIN";break;
    case BAD_DATA:reason="DATA MISMATCH";break;
    default:reason=read_timeout?"READ TIMEOUT":"SECTOR READ ERROR";break;
    }
    usb_text(8,reason);
    char count[]="MATCHED 00000 BYTES";
    uint32_t bytes=fat_volume.bytes;
    for(unsigned i=13;i>8;){count[--i]=(char)('0'+bytes%10);bytes/=10;}
    usb_text(9,count);
}
