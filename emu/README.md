# Friendly FM Switch 0.8 · FM-1 emulator preview

For FM1-EMU only. Never give this fixture to an installer or copy it to MBOOT.
It contains a menu with sample names. No synth firmware, bootloader, USB host,
flash writer or user data is bundled.

1. Extract the fm1-emu-preview artifact.
2. Open https://joakimeriksson.github.io/fm1-emu/?fw=local&mhz=240 and choose Open .fwsc.
3. Select Friendly-FM-Switch-0.8-EMU-ONLY.fwsc. Start playback if prompted.
4. Use OCT− and OCT+ to move the green highlight. PLAY opens details.
   PLAY again shows a simulated result. REC steps back. PLAY on the result
   returns to the library with the same selection.

The manual diagnostic workflow runs emu/build.sh from the project root.
It builds a separate XIP application, checks that FM1-EMU can extract the
same application bytes, then boots the fixture in the native emulator.
The three BMPs show the menu, details and return to the menu. This tests
neither physical storage nor the separate SMK-37 Pro and FM-1 RAM apps.

Uses MODD HAL headers (GPL-3.0-only) and the FM1-EMU test fixture layout.
Pinned sources are in .github/workflows/diagnostic.yml.
