# Friendly Groovebox FM-1 Beta 5

FM-1 only. Back up songs before flashing; do not erase/init storage. Beta 4 compatible project layout with a new tagged extension for FX3. Older project EQ profiles migrate to their fixed equivalents; old adaptive BAL becomes OFF. Preset IDs are stable; a reference to a removed factory sound falls back to the first retained sound in that engine rather than another renumbered preset. Existing saved track parameters can still be loaded. Keep Beta 4 and your backup for rollback.

## Changes
- 196 user-selected factory presets removed, 261 retained; 6 new LOFI chip-style patches (267 factory sounds, 12 engines). The original sample data and ACCOUSTIC user kit are retained. LOFI chip patches approximate retro synthesis, not specific console emulation.
- BASIC EQ is PRO-only. K1–3 adjust low, mid, high; K4 selects OFF, WARM, CLEAR, PUNCH. Profiles are fixed per track, combined with manual trim; not adaptive.
- FX 3 in LIVE and PRO: K1 REVERSE (short buffered reverse grains, sequencer moves forward), K2 ECHO (extra send to existing shared delay), K3 WALL (saturation, chorus and reverb sends), K4 COMPRESS (smoothed gain reduction). All four can stack with previous FX. The reverse effect is a short-window realtime approximation, not offline full-note reversal. Existing global delay settings determine echo timing.
- Startup shows BETA 5 and storage status.

## Test on hardware
Check SAVES ON, restore a backed-up song, audition the new chip sounds, switch LIVE/PRO and verify BASIC EQ is only in PRO. Stack FX on six tracks at 128 steps, switch A–F during playback, stop and save, then power-cycle. Check sound and timing, especially reverse and compressor when all six tracks are active. Do not erase if you see RAM ONLY. Report any crackling, freezing or lost settings.

Use the existing acoustic.py workflow only if the ACCOUSTIC kit is absent; do not overwrite an existing user sample slot. Host and package tests do not certify real-time performance on hardware.
