# Friendly Groovebox FM-1 Beta 9.2

FM-1 only. Based on 9.1; no SMK changes. Existing songs retain their saved fader levels. New projects use 0.0 dB faders and -4 dB internal master headroom.

## Controls
- HOME: press OCT- and OCT+ together and release quickly to clear the visible steps (undo via hold SAVE). Hold together for 2 seconds and release before 4 seconds to clear all A–F parts on selected track (stop playback first, no undo). Hold 4 seconds for update mode; no clear action.
- SEQ: short OCT pair clears visible notes/beats. Parameter pages: short OCT pair restores the settings on that page from the saved custom preset or factory defaults (track/global settings use default values). Navigation, sample marker and action-only pages are not destructive resets.
- Hold LFO 1.5 seconds to switch LIVE/PRO without leaving the current page; a subsequent navigation will respect the new mode.
- SAVE > PROJECT: turn K3 to CLEAR TRACKS, OCT+ and confirm with OCT+. Stops required; clears the six tracks' A–F pattern notes and automation, preserves lengths, sounds, settings and arrangement. Refuses to alter patterns shared with another project. No undo.
- PRO > hold HOME > MENU > SYSTEM > FACTORY RESET, OCT+ then confirm. **Deletes all user projects, patterns, custom presets, samples, favourites and settings**. Only verified flash IDs, stopped transport; readback checked. Keep power on. The firmware and bootloader are not erased.
- OMNI ENV1: attack, decay, sustain, release. The original OMNI sound is retained when all four envelope settings are at the original factory values; any edited ADSR uses the custom envelope. Reset returns to original.
- Recording: preserves existing intentional note onsets during overlapping tied recording, ties only still-held notes when part of a chord is released, and clears tie flag on explicit same-pitch retrigger. Hardware retest of reported OMNI BASS issue still required.
- Existing custom preset shortcuts: PRESETS then hold HOME while turning K3 (save custom); hold HOME and turn K2 (factory reset of custom preset). REC layer quantization remains available.

Physical hardware testing required before treating as a production release. Preserve GPL upstream credits; see bundled licence.
