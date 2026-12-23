# Friendly Groove • three-song prototype

![Six-track LIVE overview with CHORUS selected](fm1-chorus.png)

**Development experiment only.** The size workflow stops before packaging. The layout overlaps user samples and old pattern storage. Installing it on a populated unit could destroy data. The existing test firmware uses a different bank format.

## Capacity

Three independently created songs can occupy the shared bank simultaneously. Six active tracks per song each have six named sections A–F of up to 128 steps. The six labels (up to eight bytes each) belong to the song. The notes are independent per track.

K3 selects a section, Shift + K3 opens its name editor and K4 sets the length while stopped. A new section needs two free records and is created while stopped. The underlying audio tables keep eight entries for compatibility. Selection, note input and sequencer ticks are limited to six. Some secondary screens and editor protocols still assume the old track and slot counts.

The bank always allocates 216 fixed records. Every record contains 8 header bytes, 576 bytes for 64 nine-byte steps, 48 bytes of microtiming, and 8 bytes for two automation events or locks. The same space is available whether steps are silent or contain four notes. There is no additional content-dependent compression. A third event in a half is refused. The 64-event original format would require 58 sectors with four rotation sectors, versus 40 here.

36 sectors × 6 records × 640 bytes = 135 KiB of payload. Four spare sectors and 256 header bytes per active sector bring the bank footprint to 160 KiB.

| Device | Proposed bank extension | Remaining user sample allocation |
| --- | --- | --- |
| FM-1 | 0xC8000–0xDBFFF, former USR3 | Two 80 KiB slots |
| SMK-37 Pro | 0xB0000–0xBAFFF plus 0xCD000–0xD5FFF | One 44 KiB slot |

These are gross allocations before sample headers. Physical sector ownership, update behaviour and sample importer compatibility require device validation. No changes to factory recordings are needed.

## Test evidence

The host harness exercises both panels with simulated storage, address and undefined-behaviour sanitizers. It fills all 13,824 steps with 55,296 notes and 432 locks, flushes and rescans the bank, checks names and notes, and exercises playback, scenes and the native song loop. A separate run creates 108 patterns through K3/K4 and writes distinct boundary notes, changes only the last step of song 2 track 6 section F and checks all songs again. It simulates loss of the final commit header once per chunk and checks fallback. This does not simulate physical timing, flash wear or all power loss cases.

Pending work includes migration and export/restore, full-bank reclamation after deleting songs, alternate edit paths and save-as isolation, live resizing, the named arrangement editor, duplication, rhythm copying, undo and clearing shortcuts. Only independently created songs were tested. Saving another copy of an existing project can share pattern IDs.

## Reproduce

In a disposable checkout of lelacnoir-lab/Sillage at c8c65afbbe1fd0b159a6b2cebef59c7569a4928b alongside the groove and six directories, run

```sh
python3 ../groove/apply.py
python3 ../six/apply.py
CC=clang GROOVE_CAPTURE=1 bash ../six/test.sh
python3 ../groove/frame.py *-chorus.rgb565
```

GPL-3.0-only. See the parent overlay for credits and licences.
