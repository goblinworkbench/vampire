"""Expose just this private seat's memory limits and working set to btop."""
import time,os
from pathlib import Path
assert os.environ["XDG_RUNTIME_DIR"]=="/run/v" and Path('/limits/memory.max').exists()
def read(name):return int(Path('/limits/memory.'+name).read_text())
def total():
    st=dict((k,int(v)) for k,v in (s.split() for s in Path('/limits/memory.stat').read_text().splitlines()))
    limit=read("max")
    resident=read("current")
    return dict(MemTotal=limit,MemFree=max(0,limit-resident),MemAvailable=max(0,limit-resident+st['inactive_file']),Buffers=0,
        Cached=st['file'],SwapCached=0,Active=st['active_file']+st['active_anon'],Inactive=st['inactive_file']+st['inactive_anon'],
        SwapTotal=read("swap.max"),SwapFree=read("swap.max")-read("swap.current"),Shmem=st['shmem'],Slab=st['slab'],SReclaimable=st['slab_reclaimable'])
with open('/out/meminfo','r+') as f:
    while True:
        values=total()
        f.seek(0)
        f.write(''.join(f'{k+":":<19}{v//1024:12d} kB\n' for k,v in values.items()))
        f.flush()
        time.sleep(.09)
