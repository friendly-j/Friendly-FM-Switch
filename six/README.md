# Friendly Groovebox • E7 emulator test

![Friendly Groovebox](../groove/fm1-boot.png)

![Six-track LIVE overview with CHORUS selected](fm1-chorus.png)

**Emulator only. Never flash these files to hardware.** Use a fresh empty emulator profile for each model. Load the matching .fwsc or use the app.bin for a raw application loader. Storage depends on emulator support for flash. Preserve your existing profile separately. The layout overlaps user samples and old pattern storage. Installing it on a populated unit could destroy data. The existing test firmware uses a different bank format.

## E7 playback and storage

Use a fresh emulator with writable, persistent flash. Test a short project in each of slots 1–3 and reload it after restarting the emulator before spending time on a song. RAM ONLY means the emulator cannot use the full bank. Do not overwrite a previous profile. This build has no automatic migration.

K3 changes the selected track on the next step during normal playback. Two forward 128-step patterns stay in phase. K4 adjusts the length from 1 to 128 during playback. A LIVE arrangement override normally lasts until the next programmed pass. Empty patterns created live keep their timing in memory until stopped. Newly edited note data uses eight temporary 64-step records. Stop and save between recording batches. Existing saved patterns can play from the full bank.

## Storage checks

Sample erase, upload and finalisation commands now check physical slot availability. The flash build scans all 40 bank sectors before enabling persistence. An unknown nonempty sector, unreadable bank, invalid committed checksum or occupied SMK stock marker switches off persistent storage. Preserve the original profile if RAM ONLY appears. There is no automatic conversion or repair. New writes put an eight-byte pending marker in the unused header page before writing the payload. The committed header still goes last. Intact E5 bank records remain readable. An interrupted older write without a marker can block persistence.

Host simulations exercise the bank scanner and interrupted page writes. Physical flash behaviour, updater writes and the actual hardware layout remain unverified.

## E5 LIVE arrangement

From LIVE SEQ Notes press SEQ again. Stop playback, turn REC off and switch FULL SONG off. Each song stores 32 rows referencing your existing A–F sections. Editing the music changes every use of that section. Each pass lasts as long as the longest active track in that section. Shorter tracks cycle. The time at the top estimates one complete arrangement.

- K1 selects a row or + ADD. Turn K2 to create A, then choose A–F.
- K3 selects 1–16 passes. K4 selects an action. OCT+ applies it immediately.
- INSERT adds A before the selected row. COPY duplicates the row after it. UP and DOWN move it. DELETE removes the row, keeping the music. LOOP and ONCE set playback for the arrangement.
- PLAY starts at the selected row. During arrangement playback use K1 then OCT+ to jump after the current pass. Stop before editing. Save the project to keep changes.
- FULL retains independent track lists. The LIVE arrangement uses the same launch queues and stores only 33 bytes per song in existing project space.

## Saved-song export over MIDI

Use only with a compatible flash-backed emulator that exposes SysEx MIDI ports. Stop playback, save projects and wait for writes to finish. Leave the controls alone during export. The companion reads saved slots and all 36 pattern blocks. It checks the model, payload checksums and directory consistency before creating a new data-only file. This file excludes system firmware, user samples, custom presets, unsaved edits and settings. Keep a full snapshot separately. Never load this file as firmware.

With Python 3, install mido and python-rtmidi in a virtual environment. Keep songs.py and backup.py together.

```sh
python3 -c "import mido; print(mido.get_input_names(), mido.get_output_names())"
python3 songs.py fm1 "MIDI input name" "MIDI output name" songs-data.bin
```

Use smk37 for the Pro. RAM ONLY mode cannot export. Legacy backup PUT is disabled because it could restore an incomplete bank. The automated recovery test reconstructs a bank from firmware replies and boots a new host simulator process. Real USB transport and hardware recovery remain unverified.

## Offline backup for emulator exports

Use Python 3 with an existing 1 MiB plaintext emulator flash dump containing a saved song and E-series pattern bank. Use fm1 or smk37 for the Pro. Keep private backups secure. They include the entire flash image. No hardware access or firmware installation is performed.

```sh
python3 backup.py backup fm1 session.bin music.fgb
python3 backup.py restore fm1 music.fgb recovered.bin
```

Restoration creates a new file, never overwrites an existing one and requires the matching model. Only use the result in a compatible emulator. This requires flash export and import support and cannot recover RAM ONLY sessions. The tool rejects unknown or damaged sectors including incomplete writes. Keep the original export.

## E4 manual effects and instrument controls

REC defaults to notes only. Manual sound settings follow the track across sections using the same sound. Loading a new preset or recalling a different sound can still change them. Existing FX and instrument events are bypassed by default. Note gate locks still play.

In FULL, open SEQ > AUTOMATION on the selected track. K1 left returns to the top row. K3 right enables FX AUTO for this track. With REC armed and playback running, supported knobs such as distortion, chorus, delay, reverb and envelope controls write events. K2 controls playback for the current half. New events enable playback. The second FX page, quick EQ and noise reduction stay manual. K3 left restores manual values. Entering LIVE, loading or starting a song project switches FX AUTO off on all tracks without erasing events.

To remove automation, stop playback and select the correct 64-step half. On the Automation top row turn K4 right and press OCT+ twice to confirm. CLEAR removes events and parameter locks, including gate locks, from this half only. Notes remain. Use K3 left instead to bypass without deleting.

## E4 temporary memory

If a pattern change shows RAM ONLY, the emulator has no usable flash. All six tracks can navigate A–F and set 1–128 steps. Eight populated 64-step halves fit across the session. Empty halves only need timing data. Hidden notes still count. Paired edits require two free halves. Save As is disabled and closing or restarting can lose the session. The full capacity below requires working flash.

## Capacity

Three independently created songs can occupy the shared bank simultaneously. Six active tracks per song each have six named sections A–F of up to 128 steps. The six labels (up to eight bytes each) belong to the song. The notes are independent per track.

K3 selects a section, Shift + K3 opens its name editor and K4 sets the length in LIVE. A new section needs two free records and can be created while playing. The underlying audio tables keep eight entries for compatibility. Selection, note input and sequencer ticks are limited to six. Some secondary screens and editor protocols still assume the old track and slot counts.

The bank always allocates 216 fixed records. Every record contains 8 header bytes, 576 bytes for 64 nine-byte steps, 48 bytes of microtiming, and 8 bytes for two automation events or locks. The same space is available whether steps are silent or contain four notes. There is no additional content-dependent compression. A third event in a half is refused. The 64-event original format would require 58 sectors with four rotation sectors, versus 40 here.

36 sectors × 6 records × 640 bytes = 135 KiB of payload. Four spare sectors and 256 header bytes per active sector bring the bank footprint to 160 KiB.

| Device | Proposed bank extension | Remaining user sample allocation |
| --- | --- | --- |
| FM-1 | 0xC8000–0xDBFFF, former USR3 | Two 80 KiB slots |
| SMK-37 Pro | 0xB0000–0xBAFFF plus 0xCD000–0xD5FFF | One 44 KiB slot |

These are gross allocations before sample headers. Physical sector ownership, update behaviour and sample importer compatibility require device validation. No changes to factory recordings are needed.

## Controls

![Six named sections](fm1-sections.png)

Use HOME as the modifier on FM-1 or KNOB BANK on SMK-37 Pro. Hold LFO for 1.5 seconds to switch LIVE and FULL.

Stop and save to persist changes. FULL SEQ Sections uses K3 for section and K4 for length. The Steps page uses K1 for length and no longer cycles irregular meters below step one.

On SEQ Notes, stop playback and hold the modifier while turning a knob.

| Knob | Left | Right |
| --- | --- | --- |
| K1 | Clear selected drum lane in this half | Double the selected track’s section from 1–64 to 2–128 steps |
| K2 | First half | Second half if linked |
| K3 | Undo | Redo |
| K4 | Copy selected drum lane | Merge into selected drum lane |

Copy rhythm works within the active portion of one 64-step half. Lengthen a shorter destination before merging. Existing hits and destination sounds remain. Timing on shared steps belongs to the destination. Swing stays with the track.

Doubling can replace hidden steps. It refuses excess or hidden locks. The SEQ layer’s F5 hold command clears both halves of the selected track’s current section. Undo these section edits on the same track and section. Physical key gestures still need device testing.

## Reusing space

Load a different song first. Delete the unwanted slot, then use SAVE > PATTERNS > CLEAR UNUSED while stopped. This removes ALL unreferenced patterns including loose ones. The simulator verifies reuse of 72 records from a deleted full song while retaining the other two songs.

## Test evidence

Simulator tests cover live length changes across step 64, drum lane merging, clearing and doubling 17 to 34, 34 to 68 and 64 to 128 steps, including undo and redo. See the Friendly Groovebox E4 workflow for current results.

The host harness exercises both panels with simulated storage, address and undefined-behaviour sanitizers. It fills all 13,824 steps with 55,296 notes and 432 locks, flushes and rescans the bank, checks names and notes, and exercises playback, scenes and the native song loop. A separate run creates 108 patterns through K3/K4 and writes distinct boundary notes, changes only the last step of song 2 track 6 section F and checks all songs again. It simulates loss of the final commit header once per chunk and checks fallback. This does not simulate physical timing, flash wear or all power loss cases.

Pending work includes hardware migration and device export/restore, alternate edit paths and recovery of orphaned records, the named arrangement editor, whole-track copying and melodic rhythm transfer. Save As from a saved song to an empty slot now copies every listed pattern. Save first, duplicate, then edit the copy. Earlier edits may already be saved to the source by autosave. Switching to an occupied destination is refused. A failed write can leave unreferenced records. The simulator duplicates a full song twice, edits track 6 section F step 128 separately in each copy, writes a temporary simulator snapshot and verifies boundary notes across all 216 records in a fresh process. A separate run fails the twentieth simulated program operation during duplication and checks the destination stays empty and the source last note remains readable. This snapshot is only a test fixture. It does not provide a device backup.

## Reproduce

In a disposable checkout of lelacnoir-lab/Sillage at c8c65afbbe1fd0b159a6b2cebef59c7569a4928b alongside the groove and six directories, run

```sh
python3 ../groove/apply.py
python3 ../six/apply.py
CC=clang GROOVE_CAPTURE=1 bash ../six/test.sh
python3 ../groove/frame.py *-chorus.rgb565
```

GPL-3.0-only. See the parent overlay for credits and licences.
