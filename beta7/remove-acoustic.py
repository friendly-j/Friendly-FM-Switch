#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Explicitly erase only the retired LIVEROOM user sample bank, never projects."""
import sys,time
HDR=[0x7d,0x46,0x4c]
def info(r):
    if r[:2]!=[2,80]:raise ValueError("Expected two 80 KiB FM-1 slots")
    rows=[];i=2
    for _ in range(2):
        n=r[i];j=r.index(0,i+1);rows.append((n,bytes(r[i+1:j]).decode("ascii")));i=j+2
    if i!=len(r):raise ValueError("Unexpected sample info")
    return rows
def main():
    import mido
    def names(xs):return [n for n in xs if any(k in n.lower() for k in ("friendly","fm-1","fm1","felucca","sillage","skiff"))]
    outs,ins=names(mido.get_output_names()),names(mido.get_input_names())
    if len(outs)!=1 or len(ins)!=1:raise ValueError("Connect only one FM-1 via USB")
    with mido.open_output(outs[0]) as o,mido.open_input(ins[0]) as i:
        def req(cmd,args,timeout=5):
            for _ in i.iter_pending():pass
            o.send(mido.Message("sysex",data=HDR+[cmd]+args))
            end=time.monotonic()+timeout
            while time.monotonic()<end:
                for m in i.iter_pending():
                    if m.type=="sysex" and list(m.data[:4])==HDR+[cmd]:return list(m.data[4:])
                time.sleep(.002)
            raise TimeoutError(f"No reply for command {cmd}")
        rows=info(req(15,[]));print(rows)
        for k,r in enumerate(rows):
            if r!=(8,"LIVEROOM"):continue
            if input(f"Erase only LIVEROOM in USR{k+1}? Back up first, stop playback, type ERASE: ")!="ERASE":continue
            if info(req(15,[]))[k]!=r:raise ValueError("Slot changed; refusing to erase")
            if req(14,[k],30)!=[k,0]:raise ValueError("Erase rejected or failed")
            if info(req(15,[]))[k][0]!=0:raise ValueError("Slot still populated")
            print(f"USR{k+1} free")
        print("No project, pattern, favourites or other sample slot erase was requested.")
if __name__=="__main__":
    try:main()
    except (ValueError,TimeoutError,OSError,ImportError,IndexError) as e:sys.exit(str(e))
