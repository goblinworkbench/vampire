"""An original looping, silent dashcam short on the corner monitor."""
import cairo,math,sys,random
R=random.Random(4)
s=cairo.ImageSurface(cairo.FORMAT_RGB24,640,360);p=cairo.Context(s)
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def ink(c):p.set_source_rgb(*rgb(c))
def shape(c,*pts):
    ink(c);p.move_to(*pts[0])
    for v in pts[1:]:p.line_to(*v)
    p.close_path();p.fill()
def rect(c,x,y,w,h):ink(c);p.rectangle(x,y,w,h);p.fill()
def disk(c,x,y,r):ink(c);p.arc(x,y,r,0,math.tau);p.fill()
def tree(x,y,h,c):
    shape(c,(x,y-h),(x+0.17*h,y-h*.42),(x+.1*h,y-h*.44),(x+.24*h,y),(x-.24*h,y),(x-.10*h,y-.44*h),(x-.16*h,y-.42*h))
g=cairo.LinearGradient(0,0,0,227)
for at,c in [(0,'132449'),(.35,'71426d'),(.73,'fd8663'),(1,'ffe2a9')]:g.add_color_stop_rgb(at,*rgb(c))
for f in range(144):
    t=f/144
    p.set_source(g);p.paint()
    disk('fff1bc',409,143,56)
    for i in range(4):
        rect('fa906a',335,151+i*9,150,1+i*.75)
    for j,col in enumerate(['b66063','663b60','382b4e','1a1c36']):
        shape(col,(0,250),*((i,170+j*16+math.sin(i*.026+j*3)*9+math.cos(i*.04+j)*3-abs(i-300)*.25) for i in range(0,650,10)),(640,251))
    rect('191628',0,222,640,150)
    def road(u):return 322+26*math.sin((t*2-u)*math.pi)*u**.7,217+176*u**1.7
    for i in range(80):
        u=i/80;v=u+.0125;x,y=road(u);a,b=road(v)
        shape('353045',(x-u*370,y),(x+u*370,y),(a+v*370,b+1),(a-v*370,b+1))
        for k in (-318,318):shape('ecb188',(x+k*u,y),(x+(k+6)*u,y),(a+(k+6)*v,b+1),(a+k*v,b+1))
    for i in range(8):
        u=((i+t*12)/8)%1;v=u+.05;x,y=road(u);a,b=road(v)
        shape('ffd483',(x-6*u,y),(x+6*u,y),(a+6*v,b),(a-6*v,b))
    for i in range(22):
        u=((i+t*12)/22)%1
        x,y=road(u)
        for side in [-1,1]:tree(x+side*(427+64*(i%2))*u,y,295*u*(1+(i%3)*.4),'151528')
    for i in range(6):
        u=((i+t*4)/6)%1
        x,y=road(u);x-=411*u
        rect('171326',x,y-367*u,10*u,365*u);rect('171326',x-24*u,y-337*u,54*u,6*u)
        v=u+.1667;a,b=road(v);a-=411*v
        ink('171326');p.set_line_width(1.8*u+.6);p.move_to(x,y-330*u);p.curve_to((x+a)/2,y-315*u,(x+a)/2,b-305*v,a,b-330*v);p.stroke()
    s.flush();sys.stdout.buffer.write(s.get_data())
