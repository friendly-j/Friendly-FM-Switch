# Friendly Groovebox E6.1 • FM-1 playback trial

Experimental FM-1 only. No physical unit has verified this package. Do not use on SMK hardware. Test the raw app.bin in an emulator first. The .fwsc is a firmware update. Installing replaces firmware and can still lose data or require recovery. Do not install on a unit containing anything you need to keep. Use only a spare FM-1 with a known working update and recovery route, a matching previous firmware package and verified backups. Older MIDI song exports alone do not cover samples or all device data.

The trial does not load your flash projects or user samples. The running application refuses flash writes outside the updater staging area. Update staging cleanup can still occur at startup. The separate upstream installer replaces the application and can clear update records. This is not a reversible live preview.

Look for E6.1 FM-1 RAM ONLY on the boot screen. Treat everything as temporary. Start with a new session. Avoid sample uploads or importing projects. Use short patterns first. There are eight populated 64-step halves shared across the session, including hidden notes. Do not use this trial to assess full song capacity.

1. Start at low volume. Check screen, master level, buttons and pads. Hold LFO for 1.5 seconds to toggle LIVE/FULL.
2. Play a short drum loop, then browse presets on a second track slowly and then quickly. Listen for dropouts. Stop if the display freezes.
3. On Home test A through F and back using K3. With K4 try 16, 80, 128 and back to 16. Keep most sections empty.
4. From LIVE SEQ Notes press SEQ again. Add A and B with K1/K2, set repeats with K3, and test PLAY and STOP. Disable REC and FULL SONG first.
5. Record the preset, track, playback state and screen photo for any error. Assume the session is lost on power-off.

Source and build instructions are in the associated commit on codex/groove-three-songs. The workflow pins the Sillage source. Apply groove/apply.py, six/apply.py and hardware/ram.py in that order to a clean checkout.


## E6.1 live editing

On LIVE Home K3 selects a pattern for the selected track at the next step. K4 adjusts its length while playing. In ARRANGE an override lasts to the next programmed pass. A change within the final two sixteenth notes can land on the next boundary. The current pass keeps its established duration. The arrangement list is unchanged.

Try A to F and back during ordinary playback on all six tracks. Turn K4 through 64, 65, 80, 119 and 128, then down again. Empty patterns stay silent. The eight populated half-pattern limit still applies.
