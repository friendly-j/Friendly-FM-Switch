"""Place MODD's uninitialised USB enumeration storage inside kit-cleared RAM."""
from pathlib import Path
import sys

def place_pool(script):
    start = '__bss_start = .;'
    end = '__bss_end = .;'
    clause = '*(.pool .pool.*)'
    if script.count(start)!=1 or script.count(end)!=1 or script.index(start)>=script.index(end):
        raise ValueError('unexpected kit linker script')
    if clause in script[script.index(start):script.index(end)]:
        return script
    if '.pool' in script:
        raise ValueError('review new kit pool mapping')
    return script.replace(start,start+'\n        . = ALIGN(4); '+clause)

if __name__=='__main__':
    path=Path(sys.argv[1])
    old=path.read_text()
    new=place_pool(old)
    if old!=new:
        path.write_text(new)
