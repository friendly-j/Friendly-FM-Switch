// SPDX-License-Identifier: MIT
// Read-only board guard. Platform code supplies metadata, storage and RAM.
#include "target.h"
#ifndef TARGET_BOARD
#error Select TARGET_BOARD
#endif
int switch_check(struct probe *p, marker_read read8,uint32_t jedec,
                 sector_reader read,uint32_t capacity,uint8_t *ram,struct info *out){
    *out=(struct info){0};
    enum model m=detect_model(jedec,read8);
    if(m!=TARGET_BOARD || m==UNKNOWN)return WRONG_MODEL;
    int rc=probe_run(p,read,capacity,ram);
    if(rc)return rc;
    return package_scan(p,m,out);
}
