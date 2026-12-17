"""Algorithm 1. Integer nanoseconds. Gates are logical, not vendor bit masks."""
from dataclasses import dataclass
from pathlib import Path
import csv

def up(t,h):
    return (t+h-1)//h*h

@dataclass(frozen=True)
class Schedule:
    threshold: int
    start: int
    width: int
    earliest_close: int
    status: str
    gates: tuple
    @property
    def end(self):
        return self.start+self.width

def jcws(bounds,tau,h,deadline,period,*,presorted=False):
    """The list of bounds specifies one frame per joint. Candidate start/width
    are diagnostic values only unless status is OK. No automatic fallback."""
    u=list(bounds)
    if not u or any(type(t)!=int or t<0 for t in u):
        raise ValueError("Nonempty nonnegative integer bounds required")
    if any(type(t)!=int or t<=0 for t in (tau,h,deadline,period)) or deadline>period or period%h:
        raise ValueError("Use positive integer times with D <= T and T a multiple of h")
    if presorted:
        if any(x>y for x,y in zip(u,u[1:])):
            raise ValueError("Bounds are not sorted")
    else:
        u.sort()
    r=0
    for i,bound in enumerate(u):
        r=max(r,bound-i*tau)
    busy=len(u)*tau
    s,w,e=up(r,h),up(busy,h),up(r+busy,h)
    if s+w>deadline:
        return Schedule(r,s,w,e,"DEADLINE_ONLY" if e<=deadline else "INFEASIBLE",())
    # Adjacent video intervals spanning the cycle boundary are contiguous.
    gates=tuple(t for t in ((0,s,0,1),(s,s+w,1,0),(s+w,period,0,1)) if t[0]<t[1])
    return Schedule(r,s,w,e,"OK",gates)

def example():
    return jcws([4000,26000]*6,1184,1000,35000,1000000)

if __name__=="__main__":
    x=example()
    print(x)
    with Path(__file__).with_name('jcws_gcl.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['start_ns','end_exclusive_ns','feedback_open','video_open'])
        out.writerows(x.gates)
