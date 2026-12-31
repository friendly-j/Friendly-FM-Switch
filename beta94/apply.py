from pathlib import Path
import subprocess
subprocess.run(['patch','-p1','--fuzz=0','--batch','-i',str(Path(__file__).resolve().with_name('changes.patch'))],check=True)
