"""One build tree for the integrated F1, in bay coordinates and mm."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ENG = HERE.parent
ROOT = ENG.parent
sys.path[:0] = [str(ENG/path) for path in ("return-01","twin-01")]
import profiles
import carrier
from model import Design, box, combine, move, prism, shell, ribbon
from study import carrier as long_floor
from verify import ensure, overlap, size, valid
sys.path.insert(0,str(HERE))  # Resolve this revision's checks before older studies.

P = Design(pitch=40)
LOCK = 89
THROW = 7
FWD = 82
PARK = 236
PULL = 232
SHORT = 4


def block(side, x1, x2, y1, y2, z1, z2):
    return box(x1 if side>0 else -x2,y1,z1,x2-x1,y2-y1,z2-z1)


def face(side, a, b, low, high, u, v):
    # The approved 40 mm profile, measured along Y from its inclined front.
    def at(z):
        return -40.4+.55*z
    return prism([(at(low)+u,low),(at(low)+v,low),(at(high)+v,high),
                  (at(high)+u,high)],a if side>0 else -b,b-a,yz=True)


def latch(side):
    # The sliding plate is also a shutter. The caddy owns the colored mark.
    # An outer thumb piece is a separate fitted part. Joining hardware pending.
    shaft = block(side,86,92,-31,33,17.6,22.4)
    shaft = combine(shaft,face(side,84,97.75,16,32.8,2.75,5.35))
    shaft = combine(shaft,face(side,87,91,27.7,31.3,2,6),True)
    shaft = combine(shaft,face(side,85,93,15,24,-6,-.35),True)
    shaft = combine(shaft,block(side,91,100.5,28,33,17.6,22.4))
    shaft = combine(shaft,block(side,87.5,90.5,20.5,23.5,1.35,18))
    thumb = face(side,83,95,14,25.5,-2.35,-.35)
    for x in (85.5,88.5,91.5):
        thumb = combine(thumb,face(side,x,x+1,16,23.5,-3.1,-2.25))
    post = prism([(5,4.7),(23,4.7),(8,27),(8,32.5),(5,32.5)],
                 94.5 if side>0 else -96.5,2,yz=True)
    flag = combine(post,block(side,85,96.5,-7,8,26,32.5))
    return shaft,thumb,flag


def casework(p, control, blank):
    skin = control
    tray = carrier.backplate(long_floor(p,216))
    body = blank
    # Divide the continuous reference at the two original cheek planes.
    # These are color regions of a common service assembly.
    skin = combine(skin,box(98,-100,-2,30,200,50),True)
    skin = combine(skin,box(-128,-100,-2,30,200,50),True)
    for side in (-1,1):
        # End the guide 4 mm before the rear face. Both runners abut it.
        # Relieve the last 4 mm of the deck so its backplate stays flush.
        body = combine(body,block(side,98,102,p.depth-4,p.depth,1.5,5.1))
        tray = combine(tray,block(side,97.5,102,p.depth-4,p.depth+1,1,5),True)
        # Clear the slanted cheeks even at the deliberate short-seat position.
        tray = combine(tray,block(side,97.5,102,3,7,1,5),True)
        body = combine(body,block(side,97.5,101,27.6,33.4,17.2,22.8),True)
        # 0.50 per side between pin and keyway. Straight leg reaches Y = 28.
        tray = combine(tray,block(side,80,84,3,28,1,5),True)
        tray = combine(tray,block(side,83,91,20,24,1,5),True)
        skin = combine(skin,face(side,78.65,92.35,17.25,22.75,-1,4),True)
        skin = combine(skin,face(side,87.25,90.75,28,31,-1,4),True)
    return body,skin,tray


def build():
    bodies = {}
    def add(name,shape,group,color):
        ensure(name not in bodies,"duplicate "+name)
        bodies[name] = dict(shape=shape,group=group,color=color,name=name,file=name+".stl")
    p = P
    blank = shell(p)
    nose = profiles.shape(p,"same")[0]
    housing,center,tray = casework(p,nose,blank)
    add("housing",housing,"fixed","#465259")
    for n,delta in [("upper",40),("lower",-40)]:
        add(n+"Shell",move(blank,z=delta),"fixed","#535d62")
        add(n+"Blank",move(nose,z=delta),"fixed","#354148")
        add(n+"Floor",move(long_floor(p,216),z=delta),"fixed","#3b4145")
    add("bridge",center,"nose","#343e45")
    for key,s in (("left",-1),("right",1)):
        rail = ribbon(p,s)
        for n,z in [("Top",0),("Base",-40)]:
            add(key+n+"Ribbon",move(rail,z=z),"fixed","#db502c")
        trim = combine(nose,box(-120 if s>0 else -98,-100,-2,218,200,50),True)
        add(key+"Cap",trim,"nose","#e53d28" if s>0 else "#dbcfb0")
        shaft,pad,flag = latch(s)
        add(key+"Bolt",shaft,key,"#89a4aa")
        add(key+"Thumb",pad,key,"#f5b04a")
        add(key+"Flag",flag,"tray","#47f2b2")
        # A passive identification strip. One mark for A and two for B.
        add(key+"Band",face(s,3,70,14,27,-.6,0),"nose","#131d23")
        for j in range(1 if s<0 else 2):
            x = 12+5*j
            add(key+"Index"+str(j),face(s,x,x+2.5,17,24,-1,-.6),"nose",
                "#e9dcc2" if s<0 else "#ff5033")
    profile = json.loads((ENG/"twin-01"/"pi4b.json").read_text(encoding="utf8"))
    for label in ("A","B"):
        board = carrier.Board(label,profile)
        tray = board.populate(tray)
        for n,shape in board.parts().items():
            color = {"board":"#16836f","lead":"#efa738"}.get(n.split("-")[-1],"#a4b4bc")
            add(n,shape,"tray",color)
    add("deck",tray,"tray","#eb492e")
    return bodies


def offsets(left=1,right=1,forward=0,park=0,pull=0):
    # 1 = locked. The user removes the complete front with both bolts aboard.
    x,y = -park,-forward
    return dict(fixed=[0,0,0],nose=[x,y,0],left=[x+(1-left)*THROW,y,0],
                right=[x-(1-right)*THROW,y,0],tray=[0,-pull,0])


def poses():
    keys = [(1,"Seated",{}),(17,"Release A",dict(left=0))]
    def pose(t,label,f=0,k=0,d=0):
        keys.append((t,label,dict(left=0,right=0,forward=f,park=k,pull=d)))
    pose(30,"Both clear")
    pose(50,"Front clear",FWD)
    pose(74,"Supported at left",FWD,PARK)
    pose(108,"Grip clear",FWD,PARK,160)
    pose(129,"Fully withdrawn",FWD,PARK,PULL)
    pose(157,"Bench",FWD,PARK,PULL)
    pose(197,"Reseat",FWD,PARK)
    pose(221,"Align",FWD)
    pose(242,"Front seated")
    keys.extend([(255,"Secure A",dict(right=0)),(268,"Secure B",{}),(284,"Home",{})])
    return [dict(frame=t,label=label,offsets=offsets(**args)) for t,label,args in keys]
