# Friendly Groovebox FM-1 Beta 9.3

FM-1 only. Based on Beta 9.2. Back up existing projects/settings before updating. Old FX3 settings are ignored; source IDs are preserved for remaining factory presets. Removed preset IDs fall back to the first surviving patch for browsing, while saved track parameters retain their stored values.

- Retired FX3 (Reverse, Echo, Wall, Compress), including reverse audio buffer. Other FX, global performance reverse and sequencer direction remain.
- Removed 39 selected active presets (Ember Chord was listed twice), and the previously hidden Wavetable OMNI PURE alias. 251 active factory presets, 14 engines. MINI-M and S-OMNI now sort by display name.
- Hold LFO for 1.5 seconds to change LIVE/PRO without leaving the screen. Hold REC for 1.5 seconds to open quantization settings: K1 grid, K2 quantize/feel, K3 start, K4 track. SELECT changes recording settings page; REC closes.
- ARP rate 1/64 and 1/128; timing retains partial-block remainder. ARP SYNC page K1 chooses FREE or SYNC (reset the held arp cycle at the track pattern boundary). FREE retains continuous phase.
- Piano SAMPLE longer phase-matched sustain loops and seam correction; original ordinary unheld playback retained.
- HOME OCT pair displays a warning at 0.5s and at 2s. Release before 2s clears visible steps, release between 2s and 4s clears track; reaching 4s enters update without clearing the track.
- Core 2 diagnostic distinguishes mailbox failure versus timeout. Safe one-core fallback retained. Actual hardware pop cause is not established; test physical unit.
- Broad factory-preset sweep exposed inherited FM6 feedback phase signed overflow and LOFI pulse-filter multiplication overflow. Both now use defined modular/exact fixed-point arithmetic; audio rate remains unchanged.
