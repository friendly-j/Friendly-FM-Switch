#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Install the provided ACCOUSTIC one-shot sample bank into an empty FM-1 USR slot."""
import hashlib, struct, sys, time, zlib
from pathlib import Path

HDR=[0x7d,0x46,0x4c]
ROOT=Path(__file__).resolve().parent
def bank():
    b=(ROOT/"Accoustic.bank").read_bytes()
    if hashlib.sha256(b).hexdigest()!="2e32fe82056f51be7f87df718b8be29ec4363ed82bcbbb8749739c7460ede18a":
        raise ValueError("Sample bank checksum mismatch")
    h,d=b[:480],b[480:]
    assert h[:4]==b"FSMP" and h[6]==8 and len(d)+512<=81920
    assert zlib.crc32(d)==struct.unpack_from("<I",h,20)[0]
    return h,d
def pack7(b):
    out=[]
    for i in range(0,len(b),7):
        g=b[i:i+7]
        out.append(sum(((x>>7)&1)<<j for j,x in enumerate(g)))
        out.extend(x&127 for x in g)
    return out
def info(r):
    if len(r)<2 or r[:2]!=[2,80]:
        raise ValueError("Expected the FM-1 with two 80 KiB slots")
    i=2;rows=[]
    for _ in range(2):
        n=r[i];j=r.index(0,i+1)
        rows.append((n,bytes(r[i+1:j]).decode("ascii"),r[j+1]))
        i=j+2
    if i!=len(r):raise ValueError("Unexpected slot reply")
    return rows
def transfer(req,slot,h,d):
    if req(11,[slot],10)!=[slot,0]:raise ValueError("Sample begin rejected; is SAVES ON displayed?")
    for off in range(0,len(d),256):
        a=512+off
        addr=[slot,a&127,(a>>7)&127,(a>>14)&127]
        if req(12,addr+pack7(d[off:off+256]),10)!=addr+[0]:
            raise ValueError(f"Write failed at {a:#x}")
        if off%4096==0:print(f"{off}/{len(d)} bytes",flush=True)
    if req(13,[slot]+pack7(h),15)!=[slot,0]:raise ValueError("Sample validation failed")
    if info(req(15,[],5))[slot][:2]!=(8,"LIVEROOM"):
        raise ValueError("Sample slot read-back failed")
def main():
    h,d=bank()
    if sys.argv[1:]==["--check"]:
        print("PASS 8 existing CC0 sample recordings; bank checksum verified");return
    import mido
    names=lambda xs:[n for n in xs if any(k in n.lower() for k in ("friendly","fm-1","fm1","felucca","sillage","skiff"))]
    outs,ins=names(mido.get_output_names()),names(mido.get_input_names())
    if len(outs)!=1 or len(ins)!=1:raise ValueError(f"Connect only one FM-1 via USB. Outputs {outs}, inputs {ins}")
    with mido.open_output(outs[0]) as o,mido.open_input(ins[0]) as i:
        def req(cmd,args,timeout=5):
            for _ in i.iter_pending():pass
            o.send(mido.Message("sysex",data=HDR+[cmd]+args))
            end=time.monotonic()+timeout
            while time.monotonic()<end:
                for m in i.iter_pending():
                    if m.type=="sysex" and list(m.data[:4])==HDR+[cmd]:return list(m.data[4:])
                time.sleep(.002)
            raise TimeoutError(f"FM-1 did not answer command {cmd}")
        rows=info(req(15,[]))
        print(outs[0],rows)
        if any(n==8 and name=="LIVEROOM" for n,name,_ in rows):
            print("ACCOUSTIC is already installed");return
        slot=next((i for i,(n,_,_) in enumerate(rows) if not n),None)
        if slot is None:raise ValueError("Neither slot is empty. No data written.")
        if input(f"Install ACCOUSTIC into empty USR{slot+1}? Confirm Beta 2 says SAVES ON, stop playing, type YES: ")!="YES":return
        transfer(req,slot,h,d)
        print("ACCOUSTIC installed. Reselect ACCOUSTIC in DRUM presets.")
if __name__=="__main__":
    try:main()
    except (ValueError,TimeoutError,OSError,ImportError,IndexError) as e:sys.exit(str(e))
