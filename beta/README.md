# Friendly Groovebox – FM-1 physical beta 1

**Test firmware, not a stable release. FM-1 only.** SMK-37 development is paused.

The six-track build stores three songs with six independent 128-step sections per track (108 track-patterns; 13,824 step positions overall). This carries over E7's playback, arrangement, preset, effects, undo, copy rhythm and section functions. Two user sample slots remain; the third former slot is reserved for the enlarged pattern bank. Parameter pictograms are disabled to make room, but their text labels and controls remain.

## Before installing

- Use a spare FM-1, with a fully backed-up data image or a device whose existing data you can afford to lose. Have a known-good matching FM-1 rollback firmware and M-UPGRADE ready. The update package/bootloader is not the application storage guard. Do not install over irreplaceable songs or samples.
- This build uses a different bank layout from earlier Friendly Groovebox, Skiff and stock versions. Back up first; do not assume old song backups can be restored directly. Do not erase or format just to run this beta.
- Install only the FM-1 .fwsc through the standard updater. The app.bin is for raw emulator/developer use, not the normal updater.
- Splash reports SAVES ON or RAM ONLY. If the bank has foreign data, an unknown flash ID, or an unreadable object pair, saves are disabled. In RAM ONLY, do not expect the full persistent capacity. The updater remains available for recognized flash chips. Report the status rather than attempting a format. Do not use an old firmware to write the new bank.

## Hardware acceptance

Start with an empty project. Verify sound on all six tracks, A–F–A while playing, steps 1–128 and shortening again, stacked effects, rapid preset browsing, stop/save and reboot. Then test all three slots with 6 × 6 × 128 steps, change pattern on all six tracks, and verify after restart. Stop playback for saves. Verify rollback before public release. Avoid unplugging during any flash/update operation. If any crash, audio loss, bank error or lost saved data occurs, stop testing and report the exact actions.

## Saved song export

The existing songs.py and backup.py export saved songs from the compatible storage format via SysEx. They are data-only tools, not full-device backup tools. Use only after saving and stopping. See six/README.md in the repository for the earlier E7 emulator test matrix and export instructions.

The host tests simulate flash, audio and input; target compilation checks bounds and installer identity. Neither establishes that actual hardware flash and rollback work. Physical beta results are still needed.
