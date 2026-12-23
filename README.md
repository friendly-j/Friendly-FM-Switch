# Friendly Groovebox

![Friendly Groovebox](groove/fm1-boot.png)

[Current E4 emulator builds, controls and backup instructions](six/README.md) for FM-1 and SMK-37 Pro. **Emulator only. Do not install on hardware.** This branch also contains the independent switcher project below.

# Friendly FM Switch

The [0.9 FM-1 RAM diagnostic](ram/README.md) adds a read-only FAT32 file browser for engineering review. Hardware testing is pending.

See [0.8 emulator preview](emu/README.md) for the FM-1 menu and emulator controls.

Read-only powered USB hub project for the FM-1 and SMK-37 Pro. No installer or flashable image is included.

## Try it
Open simulator.html offline for the 0.3 interface demonstration. For the current library tests run `python3 selftest.py` on a computer with Python 3 and a C compiler. See DIAGNOSTICS.md for the optional FAT32 drive test. Do not flash PROBE.BIN. It is a test pattern.

## Build
Run the manual workflow under Actions → Friendly FM Switch diagnostics → Run workflow. No automatic runs on pushes. The standard Linux job has an eight-minute timeout. Artifacts expire after one day. Verify your included minutes and budget before starting. No account billing settings are changed by the project.

Locally, use Linux x86-64 and the verified compiler release specified in .github/workflows/diagnostic.yml. Set TOOLCHAIN to its extracted directory and run bash ./build.sh. Both build/FM1/switch.a and build/SMK37/switch.a are static libraries. Rust is not needed for this C milestone. Rust integration with m-bootloader and m-apps is pending.

## What was verified
The Linux host tests cover the two board guards, wrong-board rejection, mock hub, interrupted reads and synthetic packages. The shared C code and target guards compile with pi32v2 LLVM 23.1.6-2 for R3. Each archive has 2,748 bytes of object text before final linking. That excludes platform code, runtime, buffers and stack. Bootloader fit is unknown.

target.h expects an already selected USB volume, a sector callback, hardware metadata and 32 KiB scratch RAM. Provide memset at link time. The separate MODD integration example is a draft. USB controller startup, hub enumeration on real hardware, board display, linker placement, recovery and installation remain unverified. The SMK family heuristics cannot distinguish all variants. No writes are authorised by a model match.

## FM-1 USB host integration preview

The manual build now checks a separate FM-1 host object using [MODD](https://github.com/DimmKirr/modd/tree/33cf22366b64c856fd980e3b3e711d246e40e312) at the linked revision. The object is excluded from both library archives. The adapter includes GPL-3.0-only code when compiled. No upstream driver sources are copied into this repository.

Run `python3 selftest.py /path/to/modd` for the simulated mass storage command tests. Run `bash check-host.sh /path/to/modd` for a freestanding 32-bit Clang intermediate-code check. Set TOOLCHAIN as above for the actual pi32v2 object build. The symbol check detects named write helpers left in optimised code. It cannot rule out inlined writes or verify electrical behaviour.

The platform must supply trusted FM-1 identification, marker reads, a running clock, watchdog setup, display callbacks and exclusive USB access. The adapter checks the profile before USB startup and turns off the controller after success or failure. It is single-use per boot until repeat initialisation is verified. The SMK-37 Pro needs separate platform validation. No boot entry, linked image or installer is provided.

## 0.6 preview · FM-1 diagnostic screen

The FM-1-only entry function in fm1_screen.c expects an independently verified board, an active timer and watchdog, exclusive LCD and USB access, and platform-supplied metadata and time callbacks. It rejects mismatched markers before panel setup. It streams 240 RGB565 pixels at a time to the panel, using a 480-byte scanline. Screen, probe and scratch buffers together are limited to 34 KiB at compile time. A panel timeout during initialisation prevents USB startup. A later panel fault suppresses further display transfers while the USB check finishes and detaches.

Run bash build.sh before the target version of check-host.sh. The manual workflow does this and reports an object subtotal against the pinned MODD boot region of 80 KiB. This comparison excludes startup, runtime, stack, alignment and linker placement. It does not establish fit in any other bootloader. The screen object stays outside the downloadable libraries.

The local selftest includes a simulated LCD transport. Hardware appearance, timing, recovery and the real splitter still need verification. No bootable output is produced.

## 0.7 RAM integration

See [RAM build and review notes](ram/README.md). These separate targets are for review only. The manual workflow now builds RAM candidates alongside the earlier libraries.
