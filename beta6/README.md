# Friendly Groovebox — FM-1 Beta 6
FM-1 only. Install the .fwsc via the established FM-1 M-FLASHER procedure. Keep a backup of Beta 5 and songs before updating; do not initialise storage if SAVES ON is shown. Do not downgrade after saving new custom user presets without a backup, because Beta 6 extends the user preset bank record (legacy records are read by Beta 6).
 
## Changes
- Three songs, six tracks, six patterns per track, 128 steps each, uncompressed existing pattern format unchanged.
- Empty timing-only patterns use compact staging, avoiding full pending records; the pending record queue grows from 8 to 16. Unreferenced blank records may be reused if the pattern pool fills. Nonempty records are not discarded automatically.
- Clearing an already unallocated blank section no longer creates records. More specific pattern-bank errors. 
- HOME + turn K4: clear selected track's notes/locks/automation in patterns A–F. Stop playback and confirm with OCT+. Preserves length, sound and other tracks; no undo for this action. Refuses patterns shared with other songs.
- PRESET browser: hold HOME and turn K1 to reload the saved/default preset; K2 to load factory default; K3 to save current preset edits. Stop playback for saving. Saved custom factory sounds use up to 32 existing user slots, and load automatically when that factory preset is selected in the browser. K2 resets the working sound without deleting the saved custom version; deleting its user slot removes the override. User slots retain the additional effect rack, cleaning, EQ profile and FX3 settings as well as sound parameters and sends; track level/pan, step data and other tracks are not replaced. Global FX settings remain global.
- Reverse grains use six active tracks and half the previous sample resolution (same window duration). Delay maximum is now about 1.115 s, rather than 1.434 s at 44.1 kHz. No change to preset bank, voice allocation, or song capacity.
- Startup says BETA 6.
 
## Validation
Host test suite exercises the reported empty-track clear/repeated resize and switch issue, all six tracks with stacked FX and 128 steps, three songs, live section switching and timing, persistent bank and interrupted saves, custom/factory preset roundtrip and legacy user bank migration. Actual device audio and new user-preset flash persistence need confirmation on physical FM-1.
