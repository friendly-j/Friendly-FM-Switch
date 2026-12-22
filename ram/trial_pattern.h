// SPDX-License-Identifier: GPL-3.0-only
#pragma once
#include <stdint.h>
enum { TRIAL_MAC_PENDING=56, TRIAL_CLUSTERS=32, TRIAL_SPC=64,
       TRIAL_BLOCKS=TRIAL_CLUSTERS*TRIAL_SPC, TRIAL_BYTES=TRIAL_BLOCKS*512 };
static inline uint8_t trial_seed(unsigned sector,unsigned i){
    // The first two bytes encode the full block number.
    if(i<2)return (uint8_t)(sector>>(8*i));
    return (uint8_t)(22+73*i+31*sector+(sector>>8)*(i|1));
}
static inline uint32_t trial_lba(const uint32_t *map,unsigned j){
    return map[j/TRIAL_SPC]+j%TRIAL_SPC;
}
