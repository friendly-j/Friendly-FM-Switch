# Friendly FM Switch 0.4 • USB diagnostics

This development kit models a powered USB hub and a FAT32 thumb drive for the FM-1 and SMK-37 Pro. It contains no installable firmware. Do not flash any file or rename the data file to MENU.BIN. All tests run on a computer. Nothing here changes your instrument.

## Run the desktop demo

Open Terminal in the unpacked Friendly-FM-Switch folder. On a Mac with Python 3 and the Apple command line tools run:

    python3 selftest.py

The test builds temporary mock packages, runs the shared C diagnostic and removes its temporary files. Expect READ OK for both boards. A second optional command uses selected code from the trusted MODD source checkout described in PROBE.md:

    python3 selftest.py /path/to/modd-main

## Prepare one shared thumb drive

1. Use a spare FAT32 thumb drive with 512-byte logical blocks. Connect the powered hub to the Mac and leave its card slots empty. No formatting tool is included.
2. Copy drive/MBOOT to the drive's top level. If MBOOT already exists, merge only the new files and folders. Never replace an existing folder or overwrite your own files.
3. For each model you want to check, put a **copy** of one original .fwsc package in its corresponding folder and name the copy CHECK.FWS. Do not change the original. Ensure Finder hasn't hidden an extra extension. Both FM-1s use the same read-only test file.
4. Eject, reconnect, and run the following from this unpacked project directory:

    zsh Check-Drive.command

The command builds a local checker with cc and checks mounted volumes containing MBOOT/PROBE.BIN. READ OK means the package identity, directory checksums and flash.bin checksum passed. Missing packages are optional for testing the 32 KiB marker. A successful Mac test does not establish the hub can power a drive or enumerate correctly when the Mac is removed.

| Drive path | Purpose |
|---|---|
| /MBOOT/PROBE.BIN | Included 32 KiB data pattern |
| /MBOOT/FM1/CHECK.FWS | FM-1 package copy |
| /MBOOT/SMK37/CHECK.FWS | SMK-37 Pro package copy |

No original firmware is distributed. The diagnostic handles one file per model and uses FAT short names. The Mac checker reads ordinary files through macOS. The simulated instrument uses the separate FAT32 reader.

## Engineering status

- probe.c and modd_probe.inc handle drive discovery and file reads. PROBE.md documents the underlying 0.2 reader. Set SWITCH_LIBRARY to compile package_scan.
- library.c reads the common 20- and 36-block package prefixes and streams the primary image through CRC16. It skips USR and OTA entries, refuses other extra regions, and rejects primary images extending into reserved ranges. A matching CRC neither authenticates firmware nor proves it will boot.
- diagnostic.inc defines the target-facing diagnostic call. It requires an initialised USB host platform, read-only 8-byte flash metadata callback, synchronous display callback and 32 KiB RAM buffer. The mock implements these boundaries. No erase, programming, or install callbacks exist. The Pro family marker cannot distinguish Elite from Pro. Package names must specify Pro. Missing markers with a recognised flash ID can misidentify an SMK with damaged calibration as an FM-1. This heuristic is for read-only diagnostics only. Never use it as write authorisation.
- The board logic follows m-apps kit/app.rs. Both devices share the probe and package verifier. SMK-37 Pro Bluetooth and calibration begin at 0xC0000. All packages exclude the final key sector from the accepted primary image. The diagnostic never copies the image to hardware.
- The desktop suite mocks USB discovery, lower USB transport, display and flash metadata. The MODD variant compiles the real read-command path. Tests cover 15 storage scenarios, 135 read failures and retries, profile selection, different model directories, package corruption and late disconnects. SKIFF 2.2 and SLOOP 2.8.5 were separately tested with synthetic SMK-37 Pro data. No actual Pro package or instrument was tested.
- The complete on-device build remains pending. See README.md for the cross-compiled libraries. This is C integration source, not a complete pi32v2 toolchain project. It still needs board startup and teardown, USB host mode and display bindings, target linking and size measurement, then physical testing. No internal SD card support or firmware switching is attempted. No USB bootloader fit is assumed.
