# SPDX-License-Identifier: GPL-3.0-only
# Applied after the established Beta 6.1 stress importer. No storage-format changes.
from pathlib import Path
base=Path(__file__).resolve().parent
src=Path('firmware/src')
(src/'stress_song.inc').write_text((base/'clean_song.inc').read_text())
for file,old,new in [('ui.c','"STRESS TEST"','"CLEAN DEMO"'),('ui_draw.c','"IMPORT","STRESS"','"IMPORT","CLEAN"')]:
 p=src/file;s=p.read_text();assert s.count(old)==1;p.write_text(s.replace(old,new))
