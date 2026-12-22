# Friendly FM Switch 0.9 · RAM integration candidates

Private engineering builds for review only. Do not install, flash, rename to MENU.BIN or run on an instrument yet. These are RAM apps, with no firmware installer. Never load one via M-UPGRADE. No backup files belong in this repository.

## Scope

- friendlyfat.app is a separate FM-1 RAM trial using the same handover as
  friendlydetect.app below. Never arm USB host mode while connected to a Mac.
  It reads only filesystem metadata and MBOOT/PROBE.BIN on a FAT32 volume
  at sector zero or in the first supported MBR partition (0x0B or 0x0C).
  It requires 512-byte sectors. GPT and exFAT are unsupported.
  It checks the 32 KiB pattern and the end of the cluster chain. Look for
  FAT32 READ OK and 32 KIB VERIFIED. A full byte count alone can still
  accompany a chain error. Photograph the result after USB HOST OFF.
  The 20-second deadline is checked between reads and cannot interrupt a
  stalled transfer. The trial omits package scanning and launching.

- friendlystart.app is the FM-1 startup-only trial. Keep the Mac connected.
  It has its own session object without the host, filesystem or package reader.
  The runtime stops device USB during startup. Panel test 2 shows red, green
  and blue bars, a countdown and button labels. The kit cycles the OCT and PLAY
  lights during waits. OCT and PLAY have no storage or launch functions.
  REC exits, as does a timeout after about 30 seconds. The kit then resets
  into download mode. Hardware behaviour still requires verification.
- friendlydetect.app is a separate FM-1 detection trial. It asks for USB
  mass-storage capacity and has no filesystem or firmware parser. Only
  512-byte logical sectors are accepted. The panel must remain active.
  The app cannot confirm a cable change. Never arm host mode with the Mac
  connected. On battery, disconnect the Mac, connect the powered splitter
  and drive, then press and release OCT+ and hold PLAY for one second.
  REC cancels before the scan. After USB shutdown the result appears for
  about 60 seconds. Remove the splitter as soon as USB HOST OFF appears.
  Photograph the HOST CODE and step name if present before the screen resets.
  NO USB SIGNAL means no attachment was observed. NO DISK READY means a
  signal was observed but no drive became ready before timeout. HUB DISCOVERY
  and DISK STARTUP can each cover several underlying errors. The app logs sector
  count, logical block size and host status. Detection does not prove the
  drive contains the intended files. Hardware trials are pending.
- friendlyfm.app uses the FM-1 USB reader with the m-apps display and startup. The Mac must be physically disconnected before host mode. A powered splitter has to supply the drive and support data. The app cannot verify the cable change or power source. Release all keys, tap OCT+, release for at least 200 ms, then hold PLAY for one second. PLAY alone cannot start host mode. A panel fault during arming cancels the attempt. The reader checks for disconnection and a 60-second scan deadline between sector reads. A stalled transfer can exceed this deadline. REC cancels while waiting. A timeout exits without scanning.
- friendlysmk.app checks the SMK-37 family and displays a message only. It contains no FM-1 host adapter. The calibration signature cannot distinguish all SMK variants. The intended keyboard is the Pro.
- The 48 MHz check narrows the supported startup path but cannot prove which loader called the app. Review is for M-Flasher run-ram only. The kit stops device USB at ROM startup and returns to download mode by reset when finished. It does not automatically launch the installed synth. USB host teardown precedes browsing. Other errors without a file list and the SMK display test stay visible for about ten seconds.
- Neither application loads SLOOP or SKIFF into execution memory. The FM-1 reads a 32 KiB pattern and checks firmware files. No flash writes, sample changes or save migration are part of this test.

## Reading panel test 2 results

The startup build exposes the display driver's existing active flag in the
disposable build checkout. A successful transfer cannot confirm visible pixels.
The RAM log records initialisation, bars (stage 1), labels (2), the first 16
key transitions (3), REC (4), timer fault (5), and five-second updates (6).
Stage 3 reports current keys. Stages 4–6 report all keys seen so far, combined
as bits OCT− 1, OCT+ 2, PLAY 4 and REC 8. Tick counts are nominal 10 ms.
Return codes are 0 for REC, 34 for initialisation failure, 40 for normal timeout,
41 for a timer or platform fault, 42 for bars, 43 for labels and 44 for redraw
failure. Use the matching startup app when decoding the log.

## FM-1 read-only slot preview

Keep the Mac connected. Tap OCT− on the initial menu after all buttons
have been released. No splitter or drive is required. This separate path
never enters USB host mode. REC exits. It reads FM-1 sectors 4 through 254
and displays the sector count and CRC32 of the proposed Slots v1 payload.
The first sector is always included. Later erased sectors are omitted.
No backup is written. A change in settings can change the result.
The checksum covers the stored bytes only, not the sector map or boot area.
It cannot determine a firmware name or establish restore safety.

Run python3 slotcheck.py with no arguments for synthetic tests or pass a
local M-Flasher .bin with its matching .json to check a backup. It verifies
the recorded SHA-256 and compares every in-scope sector after encoding and
decoding an in-memory snapshot. Keyboard sectors 192 and 193 are excluded.
No device I/O or snapshot output. Keep all backups and metadata private.
Format reference: https://github.com/jvitkauskas/m-apps/blob/main/apps/slots/slotfile.rs
Interoperation with the actual Slots app still needs testing.

## FM-1 file browser

The browser shares USB startup with the FAT32 trial. USB HOST ERROR occurs
before any filesystem reads. After USB OFF - UNPLUG, disconnect the splitter
and record the signed HOST CODE and stage. A timeout distinguishes NO USB
SIGNAL from NO DISK READY. Startup errors stay visible for about 60 seconds.

The RAM candidate requires the existing MBOOT/PROBE.BIN pattern. It checks
the first 16 visible .fwsc or .fws files in MBOOT/FM1 in directory order,
then sorts those names without regard to ASCII case. Eight rows scroll with
OCT buttons. A plus after the count means there were additional files.
Copy original packages without renaming. CHECK.FWS remains supported.
The reader checks VFAT sequence numbers and short-name checksums. It skips
broken name chains, dot files, hidden and system files, and subdirectories.
The limit applies before package validation. A read error discards the list.

Names and versions come from filenames. The package ID is shown separately.
The list shows up to 18 characters and details show up to 60, abbreviating
the middle of longer names. Unsupported characters appear as question marks.
Files with identical stems can appear twice. Use PLAY to check the extension.
The SMK display trial and separate CHECK.FWS tools are unchanged.

The screen shows a snapshot after USB shutdown. OCT− and OCT+ move the
selection. PLAY displays the file name, the package ID if accepted, and
the check result. A question mark before a filename flags an error. Underscores appear as dashes on the display. REC goes back or exits.
The browser exits after about 60 seconds of inactivity. READ OK means the
package passed the current header, model, size and flash payload checksum
checks. For Shrub-style packages, RESOURCE CRC OK indicates the reader
also checked res.bin (type 101) and any following crcs.bin (type 102).
Only these ordered resource layouts are supported. No resource addresses
are applied. Installer data and separately downloaded samples are outside
these checks. READ OK does not establish authenticity, bootability or safe installation.
No file is launched. The separate 0.8 emulator menu still uses simulated names.

## Build and review

The manual diagnostic workflow pins m-apps, m-bootloader and MODD. The m-apps runtime supplies the entry, stacks, zero initialisation, clock setup, watchdog, reset, keys and panel drivers. The C USB adapter uses MODD. The separate 0.6 LCD object is still compile-checked and is excluded from the RAM link. The new memory check uses the kit slot 0x01C30000 to below 0x01C7F000 with the log above it. The earlier MODD boot area is a different layout.

Use bash ram/test.sh and python3 ram/test_verify.py /path/to/m-bootloader for local checks. The workflow also runs build.sh, check-host.sh and ram/build.sh with isolated Linux checkouts. The final check reads linker symbols and the APP1 trailer. Inspect all maps for unexpected sections, DMA placement and write paths, and verify actual stack use, timeout behaviour and USB handover before any hardware trial. The symbol checks alone cannot prove absence of writes or successful recovery. Do not distribute the private candidates without a licence and source review.

## Read-only USB snapshot comparison (FM-1 RAM browser)

After the normal powered USB handover and PROBE.BIN check, a file named
MBOOT/SKTEST.BIN takes priority over the firmware list. Remove or rename it
to browse packages again. The file must be a Slots v1 snapshot for this
model and flash chip. Keep snapshots private. The comparison validates
the header, sector map, length, FAT chain termination and payload CRC.
It compares each of the 251 sectors from 0x04 through 0xFE, treating
omitted sectors as blank. Boot sectors and 0xFF are outside this scope.

A valid file may differ after normal use. The screen reports the number of
differing sectors and the first sector in hexadecimal. This check neither
writes nor runs the snapshot and cannot certify a restore. Disconnect the
splitter when USB OFF - UNPLUG appears. REC exits or wait 60 seconds.

## Separate FM-1 USB write trial

Only friendlytrial.app has this test. It can change a USB disk. Use a backed-up
test drive with no irreplaceable data. The filesystem checks do not prove
absence of cross-linked files on corrupt media. No internal flash writer
is intended. The browser and friendlyfat.app remain read-only.

With the drive mounted on macOS, python3 ram/trial_file.py prepare /Volumes/NAME
creates MBOOT/WRITE22.BIN exclusively. Eject normally. The RAM trial requires
the existing PROBE.BIN, 512-byte sectors, 32 KiB clusters, mirrored FATs,
root cluster 2 and single-cluster root and MBOOT directories. Incompatible
layouts should be inspected offline. Do not reformat to clear an error.

On battery, disconnect the Mac first, attach the powered drive, tap OCT+
and hold PLAY for one second. The trial checks the file and tests cache sync.
Only a current 05 20 00 response to that precheck allows the disposable
file test without sync. The prompt then says NO SYNC - TEST ONLY. Other
precheck errors stop before writing. Deferred errors never enable this mode.

At WRITE 1 MIB? press REC to cancel or release all keys and hold
OCT- for two seconds to authorise 2,048 blocks in WRITE22.BIN. The prompt
expires after about 60 seconds. The trial checks the file again before
writing. Drives that accepted sync must pass a final sync. For the specific
unsupported command response, the trial waits five seconds before reading
all 2,048 blocks back. A delay cannot guarantee persistence. READBACK ONLY
requires a separate check after disconnecting drive power. Never use this
exception for firmware backups or restore operations.

Leave power connected until USB HOST OFF. Do not retry a failed write.
Disconnect the thumb drive from the powered splitter, remount directly on
the Mac and run python3 ram/trial_file.py verify /Volumes/NAME to compare
all 1,048,576 bytes. No automatic retries or changes to directory entries.

The trial maps exactly 32 clusters. Both FAT copies must agree, with no
repeated or reserved target clusters. A second pass checks the entire
original pattern and map before sending writes. Each block carries its
logical index, so reordering blocks changes the result. The write timer
includes pattern generation and USB transfers. The read timer includes
the byte comparison. Neither includes prechecks, confirmation, sync,
settling time or the independent Mac check. Times are in milliseconds.
