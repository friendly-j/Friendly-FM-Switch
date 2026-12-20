// SPDX-License-Identifier: MIT
#ifndef SWITCH_PROBE_H
#define SWITCH_PROBE_H
#include <stdint.h>
#define PROBE_SIZE 32768u
enum result { OK_PROBE, NO_DRIVE, BAD_MEDIA, IO_FAIL, BAD_FAT, NOT_FOUND, BAD_CHAIN, BAD_LENGTH, BAD_DATA, HUB_ERROR, TIMEOUT };
typedef int (*sector_reader)(uint32_t, uint8_t *);
struct probe { sector_reader read; uint32_t capacity, fat, data, clusters, spc, reads, bytes; uint8_t sector[512] __attribute__((aligned(4))); };
int probe_run(struct probe *,sector_reader,uint32_t,uint8_t *);
#endif
