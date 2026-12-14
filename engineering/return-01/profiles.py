"""Return the lower face toward the shell. The wall interface stays fixed."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/"deep-front"
sys.path.insert(0,str(PREVIOUS))
import front
from model import Design, combine, move, prism, shell
from study import gauges, section
from verify import ensure, overlap, size, valid

MODES = ("stock","trim","same","foot")
DEPTH = 36
RISE = 8
RETURN = 8


def span(profile,x=-98,width=196):
    return prism(profile,x,width,yz=True)


def shape(p,mode,rise=RISE,run=RETURN):
    """Y runs rearward. Advance moves the display toward the user."""
    ensure(.8<rise<9.6 and run>0,"keep the bevel between the lip and display")
    h = p.pitch
    m = p.setback/h
    advance = {"stock":0,"trim":0,"same":rise*m,"foot":rise*m+run}[mode]
    def face(z):
        return m*z-DEPTH-advance
    z0, lip, top, ceiling = .4,1.2,h-.4,h-2.4
    if mode=="stock":
        inner = [(face(lip)+2.4,lip),(face(ceiling)+2.4,ceiling)]
        skin = front.housing(p,DEPTH)
        lost = 0
    else:
        turn = z0+rise
        y = face(turn)
        foot = (y+run,z0)
        # Keep 2.4 mm of horizontal section in both legs. The return
        # measures 2.4/sqrt(2) normal to the surface at a 45 degree angle.
        inner = [(y+run*(turn-lip)/rise+2.4,lip),(y+2.4,turn),
                 (face(ceiling)+2.4,ceiling)]
        skin = span([foot,(0,z0),(0,lip),*inner,(21.2,ceiling),
                     (21.2,top),(face(top),top),(y,turn)])
        cheek = [foot,(m*z0-.8,z0),(m*top-.8,top),(face(top),top),(y,turn)]
        for x in (-109.5,98):
            skin = combine(skin,span(cheek,x,11.5))
        lost = .5*(m+run/rise)*(turn-lip)**2
    # Same reference plane across the open back for every alternative.
    space = span([*inner,(21.2,ceiling),(21.2,lip)])
    expected = 196*((ceiling-lip)*advance-lost)/1000
    return skin,space,advance,expected


def experiment(p,mode,control,baseline,wire,bay):
    skin,space,advance,expected = shape(p,mode)
    s = dict(skin=skin,pack=move(baseline["deep"],y=20-DEPTH-advance),
             floor=baseline["floor"],board=baseline["board"],shell=bay,wire=wire,
             plug=front.box(89,29,12,10,12,8))
    tests = front.test(p,DEPTH+advance,s)
    def dimension(name,v,want):
        tests.append(dict(name=name,actual=v,expected=want,passed=abs(v-want)<1e-5))
    def contact(name,a,b,hit=False):
        v = overlap(a,b)
        tests.append(dict(name=name,common_mm3=round(v,8),
                          expected="blocked" if hit else "clear",passed=(v>1e-5)==hit))

    stock,stock_space = control
    gain = (valid(space)-valid(stock_space))/1000
    change = size(stock)[1]-size(skin)[1]
    dimension("cavity difference cm3",gain,expected)
    dimension("change in exterior depth mm",change,
              dict(stock=0,trim=-RISE*22/p.pitch,same=0,foot=RETURN)[mode])
    dimension("top return Y",size(skin)[4],21.2)
    dimension("lower lip vertical clearance",size(s["floor"])[2]-1.2,.7)
    contact("gross cavity / skin",space,skin)
    lower = move(skin,z=-p.pitch)
    hand = baseline["finger"]
    for d in (0,8,16,32):
        for name,part in (("ribs",s["floor"]),("payload",s["board"]),("lower",lower)):
            contact(f"approach Y{-d} / {name}",move(hand,y=-d),part)
    contact("touch middle rib",move(hand,z=-.15),s["floor"],True)
    contact("straight pinch from below",move(hand,z=-22.5),lower,True)
    # The upper display plane, not the lower return, sets these two margins.
    board_gap,wire_gap = front.gaps(p,DEPTH+advance)
    measurements = dict(gain=round(gain,5),boardGap=round(board_gap,5),
                        wireGap=round(wire_gap,5),advance=round(advance,5),
                        depthChange=round(change,5))
    return s,space,measurements,tests
