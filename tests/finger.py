# Talks only to the private socket inside tests/hidden.sh
import os,sys,time,math
sys.path.insert(0,'/')
import pointer as p
assert os.environ['XDG_RUNTIME_DIR']=='/run/v' and os.environ['WAYLAND_DISPLAY']=='wayland-1'
s,v=p.connect_virtual_pointer('/run/v/wayland-1')
def go(x,y):
    s.sendall(p.vp_motion_abs(v,round(x),round(y),3200,1080)+p.vp_frame(v))
def click():
    for state in (1,0):
        s.sendall(p.vp_button(v,p.BTN_CODES['left'],state)+p.vp_frame(v))
        time.sleep(.061)
x,y=(82,82)
for arg in sys.argv[1:]:
    if arg=='click':click()
    elif ',' in arg:
        a,b,dt=map(float,arg.split(','))
        t=time.monotonic()
        while time.monotonic()-t<dt:
            u=(time.monotonic()-t)/dt;e=u*u*(3-2*u)
            go(x+(a-x)*e+math.sin(e*math.pi)*20,y+(b-y)*e)
            time.sleep(.008)
        go(a,b);x,y=a,b
    else:time.sleep(float(arg))
