"""One-off wallpaper for the isolated set. Vector artwork in logical pixels."""
import os
assert os.environ["XDG_RUNTIME_DIR"]=="/run/v" and os.environ["WAYLAND_DISPLAY"]=="wayland-1"
import ctypes,gi,math,random,cairo
ctypes.CDLL('libgtk4-layer-shell.so',mode=ctypes.RTLD_GLOBAL)
gi.require_version('Gtk','4.0')
gi.require_version('Gtk4LayerShell','1.0')
from gi.repository import Gtk, Gtk4LayerShell as Layer, Gdk,GLib
random.seed(1867)
surface=cairo.ImageSurface(cairo.FORMAT_RGB24,1920,1080)
p=cairo.Context(surface)
def rgb(s):return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
def c(s): p.set_source_rgb(*rgb(s))
def dot(x,y,r,col):
    c(col);p.arc(x,y,r,0,math.tau);p.fill()
def shape(col,*pts):
    c(col);p.move_to(*pts[0])
    for a in pts[1:]:
        if len(a)==2:p.line_to(*a)
        else:p.curve_to(*a)
    p.close_path();p.fill()
dark='191731'; plum='2c244a'; pink='fc9491'; cream='ffe7a0'
g=cairo.LinearGradient(0,0,0,1080)
for at,col in [(0,'222344'),(.33,'554479'),(.55,'a1618c'),(.73,'f28b87'),(1,'e69068')]:g.add_color_stop_rgb(at,*rgb(col))
p.set_source(g);p.paint()
for _ in range(120):
    x,y=random.randrange(1920),random.randrange(610)
    if 630<x<1290 and y<290:continue
    r=random.choice([1,1,1.5,2,2,3,4])
    dot(x,y,r*.75,'e4b8bf')
    if r>3:shape(cream,(x-7,y),(x-1,y-1),(x,y-10),(x+1,y-1),(x+7,y),(x+1,y+1),(x,y+10),(x-1,y+1))
for base in [190,1580]:
    for i in range(6):
        x,y=base+random.randint(-280,280),random.randint(295,655)
        s=random.uniform(.58,1.4)
        p.save();p.translate(x,y);p.scale(s,s)
        shape('855886' if y>480 else '57457b',(-180,0),(-115,-5,-84,-4,-47,-12),(-30,-29,-5,-18,6,-21),(41,-48,71,-31,88,-13),(131,-11,136,-6,200,0))
        p.restore()
dot(1615,285,147,'da959f');dot(1615,285,142,cream)
for x,y,r in [(1561,220,25),(1712,266,15),(1541,246,9),(1676,353,23),(1641,369,8),(1582,328,10)]:dot(x,y,r,'f7cc91')
for x,y,s in [(1573,324,1),(1658,280,.66),(1714,321,.44),(1511,374,.54),(1765,213,.57)]:
    p.save();p.translate(x,y);p.scale(s,s)
    shape(plum,(-33,-14),(-16,-17,-8,-7,-4,-6),(-5,-14),(0,-9),(5,-13),(4,-4),(11,-10,22,-12,32,-6),(23,-4,20,0,21,5),(15,3,7,4,0,13),(-5,4,-12,0,-19,0),(-18,-8,-28,-13,-33,-14))
    p.restore()
shape('66466d',(0,775),(260,690,365,698,500,755),(1270,776),(1522,774,1745,603,1920,600),(1920,1080),(0,1080))
shape('43355f',(0,596),(315,654,367,815,932,899),(1523,911,1647,741,1920,729),(1920,1080),(0,1080))
def fir(x,y,h,col):
    p.save();p.translate(x,y);p.scale(h/100,h/100)
    shape(col,(-4,0),(-3,-18),(-26,-14),(-10,-42),(-21,-36),(-5,-68),(-12,-65),(0,-100),(13,-63),(8,-65),(22,-35),(13,-40),(26,-16),(4,-19),(4,0));p.restore()
def tower(x,y,h,w,col,slant=0):
    p.save();p.translate(x,y);p.rotate(slant);p.scale(w/100,h/360)
    shape(col,(-51,0),(-37,-208),(-47,-221),(-47,-248),(-67,-248),(-21,-261,0,-362,2,-370),(10,-329,35,-270,64,-248),(46,-248),(46,-219),(37,-206),(48,0))
    p.rectangle(-.8,-403,4,60);c(col);p.fill()
    shape('ff545d',(2,-402),(25,-405,38,-393,70,-402),(46,-393,65,-388,88,-390),(65,-376,22,-398,2,-385))
    for yy in (-201,-143,-85):
        for xx in (-18,7):
            if random.random()<.4: continue
            shape(cream,(xx,yy+28),(xx-1,yy+7),(xx+5,yy-1),(xx+11,yy+8),(xx+12,yy+28))
    p.restore()
tower(98,640,246,74,plum,-.12)
tower(245,625,365,92,plum,.105)
tower(329,660,214,64,plum,.06)
shape(plum,(78,676),(95,506),(302,482),(380,658))
tower(169,651,230,74,dark,-.1)
tower(279,654,188,76,dark,.06)
shape(dark,(148,677),(163,548),(198,540),(223,482),(276,547),(281,681))
dot(221,546,11,cream)
shape(dark,(0,609),(138,577,295,573,390,669),(457,773,474,901,888,973),(1882,1072),(1920,1080),(0,1080))
for i in range(31):
    x=random.randint(1450,1940);y=1000-(x-1450)*.48
    fir(x,y+8,random.uniform(50,245),plum)
shape(plum,(0,920),(325,828,731,968,1197,979),(1436,985,1758,752,1920,760),(1920,1080),(0,1080))
shape(dark,(0,821),(260,798,524,990,960,1007),(1506,1000,1645,859,1920,822),(1920,1080),(0,1080))
for x,y,h in [(20,887,355),(99,940,267),(292,947,198),(392,986,132),(1510,978,146),(1730,890,203),(1853,885,340),(1921,876,272)]:
    fir(x,y,h,dark)
for x,y,h,a in [(1562,976,70,-.15),(1677,927,117,.125),(1609,961,52,.15),(334,966,80,.13),(210,934,120,-.16)]:
    p.save();p.translate(x,y);p.rotate(a);p.scale(h/100,h/100)
    c(dark);p.rectangle(-9,-100,18,110);p.rectangle(-28,-78,56,16);p.fill();p.restore()
Gtk.init()
w=Gtk.Window()
Layer.init_for_window(w);Layer.set_layer(w,Layer.Layer.BACKGROUND)
Layer.set_namespace(w,'evening')
for mon in Gdk.Display.get_default().get_monitors():
    if mon.get_connector()=='WAYLAND-1':Layer.set_monitor(w,mon)
for side in (Layer.Edge.LEFT,Layer.Edge.RIGHT,Layer.Edge.TOP,Layer.Edge.BOTTOM):Layer.set_anchor(w,side,True)
Layer.set_exclusive_zone(w,-1)
def render(area,ctx,width,height):ctx.set_source_surface(surface);ctx.paint()
a=Gtk.DrawingArea();a.set_draw_func(render);w.set_child(a);w.present()
GLib.MainLoop().run()
