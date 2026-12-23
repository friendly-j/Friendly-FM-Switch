# Friendly Groove • six-section capacity experiment

![Eight tracks, Chorus selected](fm1-chorus.png)

This is an isolated storage and playback experiment. Do not install it. Bank IDs, record lengths and checksums differ from the test firmware. A new bank could reuse sectors containing old projects. The host guard is intentional. The Actions size probe stops before firmware packaging.

## Results and boundaries

* A–F share six eight-byte names per project. K3 selects a section on the current track. Shift + K3 invokes the name editor. K4 resizes while stopped. Empty slots are created while stopped.
* A pair of 64-step records forms each 128-step section. Each stores 8 header bytes, 576 note bytes, 48 microtiming bytes and 8 bytes for two automation or lock events. The third event is rejected by the normal input path. This is a substantial reduction from the original automation capacity.
* Six 640-byte records fill the 3,840-byte payload of a sector. Sixteen active sectors plus four rotation sectors use the existing 80 KiB bank. This is one shared pool across projects. A full project leaves no unallocated patterns. No sample slots were reassigned.
* The host tests fill every step with a four-note chord, flush and rescan the bank, check every note, reload names, resize the last half, launch during playback and verify the native scene and song mechanisms. The song test uses six full sections in sequence. It does not validate arbitrary arrangements, mixed lengths or power loss.
* Pending work includes migration, handling full banks and alternate editing paths, restoring live resizing, automation capacity, a named song editor, duplicate, undo and clearing shortcuts. Physical device timing and flash safety are unverified.

## Reproduce

In a disposable checkout of lelacnoir-lab/Sillage at c8c65afbbe1fd0b159a6b2cebef59c7569a4928b alongside the groove and six directories, run

```sh
python3 ../groove/apply.py
python3 ../six/apply.py
CC=clang GROOVE_CAPTURE=1 bash ../six/test.sh
python3 ../groove/frame.py *-chorus.rgb565
```

GPL-3.0-only. See the parent overlay for upstream credits and licences.
