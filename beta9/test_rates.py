"""Validate rate metadata, duration, CRC, and reserved flash space."""
import sys,tempfile,struct,wave,math,zlib,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tools'))
import sampleio as s
import fm1_sample_upload as u
rates=(8000,11025,16000,22050,44100)
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'test_C4.wav'
 with wave.open(str(f),'wb') as w:
  w.setparams((1,2,44100,0,'NONE',''))
  w.writeframes(struct.pack('<44100h',*[int(10000*math.sin(2*math.pi*440*i/44100)) for i in range(44100)]))
 for rate in rates:
  s.SLOT_RATE=rate
  hdr,data=u.build('RATE',[str(f)])
  off,n,ls,le,r=struct.unpack_from('<5I',hdr,32)
  assert abs(n-rate)<=2 and len(data)==(n+1)//2
  assert r==round(rate*65536/44100)
  assert struct.unpack_from('<I',hdr,20)[0]==zlib.crc32(data)
  assert len(data)<=s.SLOT_MAX_DATA
  print(f'PASS {rate} Hz: {n} samples, {len(data)} ADPCM bytes, Q16 {r}')
 assert s.SLOT_MAX_DATA==77312
 try:s.user_slot('LONG',[([0]*154626,60,None,None)])
 except ValueError:print('PASS oversized bank rejected before upload')
 else:raise AssertionError('oversize accepted')
 assert len(s.user_slot('16ZONES',[([0]*20,i*4,None,None) for i in range(16)])[0])==480
 print('PASS 16 zones and reserved final flash sector')
