# Hardware findings · 22 December 2026

## Observed on the primary orange FM-1

- Skiff 2.8 boots normally after the reported RAM trials. M-Flasher identifies the installed application as Felucca. That label alone cannot identify the exact build.
- Board 1, 1 MiB flash, JEDEC 0x856014, m-bootloader 2.3 and M-Flasher loader 1.3. The user has a full backup. Restoration has not been demonstrated here.
- The ROM RAM path reported 48 MHz LSB. Colour bars, countdown, OCT buttons and return to download mode worked. A missing reply after a jump is inconclusive. Use visible output and logs. Return 40 means timeout in the panel test.
- Powered splitter and 64 GB SanDisk FAT32 drive reported 58,674 MiB. MBOOT/PROBE.BIN matched all 32,768 bytes. The browser listed multiple packages including Skiff and Shrub. Shrub v2.28 displayed RESOURCE CRC OK and READ OK. No app started. A CRC match alone does not establish compatibility or authenticity.
- A slot preview showed 242 sectors. The preview explicitly wrote no backup. Never infer a universal layout from that count.

## USB write investigation

Small disposable 512-byte and 4 KiB trials were reported to persist after reconnecting. The drive rejected the cache sync command with sense 05 20 00. The compatibility experiment accepts only that specific rejection. Live readback alone cannot prove persistence after loss of power.

Trial 22 reached WRITE22.BIN READY, then RECHECK FAILED and NO WRITE SENT. [trial.inc](../ram/trial.inc) combines second-pass validation errors and changed cluster addresses into one result. The root cause is unknown. The 1 MiB write and its speed remain unverified.

If resuming this investigation, first simulate and distinguish probe failure, transport error, deadline, FAT chain mismatch, pattern mismatch and changed addresses. Record stage, return code and failing block. Preserve both checks. Verify the original drive contents before another write. The [mock transport](../ram/trial_test.c) exercises failure paths without touching physical media.

## Boundaries for future work

- Keep the second FM-1 running M-PYRE and its custom samples untouched. The white SMK-37 Pro has a separate backup. Its family display target and synthetic tests do not demonstrate hardware support. Elite remains unverified.
- Distinguish RAM .app diagnostics, emulator .fwsc previews and installable packages. A RAM app can still write storage. Inspect what is linked. Never arm USB host while physically connected to the computer.
- The existing image verifier checks APP1, board tag, CRC, entry at 0x01C30000, memory layout and stack boundaries. Preserve those checks. Addresses are specific to this runtime.
- No full firmware switch, flash installer, save migration, standalone boot from USB or recovery after interrupted installation has been demonstrated. Before any persistent change, verify the exact unit, independent backup and recovery path, and agree on the operation with the owner.
