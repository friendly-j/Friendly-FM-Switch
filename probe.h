// SPDX-License-Identifier: MIT
#ifndef SWITCH_PROBE_H
#define SWITCH_PROBE_H
#include <stdint.h>
#define PROBE_SIZE 32768u
enum result { OK_PROBE, NO_DRIVE, BAD_MEDIA, IO_FAIL, BAD_FAT, NOT_FOUND, BAD_CHAIN, BAD_LENGTH, BAD_DATA, HUB_ERROR, TIMEOUT };
typedef int (*sector_reader)(uint32_t, uint8_t *);
#ifdef RAM_BROWSER
#define MAX_FILES 16
#else
#define MAX_FILES 8
#endif
struct candidate {
    uint32_t cluster, size;
    char name[61], identity[21];
    uint8_t resources;
    int status;
};
struct catalog { unsigned count, more; struct candidate files[MAX_FILES]; };
enum probe_stage { MOUNT_VOLUME, FIND_FOLDER, FIND_PATTERN, CHECK_PATTERN };
struct probe {
#ifdef RAM_BROWSER
    unsigned comparing, changes, first_diff;
#endif
    unsigned attached;
    int8_t host_error;
    uint8_t device_class;
    enum probe_stage stage; struct catalog catalog; sector_reader read; uint32_t capacity, fat, data, clusters, spc, reads, bytes; uint8_t sector[512] __attribute__((aligned(4))); };
#ifdef RAM_BROWSER
enum { SLOT_DIFF=45, SLOT_FLASH_FAIL=46 };
int compare_slot(struct probe *,uint8_t *,uint32_t,void (*)(unsigned,const char *));
#endif
int probe_run(struct probe *,sector_reader,uint32_t,uint8_t *);
#endif
