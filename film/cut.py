"""Frame-accurate 30 fps edit. All the desktop inserts come from one continuous take."""
import json
clips=[]
def shot(name,at,n,source='seat',start=0,center=None):
    c=dict(id=name,src=source,track=0,at=at,duration=n,audio=False)
    c['in']=start
    if center:
        # Bloodshot rect places the whole plate in canvas coordinates.
        x,y,z=center
        def even(v):return round(v/2)*2
        c['rect']=[even(960-x*z),even(540-y*z),even(1920*z),even(1080*z)]
    clips.append(c)
shot('build',0,102,'opening')
shot('hello',102,33,start=0,center=(960,846,2.20))
shot('bill',135,28,start=0,center=(960,243,2.22))
shot('one',163,32,start=0,center=(835,341,3.43))
shot('escalate',195,50,start=0,center=(960,324,2.16))
# Cut on motion, return to the unbroken visit at source frame 50.
base=195
def visit(name,src,end,center=None):shot(name,base+src,end-src,start=src,center=center)
visit('flight',50,97)
visit('clipboard',97,140,(962,580,2.30))
visit('stake',140,180,(842,584,3.42))
visit('last_heart',180,219,(962,580,2.30))
visit('inhale',219,235,(840,585,3.27))
visit('bite',235,261,(952,752,1.59))
visit('release',261,272)
shot('reclaimed',467,29,start=260,center=(960,243,2.22))
base+=25
visit('napkin',276,297,(880,572,2.64))
visit('paper',297,314)
visit('obituary',314,377,(960,804,1.82))
shot('another_call',597,132,'ending')
assert all(a['at']+a['duration']==b['at'] for a,b in zip(clips,clips[1:]))
cuts={c['id']:c['at'] for c in clips}
clips.append(dict(id='effects',src='sound',track=1,at=0,duration=729,video=False,**{'in':0}))
print(json.dumps(dict(version=1,size=[1920,1080],rate='30',markers=cuts,
     media=dict(opening='start.mp4',seat='vampire.mp4',ending='end.mp4',sound='effects.wav'),
     clips=clips),indent=2))
