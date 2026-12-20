// SPDX-License-Identifier: GPL-3.0-only
#pragma once
#include "library.h"
typedef void (*screen_fn)(unsigned row,const char *text);
// Single synchronous call, exclusive USB ownership, timer and watchdog ready.
// Caller supplies PROBE_SIZE bytes and a monotonic millisecond clock.
int friendly_fm1_usb(struct probe *,uint8_t *,uint32_t,marker_read,screen_fn,uint32_t (*now)(void));
