# Friendly Groovebox FM-1 — Beta 7 OMNI

FM-1 only. Back up songs before flashing; install the .fwsc with M-FLASHER. Do not reset storage. Three song slots, six tracks, six 128-step patterns, all existing effects and other synth engines unchanged.

## OMNI engine
Dedicated fixed-point voice renderer (engine ID 16). Four presets, OMNI CHORD, OMNI HARP, OMNI PURE and OMNI BASS. Dual harp waveform layers, pitch-dependent tone and decay, curved phase-offset shimmer, chord gain and octave bass on the lowest held note, pluck ring-out, existing stereo spread and FX. Normal note/chord input and sequencer work as usual. The original FoMni auto-accompaniment, physical strum plate and separate plate reverb are not imported: Groovebox supplies its own sequencer, effects, polyphony allocation and shared stereo mixer. Exact FoMni chord root and string index are approximated by played pitches. High notes use band-limited waveform tables. Existing Beta 6.2 wavetable patches retain their waveform data for saved songs but are hidden from new browsing.

Waveform data and synthesis concepts from Jan125's Chordian (CC0 1.0) via Charles Vestal's FoMni (GPL-3.0-only). https://github.com/Jan125/pb.chordian and https://github.com/charlesvestal/fm1-fomni/blob/main/firmware/src/dsp/omni.c. Only six single-cycle instrument waveforms in waves.json, no rhythms, music recordings or drum samples. Source and new engine GPL-3.0-only.

## Removed acoustic drums
ACCOUSTIC, ROCK ARENA, DISCO FUNK, JAZZ CLUB, VINTAGE TAPE, BIG 80S and STUDIO DRY hidden; 31,298 built-in sample bytes removed. Prior preset IDs alias the synthesized DRUM KIT; stored STUDIO DRY parameters fall back to STD. Old LIVEROOM user drum slots also fall back to STD. Other user sample slots, piano, SLICE break, and storage layout remain unchanged. No automatic physical flash erase; if the optional LIVEROOM bank was ever uploaded, use remove-acoustic.py after backup (Python mido + python-rtmidi). It asks confirmation and only targets an eight-zone bank named LIVEROOM. The old bank is not included in this release.

## HOLD
ARP page 1: MODE OFF. ARP page 2: K3 HOLD ON. The existing keyboard hold keeps notes after releasing keys; play a new chord to replace, turn HOLD OFF or change tracks to release. Percussive/plucked timbres decay naturally even while held. No extra note state or save format necessary. Existing MIDI sustain functionality remains intact.

Host tests check engine IDs and four sounds, removal and fallback, old song compatibility, six-track playback, saved projects, and keyboard hold. Hardware listening and real-time performance still require physical FM-1 testing.
