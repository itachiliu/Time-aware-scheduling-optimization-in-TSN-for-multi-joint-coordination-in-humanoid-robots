"""Single-frame periodic specialization of Máté, Simon and Maliosz (2022).
DOI 10.1007/s10922-022-09688-y, sect. 3.1.1 and 3.2, algorithms 3 and 4.
Arrival clocks, gate boundaries and service times in ns. There is no lookahead
in deciding whether to start a video packet. The fast loop skips identical
eligible video starts until the next arrival or gate closure.
"""
from math import inf
from random import Random

class Shaper:
    def __init__(self,n=12,tau=1184,video=12160,alpha=0.3):
        self.c,self.v,self.alpha=tau,video,alpha
        self.last=[None]*n
        self.period=[None]*n
        self.guard=[0]*n
        self.pred=[None]*n
        self.band=[(inf,inf)]*n
        self.now=0
        self.count=0

    def observe(self,i,x):
        old=self.last[i]
        self.last[i]=x
        if old is None: return
        p=self.pred[i]
        if p is not None:
            self.guard[i]=min(self.c//2,max(self.guard[i],p-x))
        d=x-old
        mean=self.period[i]
        self.period[i]=d if mean is None else self.alpha*d+(1-self.alpha)*mean
        # Eq. (4). Round to the nearest NS before protection is applied.
        p=self.pred[i]=old+round(2*self.period[i])
        self.band[i]=(p-self.guard[i],p+self.c)

    def serve_gap(self,arrival):
        # Called only at an idle port with no high-priority backlog.
        # A high frame arriving during a low frame waits for its completion.
        t=self.now
        while t<arrival:
            end=t
            close=inf
            for lo,hi in self.band:
                if lo<=t:
                    if hi>end: end=hi
                elif lo<close: close=lo
            if end>t:
                t=min(end,arrival)
                continue
            n=(arrival-t+self.v-1)//self.v
            if close!=inf:
                n=min(n,(close-t)//self.v)
            t+=n*self.v
            self.count+=n
            if t<arrival: t=min(close,arrival)
        self.now=t

    def cycle(self,xs,base):
        # For FIFO feedback and non-preemption the observer update can be
        # deferred to service start: no low frame is eligible during backlog.
        done=[]
        for i in sorted(range(len(xs)),key=xs.__getitem__):
            x=xs[i]+base
            if self.now<x: self.serve_gap(x)
            self.observe(i,x)
            self.now+=self.c
            done.append(self.now-base)
        return done

    def completed_before(self,limit):
        # End of an observation interval with no more feedback until limit.
        t=self.now
        self.serve_gap(limit)
        value=self.count-int(self.now>limit)
        assert t<=limit
        return value

def unsorted_trace(rng,n,j,shared=False):
    h=n//2
    a=[rng.randrange(4001) for _ in range(h)]
    return a+([18000+rng.randrange(j+1)]*(n-h) if shared else
               [18000+rng.randrange(j+1) for _ in range(n-h)])

def primed(seed,j,shared=False,n=12,alpha=0.3):
    # Independent history preserves alignment with the original random streams.
    rng=Random(10000+seed)
    sim=Shaper(n,alpha=alpha)
    for k in range(100):
        sim.cycle(unsorted_trace(rng,n,j,shared),k*1000000)
    sim.serve_gap(100000000)
    sim.count=int(sim.now>100000000)
    return sim
