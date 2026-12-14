"""Regression probes on assembled BReps and prescribed linear travel."""
from functools import cache
from itertools import combinations
from math import ceil, dist
from ribbon import a, form, caps, offset, poses, joiner, vent
import gauges

SLIDER="rightBaseRibbon"

EPS=1e-5


def check(bodies):
    shape={n:p["shape"] for n,p in bodies.items()}
    bounds={n:a.size(s) for n,s in shape.items()}
    pairs=list(combinations(shape,2))

    @cache
    def bent(rise):
        if rise==0:
            return shape[SLIDER]
        part,_ = joiner.strip(form,1,rise)
        return a.move(part,z=-40)

    @cache
    def volume(n,m,d):
        b,c=bounds[n],bounds[m]
        if any(b[i+3]<=c[i]+v+1e-8 or c[i+3]+v<=b[i]+1e-8 for i,v in enumerate(d)):
            return 0.
        # Nominal extraction deforms only the last part of the lower shoe.
        # Its bent outline stays inside the same assembly bounding box.
        left = bent(round(joiner.lift(-d[1]),8)) if n==SLIDER else shape[n]
        right = bent(round(joiner.lift(d[1]),8)) if m==SLIDER else shape[m]
        return a.overlap(left,a.move(right,*d))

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
    pose("Small rear motion",offset(back=.05))
    blocked["front_stop"]=pose("Overrun",offset(back=-.05),[(SLIDER,"lowerShell")])
    at_out=offset(back=5)
    at_out["rail"][0]=1
    blocked["transverse"]=pose("Both shoes retained",at_out,
                               [(SLIDER,"lowerShell"),(SLIDER,"housing")])
    registration=[]
    # Local fit only, at home. Let the lower member set the axial datum.
    for axis in (0,1):
        for shift in (-.35,.35):
            for follow in (0.,.5,1.):
                hits={}
                for wall,delta in (("housing",shift),("lowerShell",0)):
                    rel=[0.,0.,0.]
                    rel[axis]=shift*follow-delta
                    common=volume(wall,SLIDER,tuple(rel))
                    if common>EPS:
                        hits[wall]=round(common,6)
                # Compare the unloaded leaf with the cam taking up a small
                # offset. Keep any free-shape clash in the recorded results.
                extra = round(max(0.,-.15-shift*follow),6) if axis==0 else 0.
                if follow==(.5 if axis==0 else 0.):
                    for wall,delta in (("housing",shift),("lowerShell",0)):
                        move=[0.,0.,0.]
                        move[axis]=shift*follow-delta
                        hit=a.overlap(shape[wall],a.move(bent(extra),*move))
                        a.ensure(hit<EPS,f"Offset {axis,shift}: {wall}, {hit}")
                registration.append(dict(axis="xy"[axis],shift_mm=shift,
                    follow_upper=follow,overlap_mm3=hits,
                    tested_lift_mm=extra if follow==(.5 if axis==0 else 0.) else None))

    tips={}
    for s,side in ((1,"right"),(-1,"left")):
        for joint,wall,lower,upper in [("Top","Middle","housing","upperShell"),
                                      ("Base","Lower","lowerShell","housing")]:
            prefix=side+joint
            link=prefix+"Ribbon"
            b=bounds[link]
            a.ensure(abs(b[4]-220)<1e-6 and abs(b[1]-a.P.track_start)<1e-6,"Fore/aft stop")
            a.ensure(abs(max(abs(b[0]),abs(b[3]))-110)<1e-6,"Proud ribbon")
            marks=[bounds[n] for n in (prefix+"InkTip",side+wall+"Datum")]
            centers=[round((m[1]+m[4])/2,6) for m in marks]
            a.ensure(centers==[form.CENTER]*2,"Tip alignment")
            limits=[bounds[prefix+"Ink"+n] for n in "LOCK"]
            height=round(max(m[5] for m in limits)-min(m[2] for m in limits),5)
            gap=round(min(m[1] for m in limits)-marks[0][4],5)
            a.ensure(height==2.7 and 1<gap<2,"Inscription size or location")
            a.ensure(volume(lower,link,(0,-.05,0))>EPS,"Missing stop")
            a.ensure(volume(upper,link,(0,-.05,0))<EPS,"Competing stop")
            for distance in (0,5):
                a.ensure(all(volume(w,link,(s,distance,0))>EPS
                             for w in (upper,lower)),"Expected both shoes to resist")
            hits=[volume(w,link,(s,185,0))>EPS for w in (upper,lower)]
            a.ensure(hits==[False,True],"Single-shoe control")
            a.ensure(all(volume(w,link,(s,197,0))<EPS
                         for w in (upper,lower)),"Still retained when out")
            tips[prefix]=dict(centers_y_mm=centers,word_height_mm=height,word_gap_mm=gap)
    print("PASS nominal motion, stops, off-axis control, tip lettering",flush=True)
    return dict(solids=len(shape),pair_count=len(pairs),limit_mm3=EPS,
        sampled_positions=sum(locations.values()),by_destination=locations,
        blocked_mm3=blocked,short_seat_4_mm_still_latches=True,registration=registration,
        marks=tips,detent=cam_test(shape),reach=gauges.probe(bodies),
        passages=gauges.openings(bodies,vent.BANKS,vent.PITCH,vent.WIDTH,vent.SILL,vent.END))


def cam_test(shape):
    """Compare the stock and deflected tail in both lower grooves.

    The lower shoe's rear beam is surrounded by the channel below the web.
    The ramp acts from either direction. This is prescribed geometry only.
    """
    samples=sorted(set([round(i*.1,2) for i in range(51)]+[.15,.85,3.75,4.45]))
    tested={}
    for side,hand in ((1,"right"),(-1,"left")):
        @cache
        def tail(rise):
            beam=joiner.spring(a,side,rise)
            a.valid(beam)
            return beam
        controls=[]
        for y in samples:
            rise=round(joiner.lift(y),6)
            rigid=a.overlap(shape["housing"],a.move(tail(0.),y=y))
            flex=a.overlap(shape["housing"],a.move(tail(rise),y=y))
            a.ensure((rigid>EPS)==(rise>0),f"Unbent control {hand} {y} {rigid}")
            a.ensure(flex<EPS,f"Cam interference {hand} {y} {flex}")
            controls.append(round(rigid,7))
        tested[hand]=controls
        print("PASS",hand,len(samples),"tail samples",flush=True)
    lifts=[round(joiner.lift(t),6) for t in samples]
    a.ensure(lifts[0]==lifts[-1]==0 and max(lifts)==.7,"Detent stroke")
    # Check the right detent in its local frame. Both ends of the socket
    # can preload the beam if the pocket is displaced along Y.
    @cache
    def right_leaf(rise):
        return joiner.spring(a,1,rise)
    sensitivity=[]
    for x in (-.15,0,.15,.35,.5):
        for pocket_error in (-.25,0,.25):
            maximum=round(max(0,joiner.LIFT-x),3)
            home=round(max(0,min(maximum,abs(pocket_error)-.15-x)),3)
            tail_home=a.move(right_leaf(home),x=x,y=-pocket_error)
            a.ensure(a.overlap(shape["housing"],tail_home)<EPS,f"Socket offset {x}, {pocket_error}")
            active=a.move(right_leaf(maximum),x=x,y=2)
            a.ensure(a.overlap(shape["housing"],active)<EPS,f"Lift sensitivity {x}")
            sensitivity.append(dict(outward_mm=x,pocket_shift_mm=pocket_error,
                                    peak_mm=maximum,home_mm=home))
    return dict(back_mm=samples,lift_mm=lifts,rigid_interference_mm3=tested,
                prescribed_bend_clear=True,local_samples=sensitivity)
