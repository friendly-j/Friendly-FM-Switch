# Friendly Groovebox Beta 7.4 — FM-1
Install with M-FLASHER after backing up projects. FM-1 only; no factory reset.
- PRESET browser K4 ENG: ALL, ANALOG, DRUM, DRUM-X, FM6, LOFI, NOISE, OMNI, PHASE, SAMPLE, SLICE, TRIO, VOICE, WAVETABLE. Stable engine and preset IDs preserved.
- HOME second control strip PAN K4 moves between L (hard left), C (centre) and R (hard right). Fine pan remains in the mixer; existing intermediate positions are preserved until changed. Stereo FX returns may still appear in both channels.
- ARP OFF, HOLD ON: sample piano loops a matched region of its existing decay, while FM6 carriers and OMNI plucks retain a quiet sustained tail. Press the same key again to release; KEY SOLO and ALL still work. Drums/slices retain rhythmic HOLD. Normal non-HOLD attacks are unchanged. Existing sample data unchanged.
- New projects start at 0.0 dB per track, with -4 dB output headroom. Existing saved projects retain their level values and output gain; the trim marker uses existing reserved record space. Nothing is erased.
- 276 factory presets and all 16 OMNI sounds retained. Same six tracks, six patterns of 128 steps, three song slots.
Host tests cover browser direction, pan detents, gain persistence and sustained audio without retrigger, and earlier regressions run in CI. Hardware audition of the loop seam and timing remains necessary.
