# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
src=Path('firmware/src')
base=Path(__file__).resolve().parent

def replace(file,old,new):
 p=src/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
(src/'stress_song.inc').write_text((base/'stress_song.inc').read_text())
p=src/'bank.c';p.write_text(p.read_text()+'\n#include "stress_song.inc"\n')
replace('ui.c','static void project_new(void);','static void project_new(void);\nstatic int stress_song_import(unsigned slot);')
replace('ui.c','enum { PK3_LOAD, PK3_NEW, PK3_SONG, PK3_TRKS };','enum { PK3_LOAD, PK3_NEW, PK3_SONG, PK3_TRKS, PK3_STRESS };')
replace('ui.c','return a <= PK3_TRKS ? a : PK3_TRKS;','return a <= PK3_STRESS ? a : PK3_STRESS;')
replace('ui.c','K3[4] = {"LOAD", "NEW", "CLEAR SONG", "CLEAR TRACKS"}','K3[5] = {"LOAD", "NEW", "CLEAR SONG", "CLEAR TRACKS", "STRESS TEST"}')
replace('ui_input.c','? 4 : 3);   /* the first: none picked */','? 5 : 4);   /* the first: none picked */')
replace('ui_input.c','if (proj_k3() >= PK3_SONG) {','if (proj_k3() == PK3_STRESS) {\n            ui.act = ui.act2 = 0;\n            (void)stress_song_import(k);\n        } else if (proj_k3() >= PK3_SONG) {')
replace('ui_draw.c','if (a >= PK3_SONG)                            /* CLEAR over what goes */','if (a == PK3_STRESS)\n                draw_column(2,"IMPORT","STRESS","",VR_ACCENT,-1,ICON_AUTO);\n            else if (a >= PK3_SONG)                            /* CLEAR over what goes */')
