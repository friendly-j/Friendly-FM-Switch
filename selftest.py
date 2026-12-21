"""Desktop read-only tests with temporary non-executable package fixtures."""
import binascii, struct, subprocess, tempfile, sys
from pathlib import Path
root=Path(__file__).resolve().parent
def wrap(data):
    key=65535
    for i in range(len(data)):
        data[i]^=key&255
        key=((key<<1)^(4129 if key&32768 else 0))&65535
    return data
def sample(smk,extras=(),overlap=False):
    tag,n,count=(b'SMK-37 Pro_016',0x9d000,36) if smk else (b'FM-1_015',0x93000,20)
    payload=b'\xff'*n
    crc=lambda b:binascii.crc_hqx(b,0)
    e=bytearray(80)
    struct.pack_into('<HHHHII',e,0,0,0,crc(payload),0,1024,n)
    e[64:73]=b'flash.bin'
    e=wrap(e)
    # Exercise adjacent data sections sharing a sector after the flash payload.
    for kind,name,data in extras:
        entry=bytearray(80)
        struct.pack_into('<HHHHII',entry,0,kind,0,crc(data),0,1024+len(payload)-int(overlap),len(data))
        entry[64:64+len(name)]=name
        e+=wrap(entry)
        payload+=data
    h=bytearray(64)
    struct.pack_into('<HIH',h,2,crc(e),1024+len(payload),1+len(extras))
    struct.pack_into('<H',h,0,crc(h[2:]))
    plain=wrap(h)+e+bytes(960-len(e))+payload
    raw=bytearray()
    for i in range(count):
        raw.extend(plain[i*47:i*47+47])
        raw.append(tag[i]+i+1 if i<len(tag) else 125)
    return raw+plain[47*count:]
with tempfile.TemporaryDirectory() as tmp:
    files=[]
    for m in (0,1):
        path=Path(tmp)/('mock%d.dat'%m)
        path.write_bytes(sample(m));files.append(str(path))
    if len(sys.argv)>1:
        subprocess.run([sys.executable,'test_modd.py',str(Path(sys.argv[1]).resolve())]+files,cwd=root,check=True)
    else:
        exe=str(Path(tmp)/'diagnostic')
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-DSWITCH_LIBRARY',
                        'panel_test.c','probe.c','library.c','-o',exe],cwd=root,check=True)
        subprocess.run([exe,files[0]],cwd=root,check=True)
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-I.','-DSWITCH_LIBRARY',
                        '-DRAM_BROWSER','ram/browser_test.c','probe.c','library.c','-o',exe],cwd=root,check=True)
        subprocess.run([exe,files[0]],cwd=root,check=True)
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','check.c','library.c','-o',exe],cwd=root,check=True)
        def check(data,status):
            path=Path(tmp)/'resource.dat'
            path.write_bytes(data)
            run=subprocess.run([exe,'FM1',str(path)],capture_output=True,text=True)
            assert run.returncode==status,(status,run.stdout,run.stderr)
        res=(101,b'res.bin',b'R'*733)
        extra=(102,b'crcs.bin',b'C'*644)
        check(sample(False,[res]),0)
        both=sample(False,[res,extra])
        check(both,0)
        for i in (-1,-645,-1377):
            damaged=both.copy()
            damaged[i]^=1
            check(damaged,12)
        check(both[:-1],12)
        check(sample(False,[res],overlap=True),12)
        check(sample(False,[extra]),14)
        check(sample(False,[res,res]),14)
        check(sample(False,[(101,b'other.bin',b'x')]),14)
        print('PASS resource checksums, damage, truncation, overlap and unsupported sections')
        for board in ('FM1','SMK37'):
            print('Checking',board,flush=True)
            subprocess.run(['cc','-DTARGET_BOARD='+board,'target.c' ,'-std=c11','-Wall','-Wextra','-Werror','-DSWITCH_LIBRARY','probe.c','library.c','dualtest.c','-o',exe],cwd=root,check=True)
            subprocess.run([exe]+files,cwd=root,check=True)
