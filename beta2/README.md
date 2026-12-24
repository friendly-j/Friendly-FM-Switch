# Friendly Groovebox FM-1 Beta 2
Physical beta, not a stable release. Only FM-1; use the supplied .fwsc with M-UPGRADE.

## One-time storage initialization
The application does not erase data automatically. For a device reporting RAM ONLY:
1. Stop playback. Hold LFO for 1.5 seconds, entering FULL.
2. Hold HOME to open MENU. Turn ALGORITHM to SYSTEM. Turn PRESETS to INIT STORAGE.
3. Press OCT+ to open the ERASE ALL USER DATA dialog. OCT- cancels. Press OCT+ again to confirm.
4. Keep power connected until reboot. It clears old songs, samples, user presets and settings in the 98 supported user sectors; it does not touch bootloader, application, calibration, OTA staging, pairing or key/mac.
5. Startup should now report SAVES ON. If INIT FAILED or UNKNOWN FLASH ID appears, stop and report it. No reset is available on unrecognized chips. On an already writable bank the format action refuses; do not erase again for firmware upgrades.

## Saving
Keep MENU > SYSTEM > RESTORE LAST ON. The default session automatically saves after the transport stops and editing becomes idle for two seconds; later changes can wait up to 20 seconds. Wait about 25 seconds before switching off. Save explicit projects (SAVE > PROJECT, stop first) for independent songs. LIVE/FULL and favourites filter are saved with global settings. Physical master volume is determined by the actual pot. Test an initial small song, power off and reload before filling all three slots.

## ACCOUSTIC kit
The application image has too little free flash to embed 74 KiB of samples. Included is the exact previously prepared eight-zone CC0 Live Room soundbank (Accoustic.bank), for one-time install into a user sample slot. The firmware recognises its internal name LIVEROOM and offers ACCOUSTIC and five room variations under DRUM presets. The sounds fall back to the built-in dry kit until installation. One of two user sample slots is consumed; the other stays available. No external audio downloads are needed.
After storage initialization and SAVES ON, connect only the FM-1 by USB, stop playback, close other MIDI apps. In Terminal in the extracted folder:
    python3 -m venv .venv
    .venv/bin/python -m pip install mido python-rtmidi
    .venv/bin/python acoustic.py
Choose the empty-slot upload as prompted. Keep power connected. Select ACCOUSTIC again after completion. The script validates the sample bank, checks slot capacity and refuses to erase a populated slot. See SAMPLE-CREDITS.txt.
