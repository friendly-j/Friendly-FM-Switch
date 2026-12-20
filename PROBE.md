# Friendly FM Switch 0.2 — powered USB hub and thumb drive

This is a read-only engineering prototype for a Mac or other development computer. No installation on the FM-1 is available yet. PROBE.BIN is 32 KiB of deterministic test data, not executable firmware. Do not rename it MENU.BIN or feed it to an installer.

## Optional test on a Mac

1. Use a spare FAT32 thumb drive. No formatting is needed if you already have one. Leave any card reader empty. Connect the hub to the Mac with power on its designated input.
2. Copy the MBOOT folder from drive to the top level of the thumb drive. If MBOOT already exists, copy just PROBE.BIN into it and keep your other files. Do not overwrite an existing test file you need.
3. Eject and reconnect the thumb drive. Run Check-Drive.command from the unpacked folder, or use Terminal in that folder and run `zsh Check-Drive.command`. It only reads mounted volumes with the test file. The expected output is PASS, FAT32 and 512-byte device blocks. A Mac can supply power the FM-1 lacks, so this only verifies the prepared drive on the Mac.
4. Eject normally. Keep the file for an eventual FM-1 test. Nothing needs to be connected to the FM-1 now.

Expected SHA-256 for drive/MBOOT/PROBE.BIN

    faad08380599e82887a17dbfce40199a1fbb03bb3cf22c2267e2091c79c1e341

## Reproduce the desktop tests

From this unpacked directory, with a C11 compiler:

    cc -std=c11 -Wall -Wextra -Werror probe.c test.c -o /tmp/fm1-probe-test
    /tmp/fm1-probe-test

Optional second run with a trusted, unpacked DimmKirr/modd checkout (revision 33cf22366b64c856fd980e3b3e711d246e40e312) and Python 3:

    python3 test_modd.py /path/to/modd-main

This compiles selected source from that checkout. Only use a trusted checkout. No MODD code is bundled here. The second run replaces the sector stub with MODD's USB read wrapper, SCSI READ(10) and bulk-only command/status logic. USB packets below that boundary are simulated. The mock rejects any command other than a one-sector read. The two runs exercise the same cases.

## What was tested

Both runs passed 15 scenarios plus 135 injected read failures and 135 fresh retries. The standalone C run also passed with address and undefined-behaviour sanitizers on the development Mac. Tests include a direct disk, a second storage candidate behind a simulated hub, no connection, host error, incorrect sector size, unexpected partition type, malformed partition bounds, bad cluster size, missing file, incorrect length, early chain termination, directory cycle, overlong chain, a valid first volume missing the marker, and a corrupted final byte.

The filesystem is synthetic and generated sector by sector. The reader supports 512-byte logical sectors, a FAT32 volume starting at sector zero or the first FAT32 primary MBR entry, short names, a fragmented root directory and a fragmented file. It limits directory traversal to 128 clusters and 4,096 reads per volume. GPT, exFAT, long-name lookup and multiple partitions per device are outside this prototype.

## Integration boundary

probe.c implements the bounded read-only file path. The caller supplies a probe structure, an aligned 32,768-byte RAM buffer and a read callback. Only OK_PROBE means the whole buffer was verified. Discard partial data on every other return. No input is executed.

modd_probe.inc is draft glue for the MODD USB stack. It expects the same include order and platform initialisation as firmware/boot/boot.c through usb_msc.c, CONFIG_UDISK, udisk_is_active(), boot_ms(), USB buffers and a running timer. Call switch_probe once after platform setup. Do not use MODD's normal updater path for a diagnostic. The code checks the mounted storage candidate before trying the remaining enumerated devices. It stops on I/O errors or damaged marker files and does not independently select another LUN on the same reader. The timeout applies between enumeration calls. The diagnostic caller must handle teardown and reset.

A 32 KiB file matches the size ceiling of m-bootloader 3.1's SD second stage. This test uses a separate path and does not load that stage. A real USB version needs early USB host enumeration, safe RAM placement and a USB transport in the later manager too. No target build, physical hub, USB timing, power, firmware switching, internal SD support or recovery has been tested here. The Mac object size cannot establish bootloader fit.

Source reference points
- MODD firmware/hal/fm1_usb_host.h, firmware/src/usb/host/usb_hub.c and firmware/src/usb/msc/usb_msc.c.
- m-bootloader 6e6aeaa, rust/src/sdboot.rs and tools/check_build.py.
- m-apps bed22d3, kit/fat.rs and apps/slots/slotfile.rs.
