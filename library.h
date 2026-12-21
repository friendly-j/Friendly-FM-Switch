// SPDX-License-Identifier: MIT
#ifndef SWITCH_LIBRARY_H
#define SWITCH_LIBRARY_H
#include "probe.h"
enum model { UNKNOWN, FM1, SMK37 };
enum { WRONG_MODEL=11, INVALID_PACKAGE, PROTECTED, UNSUPPORTED };
struct info { char identity[21]; uint32_t file_size, flash_size; uint16_t checksum; uint8_t resources; };
typedef int (*marker_read)(uint32_t,uint8_t *);
enum model detect_model(uint32_t jedec, marker_read read8);
int fm1_catalog(struct probe *);
int package_scan(struct probe *,enum model,struct info *);
int package_file(int (*read_next)(uint8_t *),uint32_t,enum model,struct info *);
const char *result_text(int);
#endif
