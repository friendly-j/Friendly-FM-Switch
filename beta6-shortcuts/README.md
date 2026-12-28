# Friendly Groovebox FM-1 — Beta 6.1
An FM-1-only update to Beta 6, based on the existing save layout. Back up your songs before replacing the firmware with the .fwsc through M-FLASHER. All Beta 6 capacities, preset slots and storage behavior remain.
 
## OCT- and OCT+ buttons
Press both, then release both within two seconds, to use the current screen shortcut. Staggering the button presses or releases is supported. The action occurs once on final release. A lone OCT button works normally on release. 
- FX page: reset the displayed effects to the original factory preset values (saved user-preset values for user slots). Additional rack/noise/FX3 controls reset to zero for factory sounds. Basic EQ resets all its gains and preset mode. On explicitly global DELAY/REVERB pages the visible bus settings are global and reset to their firmware defaults. Other FX pages and tracks' local FX settings are untouched.
- HOME track overview: clear the selected track's 16 visible steps (or fewer at the end of a pattern). The bar is captured when both buttons are down. 
- SEQ NOTES/FEEL: clear the displayed 16 steps, including all eight lanes on drum tracks. The non-chain PATTERN overview clears the steps visible there. No destructive shortcut in section/arrangement menus where no notes are shown.
- Clearing also removes associated step locks, preserves pattern length and other steps, and can be undone by holding SAVE. A tie continuing into the next page is rearticulated at that boundary to preserve its notes. If the pattern changes before release, cancel the clear.
- Holding both buttons for four seconds enters the existing UPDATE MODE. Releasing after two seconds but before four seconds cancels without clearing or resetting anything. The two-second countdown and update path are otherwise unchanged.
 
Beta 6 memory and all tests are retained. New host tests exercise physical button edge sequences, short and long holds, scoped resets, view-only clear, undo, and single octave shifts. Physical FM-1 validation of timing and flash transfer remains required.
