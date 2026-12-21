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
def sample(smk):
    tag,n,count=(b'SMK-37 Pro_016',0x9d000,36) if smk else (b'FM-1_015',0x93000,20)
    payload=b'\xff'*n
    crc=lambda b:binascii.crc_hqx(b,0)
    e=bytearray(80)
    struct.pack_into('<HHHHII',e,0,0,0,crc(payload),0,1024,n)
    e[64:73]=b'flash.bin'
    e=wrap(e)
    h=bytearray(64)
    struct.pack_into('<HIH',h,2,crc(e),1024+n,1)
    struct.pack_into('<H',h,0,crc(h[2:]))
    plain=wrap(h)+e+bytes(880)+payload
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
                        'ram/browser_test.c','probe.c','library.c','-o',exe],cwd=root,check=True)
        subprocess.run([exe,files[0]],cwd=root,check=True)
        for board in ('FM1','SMK37'):
            print('Checking',board,flush=True)
            subprocess.run(['cc','-DTARGET_BOARD='+board,'target.c' ,'-std=c11','-Wall','-Wextra','-Werror','-DSWITCH_LIBRARY','probe.c','library.c','dualtest.c','-o',exe],cwd=root,check=True)
            subprocess.run([exe]+files,cwd=root,check=True)
