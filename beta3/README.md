# Friendly Groovebox FM-1 Beta 3

Physical beta for FM-1 only. Update using the supplied `.fwsc` and your working updater. Do not select a full flash erase or run INIT STORAGE again. Beta 3 retains the Beta 2 storage layout, projects, favourites, and sample-bank format. It does not automatically erase old data.

## Save crash fixes

The pending pattern-bank commit marker was a const pointer in flash, passed to a program routine that switches off flash-mapped reads. This violated the HAL's RAM-source contract and can explain a hardware-only reset while saving notes. All application storage programs now stage each page in dedicated RAM before programming. Erases and programs service the watchdog; an incomplete known pending marker/header can be ignored while the prior committed copy remains readable. Unknown data and damaged valid-header payloads still block storage instead of being silently erased. A failed track keep now blocks autosave rather than reporting success.

Autosave includes rack effects, noise reduction, Auto EQ, pad accent and linked-pattern metadata in its change signature, which were previously absent. SESSION SAVED appears only after a successful commit and readback. AUTOSAVE FAILED indicates the session was not saved.

## First physical test

1. Upgrade Beta 2 to Beta 3, without erasing data. Check that the splash says SAVES ON. If RAM ONLY appears, note the reason (FLASH ID, BANK CHECK, or OBJECT CHECK). Do not initialise or format; send the message for diagnosis.
2. With playback stopped, select a new test song, change an instrument and BPM, add several steps, and adjust FX. Use SAVE > PROJECT to save to an unused slot. Wait for SAVED or any error.
3. Check that MENU > SYSTEM > RESTORE LAST is ON. Wait for SESSION SAVED; after another edit allow up to about 25 seconds with no notes playing. Power off and on, check the session, and manually load the saved project.
4. Play two tracks with ACCOUSTIC and stacked effects, then stop. Wait for SESSION SAVED and verify after power cycling. Continue to all six tracks and pattern changes only once the small test succeeds.

A crash deliberately skips automatic restoration for that boot; a successfully saved named project should still load manually.

## ACCOUSTIC kit

Existing installed samples stay in their USR slot. If not yet installed, the bundled Accoustic.bank and acoustic.py are unchanged from Beta 2. With SAVES ON, playback stopped, only the FM-1 connected via USB, and other MIDI apps closed, run from the extracted folder:

    python3 -m venv .venv
    .venv/bin/python -m pip install mido python-rtmidi
    .venv/bin/python acoustic.py

The script verifies the included CC0 data, selects an empty slot, asks for confirmation and verifies the result. It will not overwrite a populated slot. If already installed, do not upload again.

The host tests exercise simulated storage, actual autosave scheduling and the exact application staging routine with a model that rejects non-RAM sources. The target compiler checks memory bounds and update-package identity. These are not a substitute for a real FM-1 power-cycle/flash test.
