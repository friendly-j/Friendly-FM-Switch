# Friendly Groove • desktop prototype

GPL-3.0-only. Overlay for [Sillage 3.9.1](https://github.com/lelacnoir-lab/Sillage/tree/c8c65afbbe1fd0b159a6b2cebef59c7569a4928b) by T-TAURI, derived from Skiff and Felucca. Keep upstream attribution, licence files and asset credits. Only use a disposable checkout. The original diagnostics in this repository remain separate.

## Dark Contrast and acoustic drums

![Contrast dashboard](fm1-contrast.png) ![Palette menu](fm1-palette.png)

Choose DISPLAY → PALETTE → DARK CONTRAST in the menu. The previous defaults are unchanged. The simulator screenshot uses test hits.
For an acoustic kit, select DRUMS → STUDIO DRY. Both boards use eight built-in [Virtuosity Drums recordings](https://github.com/lelacnoir-lab/Sillage/blob/c8c65afbbe1fd0b159a6b2cebef59c7569a4928b/assets/studio-dry/ATTRIBUTION.md). The third sound is a flam and the last is ride bell.

Optional Live Room uses eight other CC0 takes from the [same session](https://github.com/sfzinstruments/virtuosity_drums/tree/9f04cf9a734527edfbb0a4eee1f674e45bbf71bc). Download LiveRoom-acoustic-kit from Actions and listen to Preview.wav. It includes WAVs, a user bank, source credits and transfer instructions. Use an empty USR slot only. Hardware upload remains untested. To regenerate on Linux with SoX and FLAC support, run python3 ../groove/livekit.py inside the pinned Sillage checkout.

## Reproduce the panel tests

From the kit repository root, run the following with Git, Python 3 and Clang with ASan and UBSan.

```sh
bash kit/test.sh
git clone https://github.com/lelacnoir-lab/Sillage.git sillage
cd sillage
git checkout --detach c8c65afbbe1fd0b159a6b2cebef59c7569a4928b
python3 ../groove/apply.py
CC=clang GROOVE_CAPTURE=1 bash ../groove/check.sh
python3 ../groove/frame.py *.rgb565
```

The overlay edits the disposable checkout once. The two test programs exercise real upstream UI code with simulated controls, screen and pattern storage. They stub audio timing. No device, installer, USB host or physical flash is involved.

| HOME on FM-1 | DRUM on FM-1 | DRUM-X on Pro |
| --- | --- | --- |
| ![HOME](fm1-home.png) | ![Snare](fm1-editor.png) | ![Snare](smk37-drumx.png) |

- HOME K1 controls swing, K2 volume, K3 track length and K4 pan. Turn K3 while stopped for 1–128 steps. At 65 a second pattern is needed. Keep free pattern slots. Use SELECT on NOTES while stopped to move between parts. The overview shows the current 16 steps. Song arrangements, polymeter and longer chains have their own controls.
- On a drum track tap EDIT, turn SELECT to pick one of eight sounds, then adjust Level, Punch, Pitch and Decay with K1–K4. Punch changes the initial transient over 32 audio blocks and can affect peak level. Zero keeps the original response. SEQ switches between kit and grid. EDIT again from the kit continues through advanced pages. Armed step deletion and held-step shortcuts still take priority.
- Punch is saved by track and lane in the reserved space after PM01 in SKF5 projects. Previous zero-filled records give neutral punch. Older firmware may discard punch on resave. Back up existing projects.
- HOME SELECT adjusts tempo one BPM per detent. New settings default to unlocked. Existing BPM lock remains effective. GLO + SELECT retains acceleration.
- HOME PRESETS changes sound and opens eight tiles. PRESETS browses, K1 filters, K2 loads the first sound of the adjacent page, K3 toggles favourite by direction and K4 selects an engine. Play normally to audition, tap HOME to exit. Selecting a sound changes the track immediately.
- On SEQ → CHAIN while stopped, OCT− cycles 16, 32, 64 and 128. OCT+ edits the selected part. The two 64-step parts use native Sillage chaining. K1–K4 still support custom lengths. Three- and four-part chains keep manual controls.

The Linux workflow attempts FM-1 and SMK-37 Pro builds independently. Both panels are simulated only. No hardware validation, persistence guarantee, or release. SDK files are in the pinned tree. The Linux build uses Sillage's external compiler download and original size checks. Never install this experimental build as an official Sillage release.

## Simulator evidence • 22 December 2026

| Drums | CHAIN at 128 steps |
| --- | --- |
| ![Kit grid](fm1-kits.png) | ![Two linked 64-step parts](fm1-chain.png) |

Both host targets passed rapid tempo changes, BPM lock, category and page changes, stepping through the full DRUMS list, HOME exit, 16/32/64/128 cycling, playback protection and preservation of three- and four-part lengths. Both targets now have 64 drum entries. The Pro appends STUDIO DRY after its existing DRUM presets.

Compared against [Skiff](https://github.com/illuminus5/skiff/tree/8df2d05dd7ded400a22a272ad514db3619814a8b). All 13 DRUM and 10 DRUM-X rows, the eight factory DX_KITS and first ten kit mappings are present. This checks selections and parameters, not sound reproduction. No duplicate bank added.

Development identity remains the upstream build identifier. Do not use an identifier to distinguish builds. Compare the SHA256SUMS file. Physical audio timing, controls, save compatibility, recovery and flash layout still require verification on each unit. Never use a package on another board.

## Display memory

The first Pro link exceeded main RAM by 784 bytes. The two scope views and the envelope now reuse one temporary array. These render synchronously and refill the array before drawing. The audio interrupt's live sample buffer is separate. Host tests alternate envelope and scope draws, then compare the reconstructed envelope. In simulated pattern storage the notes at steps 1 and 128 survived shortening to 16 and expanding back to 128 within the same session.
