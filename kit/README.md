# Friendly Firmware Development Kit

Start a new FM-1 idea here. This private branch includes the Switch source at [f078dce](https://github.com/friendly-j/Friendly-FM-Switch/commit/f078dce2498a5460a9cac710f75f668dd7001e64) and a small desktop-tested menu. It contains no ready-to-install synth. The root README records older Switch milestones. Read [hardware findings](HARDWARE.md) before planning a device test.

## Start a new chat

> My project is [idea] for [device]. Read kit/README.md and kit/HARDWARE.md on the firmware-kit branch of friendly-j/Friendly-FM-Switch via GitHub. Start a separate project branch from the kit. Reuse the relevant modules and run bash kit/test.sh first. Keep the first prototype on the computer. Preserve my installed firmware, bootloader, calibration and saves. Explain what still needs physical verification before asking for a hardware test.

## Run without connecting an instrument

From a checkout of this branch, with Bash, Python 3 and a C11 compiler supporting AddressSanitizer and UBSan, run

```sh
bash kit/test.sh
```

The script builds [the menu test](test.c) in a temporary directory, runs [RAM simulations](../ram/test.sh) and checks synthetic packages with [selftest.py](../selftest.py). The RAM tests use the local build directory. No instrument, thumb drive, credentials or downloaded firmware required.

## Adapt the example

Edit [menu.c](menu.c) and its test together. OCT switches between two pages. PLAY toggles a shared flag. REC exits. Held keys and chords require a fresh release. The example renders on change, exits after 3,000 ticks and has no storage or audio calls. The simulated screen accepts 15 rows of up to 20 characters.

For a target port, follow [startup.c](../ram/startup.c) and [main.rs](../ram/main.rs). The Rust bridge checks the board, clock, flash ID and markers before opening the panel. Its tick feeds the watchdog, waits roughly 10 ms and reads key bits 1, 2, 4 and 8 for OCT−, OCT+, PLAY and REC. Negative results signal failure. Use a separate target with the friendly_start configuration in [extra.mk](../ram/extra.mk), linking the menu instead of startup.o. Add a dedicated image profile and tests in [verify.py](../ram/verify.py) before device use. The existing workflow builds the original diagnostics only. The menu has no target image yet.

## Pick only what the new app needs

| Goal | Source and limits |
| --- | --- |
| Screen and input | [Panel test](../ram/startup_test.c) and the bridge above. No USB host required. |
| Preview | [FM1-EMU build](../emu/build.sh) exercises the Switch preview. Replace its UI for a new app. Emulator success covers neither physical USB nor audio timing. |
| USB reader | [Handover](../ram/detect.c), [host](../fm1_host.c), [FAT32](../probe.c), [long names](../vfat.inc), [catalogue](../library.c). Keep matching build flags across objects. |
| Backup research | [Slot checks](../slotcheck.py) and [comparison](../ram/compare.inc). Exclude the experimental USB writer from normal apps. |
| New synth or effect | Plan audio I/O, DSP, MIDI, timing and persistence independently. This starter provides controls and diagnostics. |

## Reproduce the toolchain

Use [diagnostic.yml](../.github/workflows/diagnostic.yml) for exact revisions of MODD, m-apps, m-bootloader, FM1-EMU and Linux pi32v2 LLVM, including the compiler checksum. [ram/build.sh](../ram/build.sh) modifies disposable dependency checkouts. Keep them separate from upstream working copies. The workflow listens for pushes to codex/fm1-usb-host and manual runs. Retain upstream attribution and SPDX headers.

For each project, record the tested commit, device variant, test input, observed output, persistent changes and next unresolved question in its own branch. Keep backups, device identifiers and user content outside Git. The kit snapshot does not automatically follow Switch changes.
