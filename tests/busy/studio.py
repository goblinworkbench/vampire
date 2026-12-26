"""Only invented dialogue. Live RAM data is the private seat's cgroup working set."""
import os,sys,time,math,ctypes,gi,cairo
assert os.environ['XDG_RUNTIME_DIR']=='/run/v' and os.environ['WAYLAND_DISPLAY']=='wayland-1'
ctypes.CDLL('libgtk4-layer-shell.so',mode=ctypes.RTLD_GLOBAL)
gi.require_version('Gtk','4.0')
gi.require_version('Gtk4LayerShell','1.0')
from gi.repository import Gtk,Gdk,GLib,Gtk4LayerShell as Layer
role=sys.argv[1]
GLib.set_prgname('shift-'+role)
Gtk.init()
win=Gtk.Window();win.set_decorated(False)
start=time.monotonic()
dark='0c1219';deep='090e14';bg='101821';tint='18222d';rule='283442';muted='899cad';main='dde4eb';accent='f2ae63';aqua='7fbfcb';mint='97c39a';red='f37668';lilac='be9fd6';blue='82aee0'
mono='JetBrainsMono Nerd Font';sans='Adwaita Sans'
def col(s):g.set_source_rgb(*[int(s[i:i+2],16)/255 for i in (0,2,4)])
def box(x,y,w,h,c,r=0):
    col(c)
    if r:
        g.new_sub_path()
        for i,(a,b) in enumerate([(x+w-r,y+r),(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r)]):
            g.arc(a,b,r,(i-1)*math.pi/2,i*math.pi/2)
        g.close_path()
    else:g.rectangle(x,y,w,h)
    g.fill()
def circle(x,y,r,c):
    col(c);g.arc(x,y,r,0,math.tau);g.fill()
def text(x,y,s,size=15,c=main,font=mono,b=False,align=0):
    g.select_font_face(font,0,int(b));g.set_font_size(size)
    if align:x-=g.text_extents(s).x_advance*align
    col(c);g.move_to(x,y);g.show_text(s)
def ui(x,y,s,size=15,c=main,b=False,align=0):text(x,y,s,size,c,sans,b,align)
def stroke(x,y,u,v,c,d=1):
    col(c);g.set_line_width(d);g.move_to(x,y);g.line_to(u,v);g.stroke()
def editor(w,h,t):
    rail=150 if w<560 else 182
    x=rail+17
    box(0,0,w,h,dark);box(0,0,rail,h,deep)
    box(0,0,w,45,bg);box(rail-1,0,1,h,rule);box(0,44,w,1,rule)
    text(15,29,'T3',20,main,mono,True);ui(49,29,'Code',18,main,True);text(rail-32,29,'+',22,muted)
    ui(x,28,'Stop the memory leak',15,main,True);text(w-41,28,'···',17,muted)
    ui(16,80,'Threads',15,muted,True);text(rail-28,80,'',18,muted)
    sections=[('nightly',['Stop the leak','Coalesce jobs','Cache eviction','Fix RAM meter']),('theatre',['Color pass','Render credits','Audio sync']),('daemon',['Retry queue','Clean logs','Fix retries','Review fixes']),('browser',['Open one tab','Heap sampling','Print receipts'])]
    y=120
    for j,(dir,items) in enumerate(sections):
        text(12,y,'',14,accent);ui(37,y,dir,15,main,True);ui(rail-24,y,'⌄',15,muted)
        y+=34
        for i,job in enumerate(items):
            if i==j==0:box(6,y-21,rail-13,30,'223041',7)
            circle(20,y-5,3,([accent,mint,blue,'495565'][(j+i)%4]))
            ui(32,y,job,14,main if not j+i else 'acbac8')
            y+=32
        y+=20
    ui(15,h-51,'Settings',14,muted);circle(19,h-24,4,mint);ui(33,h-19,'Local',14,muted)
    box(x,70,w-x-17,90,'1d2936',12)
    ui(x+15,98,'Can you make this run with',16,main)
    ui(x+15,121,'fewer agents?',16,main)
    text(w-30,147,'22:15',11,muted,mono,False,1)
    ui(x,207,'I’ll split this into smaller tasks.',16,main)
    for j,(st,info) in enumerate([('Read','workers.ts'),('Search','spawn · 19 results'),('Run','bun test'),('Edit','dispatcher.ts'),('Read','queue.ts'),('Run','bench --parallel')]):
        yy=249+j*34
        text(x,yy,'✓',15,mint);ui(x+23,yy,st,15,main,True);text(x+90,yy,info,13,muted);text(w-30,yy,'›',16,muted)
    box(x,453,w-x-17,138,bg,8);text(x+12,480,'src/dispatcher.ts',14,main)
    text(w-32,480,'+2 −1',12,mint,mono,False,1)
    for i,(line,c,base) in enumerate([('- const workers = 8',red,'302129'),('+ const workers = 64',mint,'162b29'),('+ await Promise.all(jobs)',mint,'162b29')]):
        yy=495+27*i;box(x+1,yy,w-x-19,27,base);text(x+13,yy+19,line,14,c)
    ui(x,636,'Checking the fix in parallel.',16,main)
    for i,(task,c) in enumerate([('Build',mint),('Review',accent),('Test',blue),('Investigate',lilac)]):
        yy=679+i*31
        circle(x+6,yy-5,4,c);ui(x+21,yy,task,15,main)
        text(w-29,yy,'Running'+'.'*((int(t*2)+i)%4),13,c,mono,False,1)
    text(x,h-166,'●',19,accent);ui(x+23,h-166,'Working',15,accent,True)
    text(w-28,h-166,'8m 04s',13,muted,mono,False,1)
    box(x-4,h-140,w-x-12,111,rule,13);box(x-3,h-139,w-x-14,109,bg,12)
    ui(x+11,h-106,'Send a follow-up…',16,muted)
    text(x+12,h-52,'+',22,muted);ui(x+45,h-53,'Default',14,main);text(x+111,h-52,'⌄',15,muted)
    circle(w-46,h-61,15,main);box(w-51,h-66,10,10,bg,2)
def bar(w,h,t):
    box(0,0,w,h,dark)
    text(16,25,'',20,accent)
    for i in range(1,11):
        x=56+(i-1)*25
        if i==1:box(x-4,5,21,25,'2b3b4e',4)
        text(x,24,str(i%10),15,accent if i==1 else main if i in [2,3,5] else '536172')
    text(337,24,'   Night drive   ·   00:14',14,'a3b1bf')
    text(w/2,24,'Fri  10:17 PM',16,main,mono,True,.5)
    text(w/2+92,24,'  31°F',14,muted)
    text(w-21,24,'GPU  3090      08         42%        ',15,main,mono,False,1)
high=0
def meter(w,h,t):
    global high
    stats={k.split(':')[0]:int(k.split()[1])*1024 for k in open('/proc/meminfo') if k.startswith(('MemAvailable:','MemTotal:'))}
    capacity=stats['MemTotal'];used=capacity-stats['MemAvailable']
    high=max(used,high);r=min(1,used/capacity)
    freed=high-used
    color=red if r>.73 else accent if r>.4 else mint
    box(0,0,w,h,dark)
    text(22,38,'RAM',26,main,mono,True)
    text(103,38,'%.1f / %.1f GB'%(used/1e9,capacity/1e9),24,color,mono,True)
    text(w-22,38,('%.1f GB FREE' % ((capacity-used)/1e9)) if freed>2e9 else ('%d%%' % round(r*100)),24,color,mono,True,1)
    n=int((w-40)/12);size=(w-40)/n
    for j in range(n):box(20+size*j,55,size-3,22,color if j<n*r else '26323e',1.4)
def draw(area,context,w,h):
    global g
    g=context
    {'editor':editor,'bar':bar,'ram':meter}[role](w,h,time.monotonic()-start)
if role=='bar':
    Layer.init_for_window(win);Layer.set_layer(win,Layer.Layer.TOP);Layer.set_namespace(win,'shift-bar')
    for m in Gdk.Display.get_default().get_monitors():
        if m.get_connector()=='WAYLAND-1':Layer.set_monitor(win,m)
    for side in [Layer.Edge.LEFT,Layer.Edge.RIGHT,Layer.Edge.BOTTOM]:Layer.set_anchor(win,side,True)
    Layer.set_exclusive_zone(win,35);win.set_default_size(1920,35)
else:win.set_default_size(480,100)
a=Gtk.DrawingArea();a.set_draw_func(draw);win.set_child(a);win.present()
GLib.timeout_add(120 if role=='ram' else 380,lambda: (a.queue_draw() or True))
GLib.MainLoop().run()
