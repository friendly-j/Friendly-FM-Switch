# SPDX-License-Identifier: GPL-3.0-only
"""Session changes shared by target and host tests, after persistent.py."""
from pathlib import Path
p=Path("firmware/src/project.c")
s=p.read_text()
def edit(name,a,b):
 global s
 assert name=="project.c" and s.count(a)==1,(name,a,s.count(a))
 s=s.replace(a,b)
# Report an autosave only after the bank and project commit read-back.
edit("project.c","    if (as.err)\n        return;\n    if (!(ui_prefs", '    if (as.err){ui_message("AUTOSAVE FAILED");return;}\n    if (!(ui_prefs')
edit("project.c","        if (as.err)\n            return;\n        as.writes++;",'''        if (as.err){ui_message("AUTOSAVE FAILED");return;}
        as.writes++;
        ui_message("SESSION SAVED");''')

# These fields already round-trip in the project wire format, but were
# absent from the autosave signature. Changing only a rack effect, noise
# reduction, Auto EQ, pad accent or linked pattern length must mark it dirty.
edit("project.c","    h=as_mix(h,&form,sizeof form);h=as_mix(h,sections,48);", '''    h=as_mix(h,&form,sizeof form);h=as_mix(h,sections,48);
    h=as_mix(h,poly_meter,sizeof poly_meter);
    h=as_mix(h,groove_punch,sizeof groove_punch);
    h=as_mix(h,rack_knob,sizeof rack_knob);
    h=as_mix(h,clean_knob,sizeof clean_knob);
    h=as_mix(h,ae_mode,sizeof ae_mode);''')
p.write_text(s)
