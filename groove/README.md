# Friendly Groove • desktop prototype

GPL-3.0-only. Overlay for [Sillage 3.9.1](https://github.com/lelacnoir-lab/Sillage/tree/c8c65afbbe1fd0b159a6b2cebef59c7569a4928b) by T-TAURI, derived from Skiff and Felucca. Keep upstream attribution, licence files and asset credits. Only use a disposable checkout. The original diagnostics in this repository remain separate.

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

- HOME SELECT adjusts tempo one BPM per detent. New settings default to unlocked. Existing BPM lock remains effective. GLO + SELECT retains acceleration.
- HOME PRESETS changes sound and opens eight tiles. PRESETS browses, K1 filters, K2 loads the first sound of the adjacent page, K3 toggles favourite by direction and K4 selects an engine. Play normally to audition, tap HOME to exit. Selecting a sound changes the track immediately.
- On SEQ → CHAIN while stopped, OCT− cycles 16, 32, 64 and 128. OCT+ edits the selected part. The two 64-step parts use native Sillage chaining. K1–K4 still support custom lengths. Three- and four-part chains keep manual controls.

The target build is FM-1 only. The SMK-37 Pro uses a simulated panel only. No hardware validation, persistence guarantee, or release. SDK files are in the pinned tree. The Linux build uses Sillage's external compiler download and original size checks. Never install this experimental build as an official Sillage release.
