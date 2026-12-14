"""F1 alternate pressure tabs and flush registration marks. All distances in mm."""
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
ENG, ROOT = HERE.parent, HERE.parents[1]
LIVE = ENG/"live-01"
sys.path.insert(0,str(LIVE))
import assembly as a
sys.path.insert(0,str(HERE))
import caps
import rail

CREAM = "#fff1c7"
RED = "#e73e23"
YELLOW = "#ffae39"
CENTER = 31.6
LEGEND = {
    "L":[(0,6),(1.95,6),(1.95,1.6),(6,1.6),(6,0),(0,0)],
    "O":[(0,.95),(.95,0),(6.05,0),(7,.95),(7,5.05),(6.05,6),(.95,6),(0,5.05)],
    "C":[(0,.95),(.95,0),(6.8,0),(6.8,1.6),(2,1.6),(2,4.4),(6.8,4.4),
         (6.8,6),(.95,6),(0,5.05)],
    "K":[(0,0),(2,0),(2,2.35),(2.9,2.35),(4.9,0),(7.4,0),(4.65,3.12),
         (7.3,6),(4.9,6),(2.9,3.85),(2,3.85),(2,6),(0,6)]
}


def mark(side,points,z=0):
    return rail.section(a,side,points,109.70,110,z)


def pointers(side,upper):
    # Matching, opposing delta prints. Their tips coincide in Y when seated.
    sign = 1 if upper else -1
    tip = -8.66 if upper else -10.50
    return mark(side,[(CENTER,tip),(CENTER+3.25,tip+3.75*sign),
                      (CENTER-3.25,tip+3.75*sign)],40)


def graphics(side):
    # Original block capitals. The arrow follows -Y on both sides. Reading
    # order reverses around the product, so no letters get mirrored.
    out = {"Tip":pointers(side,True)}
    for i,y in enumerate((37.8,41.35)):
        out["Arrow"+str(i)] = mark(side,[(y,0),(y+1.76,3.2),(y+4.16,3.2),
                        (y+2.4,0),(y+4.16,-3.2),(y+1.76,-3.2)],40)
    for j,(letter,path) in enumerate(LEGEND.items()):
        def glyph(points):
            return mark(side,[(64+side*(-15.7+j*8.15+u+.20*(v-3)),v-3)
                              for u,v in points],40)
        piece = glyph(path)
        if letter=="O":
            piece = a.combine(piece,glyph([(2,1.6),(5,1.6),(5,4.4),(2,4.4)]),True)
        out[letter]=piece
    return out


def parts():
    p=a.P
    out={}
    def add(name,shape,group="fixed",color="#424e56"):
        a.ensure(name not in out,name)
        out[name] = dict(name=name,shape=shape,group=group,color=color,file=name+".stl")
    body=rail.wall(a,a.shell(p))
    nose=a.profiles.shape(p,"same")[0]
    # Registration prints recessed in all three cases, even an unused upper rail.
    for s,key in [(-1,"left"),(1,"right")]:
        printmark=pointers(s,False)
        body=a.combine(body,printmark,True)
        for suffix,z in [("Upper",40),("Middle",0),("Lower",-40)]:
            add(key+suffix+"Datum",a.move(printmark,z=z),color=CREAM)
    for name,z in (("lower",-40),("upper",40)):
        add(name+"Shell",a.move(body,z=z),color="#48545c")
        add(name+"Blank",a.move(nose,z=z),color="#354148")
        add(name+"Floor",a.move(a.long_floor(p,216),z=z),color="#3b4145")
    tray=a.carrier.backplate(a.long_floor(p,216))
    for s in (-1,1):
        body=a.combine(body,a.block(s,98,102,216,220,1.5,5.1))
        for y,end in [(3,7),(216,221)]:
            tray=a.combine(tray,a.block(s,97.5,102,y,end,1,5),True)
    body,bridge,pairs=caps.apply(a,body,nose)
    add("housing",body)
    add("bridge",bridge,"nose","#343e45")
    for s,key in [(-1,"left"),(1,"right")]:
        cap,hook=pairs[s]
        add(key+"Cap",cap,"nose",RED if s>0 else "#ecdfbe")
        add(key+"Hook",hook,key,YELLOW)
        add(key+"Band",a.face(s,3,88,14,27,-.6,0),"nose","#101c23")
        for j in range(1 if s<0 else 2):
            x = 12+5*j
            add(key+"Index"+str(j),a.face(s,x,x+2.5,17,24,-1,-.6),"nose",CREAM if s<0 else RED)
        strip,tooth=rail.parts(a,s)
        ink=graphics(s)
        for tool in ink.values():
            strip=a.combine(strip,tool,True)
        for suffix,z in (("Top",0),("Base",-40)):
            moving = s>0 and z<0
            group="rail" if moving else "fixed"
            def put(part,solid,g,color):
                add(key+suffix+part,a.move(solid,z=z),g,color)
            put("Ribbon",strip,group,RED)
            put("Key",tooth,"tooth" if moving else "fixed","#ff8540")
            for name,solid in ink.items():
                put("Ink"+name,solid,group,CREAM)
    profile=json.loads((ENG/"twin-01/pi4b.json").read_text(encoding="utf8"))
    for label in "AB":
        board=a.carrier.Board(label,profile)
        tray=board.populate(tray)
        for name,shape in board.parts().items():
            color={"board":"#16836f","lead":"#efa738"}.get(name.split("-")[-1],"#a4b4bc")
            add(name,shape,"tray",color)
    add("deck",tray,"tray",RED)
    return out


def offset(press=0,forward=0,park=0,pull=0,back=0,down=0):
    return dict(fixed=[0,0,0],nose=[-park,-forward,0],left=[-park+press,-forward,0],
                right=[-park-press,-forward,0],tray=[0,-pull,0],rail=[0,back,0],tooth=[0,back,-down])


def poses():
    f,k,d,c,q=a.FWD,a.PARK,a.PULL,caps.STROKE,rail.STROKE
    paths=[(1,"Home",()),(14,"Squeeze",(c,)),(42,"Front clear",(c,f)),(70,"Refit",(c,)),
           (82,"Caps latched",()),(100,"Tab down",(0,0,0,0,0,q)),
           (120,"Short",(0,0,0,0,5,q)),(163,"Ribbon out",(0,0,0,0,202,q)),
           (208,"Aligned",(0,0,0,0,0,q)),(220,"Ribbon locked",()),
           (242,"Press both",(c,)),(265,"Lift free",(c,f)),(288,"Park",(c,f,k)),
           (333,"Caddy out",(c,f,k,d)),(378,"Caddy home",(c,f,k)),(401,"Align front",(c,f)),
           (424,"Return",(c,)),(436,"Closed",())]
    return [dict(frame=t,label=n,offsets=offset(*values)) for t,n,values in paths]
