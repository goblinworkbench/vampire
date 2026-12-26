"""Lead-in for the terminal. Emit BGRA directly, with no frame files."""
import cairo,math,sys
s=cairo.ImageSurface(cairo.FORMAT_RGB24,1920,1080)
g=cairo.Context(s)
def color(hex,alpha=1):
    g.set_source_rgba(*(n/255 for n in bytes.fromhex(hex)),alpha)
def rect(x,y,w,h,c):
    color(c);g.rectangle(x,y,w,h);g.fill()
def put(x,y,t,size,c,bold=0):
    g.select_font_face('JetBrainsMono Nerd Font',0,bold);g.set_font_size(size)
    color(c);g.move_to(x,y);g.show_text(t)
def ease(t):
    u=min(1,max(t,0))
    return u*u*(3-2*u)
def typein(t,at,msg,dt,y):
    n=int(max(0,t-at)/dt)
    put(274,y,msg[:n],68,'f6f6f6',1)
    if 0<=n<=len(msg) and at<=t:rect(275+n*41,y-61,35,77,'82baff')
for f in range(102):
    t=f/30
    rect(0,0,1920,1080,'101011')
    g.save()
    z=.98+.032*t+.024*math.exp(-((t-2.26)/.1)**2)
    g.translate(960,540);g.scale(z,z);g.translate(-960,-540)
    put(210,212,'open',54,'a5a5a6',1);put(338,212,'code',54,'f5f5f5',1)
    put(528,212,'/ build',54,'919192')
    put(1575,212,'#003',51,'8c8c8c')
    rect(212,302,1496,265,'222223')
    rect(212,302,10,265,'79b8ff')
    typein(t,.00,'make a hello world app',.044,406)
    typein(t,1.03,'keep it lightweight.',.041,507)
    if t>=1.94:
        busy=t<2.45
        put(218,706,'⠸⠼⠴⠦⠇⠋'[f%6] if busy else '✓',67,'97d49b',1)
        count=int(1842*ease((t-1.95)/.47))
        put(302,706,('Adding ' if busy else 'Added ')+f'{count:,} packages',66,'f5f5f5',1)
    if t>=2.53:put(302,816,'0 vulnerabilities',45,'929293')
    if t>=2.74:put(302,895,'1,841 looking for funding',45,'929293')
    g.restore()
    s.flush();sys.stdout.buffer.write(s.get_data())
