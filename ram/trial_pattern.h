// SPDX-License-Identifier: GPL-3.0-only
#pragma once
enum { TRIAL_MAC_PENDING=56 };
#include <stdint.h>
enum { TRIAL_BLOCKS=8, TRIAL_BYTES=TRIAL_BLOCKS*512 };
static inline uint8_t trial_seed(unsigned sector,unsigned i){
    return (uint8_t)(20+73*i+31*sector);
}
