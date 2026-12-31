# Friendly Groovebox FM-1 Beta 9.5 — memory headroom
FM-1 only. Built on Beta 9.4. Back up projects and presets before updating.
- The two user-preset banks and the flash storage scratch buffer move from main RAM to the existing pool. Record formats, slot counts, alignment and flash addresses remain unchanged.
- Six full undo/redo entries move from fast RAM to the pool. The live take recorder, audio processing, voice arrays, DMA and mailbox retain their established memory placement.
- The strum scheduler now allocates only six real tracks and follower ordering no longer visits the inactive tracks. All eight legacy serialized track records remain to preserve the format. The shared 32 KiB slicer/performance buffer is deliberately retained: global performance looping needs all of it.
- No presets, engines, song capacity, samples, effects, live voice capacity, or undo depth removed.
- Tests include all 32 named user sounds, six undo/redo levels, legacy-track cleanup, full-size A/B simulated flash record writes and corruption fallback, six-track 128-step 6-pattern playback with stacked FX and repeated mute/solo/OMNI edits, and a sweep of all factory presets. The physical FM-1 must still be tested for timing, USB, flash, and audio noise; extra RAM headroom is not a guarantee of fewer audio underruns.
