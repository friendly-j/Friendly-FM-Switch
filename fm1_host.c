// SPDX-License-Identifier: GPL-3.0-only
// FM-1 integration only. Caller owns board setup, USB exclusivity and screen.
#include <stdint.h>
#include <string.h>
#include "fm1_host.h"
#define MODD_LOG_LINE_LEN 40
#define CONFIG_UDISK 1
#define CONFIG_USB_HUB_MAX_DEVICES 10
#define USB_HUB_MSC_ONLY 1
#define RING_PUBLISH() __asm__ volatile("" ::: "memory")
#define modd_log(...) ((void)0)
#define modd_log_hex(...) ((void)0)
#define modd_log_int(...) ((void)0)
#define modd_log_ip(...) ((void)0)
#define toast_status(...) ((void)0)
#define usb_settle_ms(ms) fm1_delay_ms(ms)
#define usb_mdelay(ms) fm1_delay_ms(ms)
#include "fm1_time.h"
#include "fm1_sys.h"
#include "fm1_usb.h"
#include "fm1_usb_musb.h"
static uint8_t ep0buf[68] __attribute__((aligned(4)));
static uint8_t *usb_host_rxbuf;
static uint8_t udisk_is_active(void){return 1;}
static uint32_t (*boot_ms)(void);
#include "fm1_usb_host.h"
#include "src/usb/host/usb_host_xfer.c"
#include "src/usb/host/usb_host_enum.c"
#include "src/usb/host/usb_hub.c"
#include "src/usb/msc/usb_msc.c"
#if defined(CAPACITY_ONLY) || defined(FAT_TRIAL) || defined(USB_TRIAL)
#include "ram/capacity.inc"
#else
#include "modd_probe.inc"
#include "diagnostic.inc"
int friendly_fm1_usb(struct probe *p,uint8_t *ram,uint32_t id,marker_read read8,screen_fn line,uint32_t (*now)(void)){
    if(!p||!ram||!now||!line)return BAD_MEDIA;
    boot_ms=now;
    int result=diagnose(FM1,p,ram,id,read8,line);
    boot_ms=0;
    return result;
}
#endif
