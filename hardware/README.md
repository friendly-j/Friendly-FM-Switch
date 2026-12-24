# Friendly Groovebox E6.3 • FM-1 playback trial

Experimental FM-1 only. No physical unit has verified this package. Do not use on SMK hardware. Test the raw app.bin in an emulator first. The .fwsc is a firmware update. Installing replaces firmware and can still lose data or require recovery. Do not install on a unit containing anything you need to keep. Use only a spare FM-1 with a known working update and recovery route, a matching previous firmware package and verified backups. Older MIDI song exports alone do not cover samples or all device data.

The trial does not load your flash projects or user samples. The running application refuses flash writes outside the updater staging area. Update staging cleanup can still occur at startup. The separate upstream installer replaces the application and can clear update records. This is not a reversible live preview.

Look for E6.3 FM-1 RAM ONLY on the boot screen. Treat everything as temporary. Start with a new session. Avoid sample uploads or importing projects. Use short patterns first. There are 24 populated 64-step halves shared across the session, including hidden notes. Do not use this trial to assess full song capacity.

1. Start at low volume. Check screen, master level, buttons and pads. Hold LFO for 1.5 seconds to toggle LIVE/FULL.
2. Play a short drum loop, then browse presets on a second track slowly and then quickly. Listen for dropouts. Stop if the display freezes.
3. On Home test A through F and back using K3. With K4 try 16, 80, 128 and back to 16. Keep most sections empty.
4. From LIVE SEQ Notes press SEQ again. Add A and B with K1/K2, set repeats with K3, and test PLAY and STOP. Disable REC and FULL SONG first.
5. Record the preset, track, playback state and screen photo for any error. Assume the session is lost on power-off.

Source and build instructions are in the associated commit on codex/groove-three-songs. The workflow pins the Sillage source. Apply groove/apply.py, six/apply.py and hardware/ram.py in that order to a clean checkout.


## E6.3 live editing

On LIVE Home K3 selects a pattern for the selected track at the next step. K4 adjusts its length while playing. In ARRANGE an override lasts to the next programmed pass. A change within the final two sixteenth notes can land on the next boundary. The current pass keeps its established duration. The arrangement list is unchanged.

Try A to F and back during ordinary playback on all six tracks. Turn K4 through 64, 65, 80, 119 and 128, then down again. Empty patterns stay silent. The 24 populated half-pattern limit still applies.

## E6.3 capacity

This FM-1 trial repurposes three inactive project buffers for live patterns. It has one temporary project slot and no persistent saves. The three-song flash build is separate and unchanged. All six tracks can use two fully populated 128-step patterns each, or share the same 24 halves across A–F. Empty halves cost no note records. Shortening a pattern preserves hidden notes. Explicitly clearing notes removes their stored pitches as well. Test switching A and B under playback after adding FX to track 6 then track 5. If using all 24 halves, remove notes from a half before adding more. A reset loses the session.

## E6.3 switching and FX tests

During forward playback switching between two 128-step patterns on Home keeps the next step in the correct half of the destination. This includes changes at 64/65 and 128/1. Shorter patterns and the arrangement editor have separate launch rules.

The host stress test rotates through all 15 pairs of A–F, with two dense patterns per track in each session. It checks all six lanes after each simulated step. Separate tests run the mixer continuously at 120, 149 and 240 BPM with the track FX enabled. The last run uses four notes per step and rotates through the ten alternative inserts with gate and stutter. These tests cover the simulated mixer and timing logic. They cannot check physical CPU deadlines or listening quality.

To check the transition in an emulator, make A and B 128 steps long with easily distinguishable hits at 1 and 65. Switch A to B during the first half, then return to A during the second. Check that step 65 happens on time. Start at low volume with moderate FX values.
