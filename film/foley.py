"""Original stereo Foley. Filtered air, switches, tooth clicks, paper, glass and suction."""
from math import exp,cos,sin,tau,pi,tanh
from array import array
import random,wave,sys
rng=random.Random(412)
rate=48000
n=rate*25
left=array('f',[0])*n
right=array('f',[0])*n
def tap(t,d,v,hz,tail=None,noise=0,pan=0,decay=5,attack=.002,filter=.6):
    if t>=15.61:t+=25/30
    phase=0
    low=0
    a=.72*(1-pan)**.5;b=.72*(1+pan)**.5
    for j in range(int(d*rate)):
        i=int(t*rate)+j
        if not 0<=i<n:continue
        u=j/(rate*d)
        f=hz+((tail if tail!=None else hz)-hz)*u
        phase+=tau*f/rate
        low+=filter*(rng.random()*2-1-low)
        env=min(1,j/(attack*rate))*exp(-u*decay)*min(1,(1-u)*28)
        m=env*v*((1-noise)*sin(phase)+noise*low)
        left[i]+=a*m;right[i]+=b*m
def click(t,v=1,p=0):
    tap(t,.021,.27*v,3500,1050,.75,p,6,.00035)
    tap(t+.002,.046,.145*v,266,130,.31,p,6,.001)
    tap(t+.037,.025,.088*v,1600,710,.85,p,6,.001)
def thunk(t,v=1):
    tap(t,.31,.47*v,146,36,.08,0,4,.002)
    tap(t,.17,.47*v,360,91,.84,0,6,.001,.39)
    tap(t+.04,.43,.17*v,72,40,.04,0,4,.021)
def air(t,d,v,p=0):
    tap(t,d,v,120,54,.98,p,1.1,d*.42,.129)
def chirp(t,lo,hi,v=.18):
    tap(t,.155,v,lo,hi,.04,.1,3,.018)
    tap(t+.025,.28,v*.35,2*lo,2*hi,.05,-.16,5,.017)
# Spacebar, switches and one very large install.
for at,count,dt in [(0,22,.044),(1.03,20,.041)]:
    for k in range(1,count+1):
        click(at+dt*k+rng.uniform(-.009,.009),rng.uniform(.35,.79),rng.uniform(-.44,.44))
click(1.914,1.3)
for j in range(16):click(1.98+.48*(j/16)**.56,.35+j*.04,(j-8)*.043)
thunk(2.45,.81)
click(2.53,.68);click(2.74,.63)
chirp(3.405,490,960,.14)
# The fan revs up, then loses power the instant the seat lets go of the tab.
for j in range(114):
    t=4.42+j*.094
    if t>15.14:break
    v=min(1,.18+(t-4.4)*.65)
    tap(t,.168,.13*v,78,79,.88,(-1 if j%2 else 1)*.31,1.4,.073,.075)
thunk(4.51,1.06);air(4.28,.34,.74)
click(5.44);click(6.45,.83);click(7.43)
chirp(7.5,1170,660,.24)
for j,at in enumerate([8.17,8.42,8.73,9.02]):
    air(at,.30,.67,-.65+j*.21);tap(at,.27,.127,146,39,.38,-.65+j*.21,2.1,.07,.08)
thunk(9.43,.6);click(9.55,.74)
air(9.82,.24,.52);click(10.05,.72)
for at in [10.39,11.39,12.39,13.39,14.39]:
    tap(at,.135,.17,232,62,.08,0,6,.002)
    tap(at+.071,.15,.145,164,54,.09,0,5,.004)
tap(11.27,.28,.13,431,112,.42,-.2,3,.032)
air(12.17,.32,.58,.24)
air(13.66,.72,1)
tap(13.68,.66,.144,104,442,.1,0,.8,.4)
# Bite and collapse. Unsynchronised paper crackle followed by a tiny final gulp.
thunk(14.46,1.23)
for i in range(49):
    t=14.44+rng.random()*.67
    tap(t,rng.uniform(.016,.067),rng.uniform(.1,.31),rng.randrange(1060,4800),139,.97,rng.uniform(-.39,.39),5,.0003)
for i in range(6):
    t=14.55+i*.083
    tap(t,.13,.23,140+43*i,435+110*i,.06,.18-i*.058,1.8,.028)
tap(14.56,.62,.33,65,199,.41,0,1.6,.1,.08)
tap(15.25,.23,.36,268,43,.05,0,4,.009)
air(15.26,.30,.82);chirp(15.42,418,675,.13)
tap(15.54,.76,.22,321,46,.55,0,2.5,.035,.09)
for t in [15.61,15.82,16.05]:air(t,.114,.47,-.2)
air(16.18,.53,.71,.31);air(16.48,.36,.69,.1)
thunk(16.93,1.07);click(16.98,1.18);click(17.095,.69)
tap(17.22,.68,.14,1680,1675,.01,0,5,.002)
tap(17.22,.78,.069,2404,2398,.02,.04,5,.002)
air(18.93,.5,.84,-.28)
thunk(19.55,.76)
chirp(21.94,1170,660,.25)
air(22.68,.59,.48);tap(22.68,.64,.09,162,81,.51,-.08,2.1,.19,.08)
data=array('h')
for a,b in zip(left,right):
    data.append(int(30200*tanh(a*2.15)))
    data.append(int(30200*tanh(b*2.15)))
if sys.byteorder=='big':data.byteswap()
with wave.open('effects.wav','wb') as w:
    w.setparams((2,2,rate,0,'NONE','NONE'))
    w.writeframes(data.tobytes())
