"""Regression probes on assembled BReps and prescribed linear travel."""
from functools import cache
from itertools import combinations
from math import ceil, dist
from form import a, rail, caps, offset, poses, CENTER
import access

EPS=1e-5


def check(bodies):
    shape={n:p["shape"] for n,p in bodies.items()}
    bounds={n:a.size(s) for n,s in shape.items()}
    pairs=list(combinations(shape,2))

    @cache
    def volume(n,m,d):
        b,c=bounds[n],bounds[m]
        if any(b[i+3]<=c[i]+v+1e-8 or c[i+3]+v<=b[i]+1e-8 for i,v in enumerate(d)):
            return 0.
        return a.overlap(shape[n],a.move(shape[m],*d))

    def pose(name,positions,want=()):
        seen={}
        delta={}
        for n,m in pairs:
            keys=bodies[n]["group"],bodies[m]["group"]
            if keys not in delta:
                u,v=(positions[k] for k in keys)
                delta[keys]=tuple(round(j-i,8) for i,j in zip(u,v))
            hit=volume(n,m,delta[keys])
            if hit>EPS:
                seen[" / ".join(sorted((n,m)))]=round(hit,6)
        a.ensure(set(seen)=={" / ".join(sorted(p)) for p in want},f"{name}: {seen}")
        return seen

    cases=poses()
    a.ensure(offset()==cases[0]["offsets"]==cases[-1]["offsets"],"Closure")
    pose("Start",offset())
    locations={"Start":1}
    for start,end in zip(cases,cases[1:]):
        u,v=start["offsets"],end["offsets"]
        distance=max(dist(u[g],v[g]) for g in u)
        step=.25 if distance<=2 else (1 if distance<=5 else (5 if distance<=100 else 10))
        count=ceil(distance/step)
        for i in range(1,count+1):
            p={g:[x+(y-x)*i/count for x,y in zip(u[g],v[g])] for g in u}
            pose(end["label"],p)
        locations[end["label"]]=count
        print(end["label"],count,flush=True)

    blocked={}
    for name,s in [("right",1),("left",-1)]:
        hook=name+"Hook"
        for displacement in (0,1.5):
            p=offset(caps.STROKE,forward=1)
            p[name][0]=-s*displacement
            blocked[name+str(displacement)]=pose(name,p,[(hook,"housing")])
        blocked[name+"Stop"]=pose(name,dict(offset(),**{name:[-s*2.5,0,0]}),
                                  [(hook,name+"Cap")])
    # Intentionally lost automatic rejection of short seating in live-01.
    pose("4 mm short, still latched",offset(pull=4))
    pose("4 mm short, both pressed",offset(press=2,pull=4))
    key="rightBaseKey"
    strip="rightBaseRibbon"
    pose("Axial key clearance",offset(back=.30))
    for distance in (.4,1):
        blocked["key+"+str(distance)]=pose("Raised key",offset(back=distance),[(key,"housing")])
    pose("forward clearance",offset(down=2,back=-.8))
    blocked["forward"]=pose("Forward stop",offset(down=2,back=-1),
                            [(strip,"housing"),(strip,"lowerShell")])
    blocked["overpress"]=pose("Stop",offset(down=2.4),[(key,strip)])
    blocked["jam"]=pose("Aligned key held, ribbon pulled",
                       dict(offset(back=1),tooth=[0,0,0]),[(strip,key)])
    blocked["short"]=pose("Key trying to rise 5 mm early",offset(back=5),[(key,"housing")])
    # Offset the upper member with respect to the lower. Check these local
    # interfaces only. Other surrounding ribbons are omitted from this gauge.
    registration=[]
    for axis in (0,1):
        for d in (-.35,.35):
            for fraction in (0,.5 if axis==0 else 1):
                hits={}
                for wall,adjust in (("housing",d),("lowerShell",0)):
                    for piece in (strip,key):
                        rel=[0,0,0]
                        rel[axis]=d*fraction-adjust
                        v=volume(wall,piece,tuple(rel))
                        if v>EPS:
                            hits[wall+" / "+piece]=round(v,6)
                if fraction:
                    a.ensure(not hits,f"Following shift {axis,d}: {hits}")
                registration.append(dict(axis="xy"[axis],shift=d,
                    ribbon_follows_fraction=fraction,blocked_mm3=hits))
    # Check real extrema and the actual triangular marks, all four positions.
    tipcenters={}
    for side in ("left","right"):
        for suffix,wall in [("Base","Lower"),("Top","Middle")]:
            marks=[bounds[side+suffix+"InkTip"],bounds[side+wall+"Datum"]]
            centers=[round((b[1]+b[4])/2,6) for b in marks]
            a.ensure(centers==[CENTER,CENTER],"Arrows off datum")
            tipcenters[side+suffix]=centers
            a.ensure(abs(max(map(abs,(bounds[side+suffix+"Ribbon"][k] for k in (0,3))))-110)<1e-6,
                     "Exterior flushness")
    a.ensure(max(max(abs(b[i]) for i in (0,3)) for b in bounds.values())<=110.00001,"Overhang")
    return dict(solids=len(shape),pair_count=len(pairs),limit_mm3=EPS,
        sampled_positions=sum(locations.values()),by_destination=locations,
        blocked_mm3=blocked,short_seat_4_mm_still_latches=True,registration=registration,
        arrow_centers_y_mm=tipcenters,arrow_mismatch_y_mm_at_5_short=5.,
        reach=access.probe(bodies))
