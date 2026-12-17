"""Paired results for Máté et al., fixed gates and background load saturation."""
from atas import primed,unsorted_trace
from study import T,D,N,C,seeds,save,finish,S,E
from random import Random
from statistics import mean,stdev
import math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
def run(case):
    shared,j,seed=case
    rng=Random(seed)
    sim=primed(seed,j*1000,shared)
    spans=[]
    ends=[]
    compact=[]
    for k in range(N):
        a=unsorted_trace(rng,12,j*1000,shared)
        f=sim.cycle(a,(100+k)*T)
        ends.append(f[-1])
        if f[-1]<=D: spans.append(f[-1]-f[0])
        x=sorted(a)
        finish_time=finish(x,S)
        compact.append(finish_time if finish_time<=E else math.inf)
    count=sim.completed_before((100+N)*T)
    stats=[int(shared),j,seed,100*len(spans)/N,sorted(ends)[math.ceil(.99*N)-1]/1000,
           mean(spans)/1000 if spans else math.nan,count/N,100*sum(y<=D for y in compact)/N]
    if not shared and j==8:
        for d in [29000,30000,31000,32000,33000,34000,35000,36000,40000]:
            # Sensitivity of the observed completion CDF, gates not reconfigured.
            stats.extend([sum(x<=d for x in ends),sum(x<=d for x in compact)])
    return stats

def main():
    cases=[(shared,j,seed) for shared in (False,True) for j in (4,6,8,10,12,14,16,18) for seed in seeds]
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows=list(pool.map(run,cases))
    save('atas_runs','shared jitter_us seed atas_pct atas_p99_us atas_span_ontime_us atas_video compact_pct',[r[:8] for r in rows])
    out=[]
    for shared,j in dict.fromkeys(tuple(z[:2]) for z in rows):
        group=[r[3:8] for r in rows if r[:2]==[shared,j]]
        q=[shared,j]+[v for col in zip(*group) for v in (mean(col),stdev(col))]
        out.append(q)
        print(q)
    save('atas_compare','shared jitter_us atas_pct atas_sd atas_p99_us p99_sd atas_span_ontime_us span_sd atas_video video_sd compact_pct compact_sd',out)
    detail=[r[8:] for r in rows if len(r)>8]
    save('completion_cdf','time_us atas_pct compact_pct',[[t]+[100*sum(row[2*k+i] for row in detail)/(N*len(detail)) for i in range(2)] for k,t in enumerate([29,30,31,32,33,34,35,36,40])])
if __name__=='__main__':main()
