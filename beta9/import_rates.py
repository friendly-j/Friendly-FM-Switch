from pathlib import Path
def edit(f,a,b,n=1):
 p=Path(f);s=p.read_text();assert s.count(a)==n,(f,a,s.count(a));p.write_text(s.replace(a,b))
# sampleio's slot encoding already stamps a rate per zone; set it before
# encoding and reserve the final sector for slice/mixer persistence.
edit('tools/sampleio.py','SLOT_MAX_DATA = SLOT_SIZE - SLOT_DATA_OFF','SLOT_MAX_DATA = SLOT_SIZE - SLOT_DATA_OFF - 4096')
f='tools/fm1_sample_upload.py'
edit(f,'Each file becomes one zone: mono, 22050 Hz,','Use --rate {8000,11025,16000,22050,44100} before the command (default 22050).\nEach file becomes one zone: mono, selectable rate,')
edit(f,'def main():\n    if len(sys.argv)','''def main():
    if len(sys.argv)>2 and sys.argv[1]=="--rate":
        try:
            rate=int(sys.argv[2])
        except ValueError:
            sys.exit("invalid sample rate")
        if rate not in (8000,11025,16000,22050,44100):
            sys.exit("rate must be 8000, 11025, 16000, 22050 or 44100")
        sio.SLOT_RATE=rate
        del sys.argv[1:3]
    if len(sys.argv)''')
edit(f,'sys.argv[2] not in ("1", "2", "3")','sys.argv[2] not in ("1", "2")')
edit(f,'sys.exit("SLOT is 1, 2 or 3")','sys.exit("Friendly Groovebox SLOT is 1 or 2")')
# Web editor: single rate for each bank upload. Choose a rate before loading
# drafts, so a header cannot inadvertently mislabel their PCM. Existing stored
# banks may have different rates and are read according to their own headers.
f='web/editor.html'
edit(f,'SMP.MAX_DATA = SMP.SLOT_SIZE - SMP.DATA_OFF;','SMP.MAX_DATA = SMP.SLOT_SIZE - SMP.DATA_OFF - 4096;')
edit(f,'const FADE = 44;','const fadeSamples = () => Math.round(SMP.RATE * 0.002);')
edit(f,'const n = Math.min(FADE, x.length >> 1);','const n = Math.min(fadeSamples(), x.length >> 1);')
edit(f,'let smpBusy = false;','let smpBusy = false, smpRateReaders = 0;')
edit(f,'async function addFiles(k, list) {\n  const d = smpDraft[k];','async function addFiles(k, list) {\n  ++smpRateReaders; renderSamples();\n  const d = smpDraft[k];')
edit(f,'  renderSamples();\n}\n\n/* (#35) a kit lane\'s file','  --smpRateReaders; renderSamples();\n}\n\n/* (#35) a kit lane\'s file')
edit(f,'async function kitFile(k, i, f) {\n  const d = smpDraft[k];','async function kitFile(k, i, f) {\n  ++smpRateReaders; renderSamples();\n  const d = smpDraft[k];')
edit(f,'  renderSamples();\n}\n\n/* (#35) SAMPLES','  --smpRateReaders; renderSamples();\n}\n\n/* (#35) SAMPLES')
edit(f,'  box.replaceChildren(...dev.smp.slots.map((u, k) => {','''  const rateLocked = smpBusy || smpRateReaders || recActive() || smpDraft.some(d => d.files.length || d.kit.some(Boolean));
  const rate = el("select", { title: "Import sample rate", disabled: !!rateLocked },
    ...[44100,22050,16000,11025,8000].map(r=>el("option",{value:r,text:r.toLocaleString("en-US")+" Hz"})));
  rate.value = String(SMP.RATE);
  rate.addEventListener("change",()=>{ if(!rateLocked){SMP.RATE=Number(rate.value);renderSamples();} });
  box.replaceChildren(el("div",{class:"head"},el("b",{text:"Import rate"}),rate,
    el("span",{class:"dim",text:(2*SMP.MAX_DATA/SMP.RATE).toFixed(1)+" s per bank · Clear drafts to change rate"})),
    ...dev.smp.slots.map((u, k) => {''')
# Rate is selected prior to both file decode and computer-side recording.
# The editor's normal protocol reports device's actual slot count.
# Friendly Groovebox browser title/heading; retain the upstream attribution.
import re
p=Path(f);s=p.read_text()
s,n=re.subn(r'<h1 class="sillage-brand">.*?</h1>','<h1>Friendly Groovebox — Beta 9</h1>',s,count=1);assert n==1
s,n=re.subn(r'<title>[^<]*</title>','<title>Friendly Groovebox Beta 9 Editor</title>',s,count=1);assert n==1
p.write_text(s)
