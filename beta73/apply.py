from pathlib import Path
root=Path('firmware/src')
p=root/'eng_omni.c'
s=p.read_text()
anchor='};\nstatic const engine_t ENG_OMNI='
assert s.count(anchor)==1
# Append only: the factory index of every old preset must remain stable.
# DT_CRUSH is 3 and DT_SOFT is 0 (fx.c enum after engines.c).
p.write_text(s.replace(anchor,''' /* 4..15: new configurations of the existing four voice algorithms.
  * Chord/bass modes use sustain and octave bass, not the harp blend/brightness controls.
  * The dedicated OMNI envelope overrides common ADSR values; macros below are effective controls. */
 {"OMNI DREAM",{0,102,57,127,127,112,28,0},{0,60,127,110},0,0,FX(0,48,24,65),
   MORE({P_SPRD,110},{P_LRATE,28},{P_LD_PIT,4}),TAG(PT_PAD)},
 {"OMNI CELESTE",{1,32,111,28,110,84,0,0},{0,60,127,110},0,0,FX(0,8,16,28),
   MORE({P_SPRD,55},{P_EQ_G3,3}),TAG(PT_KEYS)},
 {"OMNI ORGAN",{0,102,57,127,127,17,42,0},{0,60,127,110},0,0,FX(0,9,0,8),
   MORE({P_LRATE,80},{P_LD_AMP,38},{P_SPRD,20}),TAG(PT_KEYS)},
 {"OMNI VINTAGE",{0,102,57,127,127,56,75,0},{0,60,127,110},0,0,FX(19,15,0,17),
   MORE({P_DTONE,-32},{P_EQ_G3,-5},{P_LRATE,44},{P_LD_PIT,5}),TAG(PT_KEYS)},
 {"OMNI STRINGS",{0,102,57,127,127,99,0,0},{0,60,127,110},0,0,FX(0,80,8,45),
   MORE({P_SPRD,127},{P_LRATE,59},{P_LD_PIT,5},{P_LD_AMP,10}),TAG(PT_PAD)},
 {"OMNI CHIME",{1,70,105,118,127,110,0,0},{0,60,127,110},0,0,FX(0,0,34,43),
   MORE({P_SPRD,94},{P_EQ_G0,-5}),TAG(PT_PLUCK)},
 {"OMNI GLASS",{2,0,127,0,68,106,0,0},{0,60,127,110},0,0,FX(0,18,22,52),
   MORE({P_SPRD,96},{P_LRATE,29},{P_LD_PIT,2}),TAG(PT_PLUCK)},
 {"OMNI DULCIMR",{1,127,35,88,111,26,0,0},{0,60,127,110},0,0,FX(7,0,0,13),
   MORE({P_SPRD,25},{P_EQ_G2,3}),TAG(PT_PLUCK)},
 {"OMNI SUB",{3,0,0,0,127,34,0,0},{0,60,127,110},0,1,FX(0,0,0,0),
   MORE({P_EQ_G0,5},{P_EQ_G3,-9},{P_GLIDE,15}),TAG(PT_BASS)},
 {"OMNI LEAD",{0,102,57,127,127,35,0,0},{0,60,127,110},0,1,FX(9,12,24,22),
   MORE({P_GLIDE,31},{P_LRATE,70},{P_LD_PIT,7},{P_LFADE,47}),TAG(PT_LEAD)},
 {"OMNI CHIP",{1,127,12,0,127,35,0,0},{0,60,127,110},0,0,FX(72,0,0,0),
   MORE({P_DTYPE,3},{P_DTONE,24},{P_LRATE,76},{P_LD_PIT,2}),TAG(PT_LEAD)},
 {"OMNI SPACE",{1,52,105,97,55,127,0,0},{0,60,127,110},0,0,FX(0,52,68,76),
   MORE({P_SPRD,127},{P_LRATE,17},{P_LD_PIT,5},{P_LD_AMP,32}),TAG(PT_FX)},
};
_Static_assert(NELEM(OMNI_PRESETS)==16, "OMNI favorites reserve exactly 16 stable indices");
static const engine_t ENG_OMNI='''))
p=root/'ui_draw.c';s=p.read_text();assert s.count('#define FG_VERSION "BETA 7.2"')==1;p.write_text(s.replace('#define FG_VERSION "BETA 7.2"','#define FG_VERSION "BETA 7.3"'))
