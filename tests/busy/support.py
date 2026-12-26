"""A scripted fan sketch in a real terminal. No model, network or account."""
import os,select,sys,time,tty,re
from pathlib import Path
assert os.environ.get('XDG_RUNTIME_DIR')=='/run/v'
tty.setraw(sys.stdin.fileno())
print('\033[?25l\033[?1000h\033[?1006h\033[2J',end='')
def put(row,col,msg,color='e9e9e9',shade='101011',bold=False):
    def rgb(s):return ';'.join(str(v) for v in bytes.fromhex(s))
    print(f'\033[{row};{col}H\033[{1 if bold else 22};38;2;{rgb(color)};48;2;{rgb(shade)}m{msg}\033[0m',end='')
def repaint():
    w,h=os.get_terminal_size()
    shade='222223'
    print('\033[2J',end='')
    put(1,2,'open','a6a6a6',bold=True); put(1,6,'code',bold=True)
    put(1,12,'/ support','a6a6a6')
    put(1,w-5,'#004','838383')
    for row,line in [(3,"I'm out of RAM."),(7,'This is my only tab.')]:
        put(row,1,'▎','74baff',shade,True)
        put(row,2,(' '+line).ljust(w-2),'f6f6f6',shade,True)
    put(5,3,'Try closing a few tabs.','f6f6f6')
    if Path('/tmp/again').exists():put(9,2,' ↵ Talk to a specialist ','0d0e10','a6caff',True)
    elif Path('/tmp/resolved').exists():put(9,3,'✓ Resolved.','96d48c',bold=True)
    elif joined:put(9,2,'● A specialist has joined.','ffb86c',bold=True)
    else:put(9,2,' ↵ Talk to a specialist ','0d0e10','a6caff',True)
    if h>10:
        put(11,2,'Build','79b8ff');put(11,10,'ctrl+p commands','939395')
    sys.stdout.flush()
joined=False
old=None
while True:
    state=os.get_terminal_size(),joined,Path('/tmp/resolved').exists(),Path('/tmp/again').exists()
    if state!=old:
        repaint()
        old=state
    if select.select([sys.stdin],[],[],.08)[0]:
        data=os.read(0,256)
        if b'\r' in data or re.search(rb'\x1b\[<0;\d+;[89]M',data):
            joined=True
            Path('/tmp/joined').write_text('yes')
