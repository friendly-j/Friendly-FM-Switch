# Friendly Groovebox FM-1 — Beta 6.2 Omni

FM-1 only. A small update to the Beta 6.1 Clean Demo edition, keeping its save layout, song importer, six tracks, three project slots and existing pattern/preset IDs. Back up saved songs before flashing; do not reset storage. Install the `.fwsc` with M-FLASHER. The start screen identifies BETA 6.2.

Three new factory presets in the WAVETABLE engine:

* OMNI CHORD (KEYS): classic OM-84-style sustained chord waveform.
* OMNI HARP (PLUCKS): the moving, shimmering string waveform; a 3.74 Hz scan morphs the base and modulation wave shapes.
* OMNI PURE (PLUCKS): the simpler, unmodulated harp waveform.

All three are dry by default; add reverb or other FX to taste. Use normal notes/chords, the existing chord keys function, ARP and SEQ. These are instrument presets, not a new chord-strum control mode. The original FoMni shimmer varies with chord root and string position; this first port approximates it with a fixed rate and the existing wavetable modulation/filter/envelope. User sound comparison on the physical FM-1 remains necessary.

The new two banks are generated at build time from four 100-point, single-cycle wave shapes, with DC removed and 16/8 harmonic limits for the existing mip levels. The compact new banks use five unique 128/64-point cycles; the chord shares one frame and the original five banks remain byte-for-byte unchanged. No drum samples, rhythms, songs or FoMni firmware binaries imported. The five original banks and six original WAVETABLE preset IDs are unchanged; the new three are appended. Existing song and custom-preset storage formats are unchanged. No new permanent voice buffers.

## Attribution and licence

Wave shape data: Chordian by Jan125 (https://github.com/Jan125/pb.chordian), CC0 1.0, as imported by Charles Vestal in FoMni (https://github.com/charlesvestal/fm1-fomni). FoMni's source attribution is at https://github.com/charlesvestal/fm1-fomni/blob/main/LICENSING.md. Wave data from `firmware/src/dsp/om_data.h`, Git blob 452a1b3e2da9192b9e5433f8d68b46b6c46ae30d; `waves.json` retains the four source tables. The port's build-time conversion and presets are GPL-3.0-only, as is Friendly Groovebox. No endorsement by Suzuki, M-VAVE, Jan125 or Charles Vestal is implied. Omnichord is a Suzuki trademark.

## Testing

Host tests verify the preset browser, category tags, original preset IDs, dry polyphonic playback, note range, release tails, six-track simultaneous playback, and project save/load. Existing Beta 6.1 regression and separate clean-demo dual-song tests run before release. Physical hardware sound, CPU performance and save retention require user validation.
