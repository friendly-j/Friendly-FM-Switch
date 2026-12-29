# Friendly Groovebox Beta 7.1 — FM-1 Stability

Use M-FLASHER with the `.fwsc`. Back up existing songs first; no storage reset or migration is required. Six tracks, six 128-step patterns, three song slots, all preset IDs and song storage layout kept. FM-1 only.

## HOLD
ARP page 2, K3 HOLD ON. Works with ARP MODE on or off. Each FM-1 key toggles its notes; released latched keys stay illuminated until toggled off. Additional keys build a chord. Disable HOLD or change track/preset/ARP mode to release latched notes. Normal releases, sequencer and MIDI sustain remain distinct. A plucked or percussive sound can decay naturally even with its key latched. Toggling an ARP key off ends its current ARP event; remaining notes resume on the next arp beat. MIDI HOLD retains its existing behavior, not the local keyboard toggle.

## Stability
- 32 temporary 640-byte pattern records, up from 16; this expands the pending bank-edit capacity, not stored song slots. Safe refusal when full. All flash layout unchanged.
- Project screen and panel navigation A–C; out-of-range project name/use/save/load/erase/rename fails safely. USB project response retains an empty fourth position for clients expect existing protocol framing.
- PRO > hold HOME > SYSTEM (Algorithm knob) > DIAGNOSTICS (Presets knob) > OCT+ opens read-only statistics; OCT- returns. CPU average, peak render load, late DMA blocks, active voices, overload voice cuts, voice reuses, pending records and save status. Peak and counters since boot; not a physical performance guarantee.
- OMNI re-strike crossfade using existing voice scratch words (no new voice allocation), preserves stereo side while sounding. No changes to the synth voice caps, clock or sample rate. Bypass unused octave-bass calculation, echo-only insert loop and envelope setup on inactive tracks. Rebalance CPU2 on fresh note bursts and omit DSP rendering for inaccessible tracks 7/8 while retaining the eight-track legacy data layout. Move UI-only scope scratch/cache into the pool to reclaim main static RAM.
- More specific edit buffer / pattern-busy messages. Existing overload shedding, limiter, and sample retrigger fade retained.

Host simulations exercise key ownership, LEDs, ARP, normal note release, buffer capacity/reload, slots, diagnostics, rapid chords, OMNI retrigger boundary, full stacked six-track OMNI arrangement, old projects and previously shipped regression tests. Physical CPU and audible quality must be confirmed on the actual device; no promise of zero pops. The existing OMNI patch and acoustic sample removal are documented at beta7/README.md. See source, wave credits and licences included in package.
