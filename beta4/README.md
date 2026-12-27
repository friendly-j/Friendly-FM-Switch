# Friendly Groovebox FM-1 Beta 4

FM-1 only; experimental physical beta. Upgrade with the supplied `.fwsc` and your working updater without full erase or INIT STORAGE. Back up songs before flashing. This keeps Beta 3's storage layout, stable engine/factory IDs for retained sounds, project/pattern capacities, and acoustic kit format. Beta 3 songs that use GRAIN will fall back to a retained sound; they cannot keep the original granular synthesis. Keep Beta 3 and a pre-upgrade backup for rollback. Do not load or save a Beta 4 song using LOFI/NOISE on Beta 3 if you intend to keep the patch.

## Preset browser

- K1 CAT: ALL, FAVORITES, BASS, LEADS, PADS, KEYS, PLUCKS, DRUMS, FX.
- K2 PAGE: move across the filtered list, eight sounds per page.
- K3 FAV: mark or unmark the current sound.
- K4 ENG: ALL or one of the twelve installed engines. CAT and ENG combine. Neither changes your sound until you browse/select a preset. Available factory and user presets are ordered alphabetically, ties by stored ID. Category tags apply to factory presets; user presets are included in ALL/FAVORITES and their engine filter.
- PRESETS: scroll through matching sounds. ALGORITHM: select track. HOME returns to the patch overview. The filter is per track for the current session, not stored in songs.

GRAIN is retired (19 previously visible presets); SLICE and VOICE remain. LOFI and NOISE are restored with their eight existing presets each. 457 factory presets, 12 engines. No selective preset pruning or new custom sample bank in this beta.

## Modes

Hold LFO for 1.5 seconds to toggle LIVE (yellow star) and PRO (blue diamond). Both use the same selected theme, with contrast-adapted badge colours. PRO exposes the same advanced features as previously. The three former mode-dependent palettes retain their dark LIVE variants; the other existing palettes remain selectable. The user-selected palette is not changed by toggling modes.

## Physical validation

1. Update without erase. Check SAVES ON. If RAM ONLY appears, stop and report the reason; do not format.
2. Check the saved project (especially any GRAIN sound), favourites and ACCOUSTIC. Check CAT/ENG independently and together; scroll fast during playback.
3. Audition the LOFI and NOISE engines across six tracks, stacked effects and all A–F patterns. Stop and save. Power-cycle and check restoration.
4. Test all palettes with LIVE/PRO switching and the mode badges. Verify tempo, 128-step adjustments, arrangement and pattern switching are unchanged.

The target compiler and host regression checks are not a substitute for FM-1 hardware validation. No additional change has been made to piano playback or the sample bank. Existing installed ACCOUSTIC samples stay in the USR slot; if missing, use the original acoustic.py workflow (included) with playback stopped and an empty slot. Do not re-upload if already installed.
