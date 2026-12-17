"""Diagnostic only. Full foreknowledge of the NEXT actual feedback arrival.
No prediction guard is needed. The ideal gate admits a video frame iff it
finishes by that arrival, and never delays ready feedback. This is not ATAS.
"""
from study import T,V,C,D,N,seeds,save,trace
from random import Random
import math,statistics as st

def run(seed):
    rng=Random(seed)
    t=0
    count=0
    times=[];spans=[]
    for k in range(N):
        a=trace(rng,12,8000)
        for i,arrival in enumerate(a):
            x=k*T+arrival
            count+=max(x-t,0)//V
            t=max(t,x)+C
            if not i: first=t
        times.append(t-k*T)
        spans.append(t-first)
    count+=(N*T-t)//V
    assert max(times)<=D
    return [seed,100*sum(v<=D for v in times)/N,sorted(times)[math.ceil(.99*N)-1]/1000,st.mean(spans)/1000,count/N]

if __name__=='__main__':
    r=[run(s) for s in seeds]
    r.append(['mean']+[st.mean(x) for x in list(zip(*r))[1:]])
    print(r[-1])
    save('oracle','seed success_pct p99_us span_ontime_us video_frames',r)
