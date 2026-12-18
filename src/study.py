"""Run with Python 3.10+ from any directory. Durations are integer ns.
Each feedback packet occupies a slot including preamble + IFG. Missing frames expire.
"""
from jcws import jcws
import csv, math, statistics, random, platform
from pathlib import Path
P=Path(__file__).resolve().parent
T,C,V,D,H=1000000,1184,12160,35000,1000
N=10000
seeds=range(42,52)

def save(file,head,rows):
    with (P/(file+'.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)

def up(x,h=H):
    return ((x+h-1)//h)*h

def schedule(n=12,j=8000,h=H,deadline=D):
    return jcws([4000]*(n//2)+[18000+j]*(n-n//2),C,h,deadline,T)

def design(n,j,h=H,deadline=D):
    plan=schedule(n,j,h,deadline)
    return (plan.threshold,plan.start,plan.width,plan.end,up(plan.threshold,h)+plan.width<=deadline,plan.status=="OK")

PLAN=schedule()
assert PLAN.status=="OK"
S,W,E=PLAN.start,PLAN.width,PLAN.end

def trace(r,n,j,common=False):
    f=[r.randrange(4001) for _ in range(n//2)]
    g=n-n//2
    tail=([18000+r.randrange(j+1)]*g if common else [18000+r.randrange(j+1) for _ in range(g)])
    return sorted(f+tail)

def finish(x,s):
    t=s
    for a in x: t=max(a,t)+C
    return t

def trials(seed):
    rng=random.Random(seed)
    times={k:[] for k in ['SP','Wide','Early','Split','Compact','Late']}
    vols=dict(Wide=966000//V,Early=(T-W)//V,Split=14000//V+970000//V,Compact=(T-W)//V,Late=(T-W)//V)
    count=t=0
    for k in range(N):
        x=trace(rng,12,8000)
        base=k*T
        for i,a in enumerate(x):
            b=max(0,(base+a-t+V-1)//V)
            count+=b;t+=b*V+C
            if i==0: first=t
        times['SP'].append((t-base,t-first))
        for name,s,e in [('Wide',0,34000),('Early',15000,30000),('Compact',S,E),('Late',20000,35000)]:
            f=finish(x,s)
            times[name].append((f,f-max(x[0],s)-C) if f<=e else (math.inf,math.inf))
        assert finish(x[:6],4000)<=12000
        last=finish(x[6:],26000)
        assert last<=34000
        times['Split'].append((last,last-4000-C))
    vols['SP']=(count+(N*T-t)//V)/N
    for name,z in times.items():
        tlist=sorted(v[0] for v in z)
        span=[v[1] for v in z if v[0]<=D]
        yield [seed,name,len(span)/N*100,tlist[math.ceil(.99*N)-1]/1000,statistics.mean(span)/1000,vols[name]]

def check_grid():
    results=[]
    for n in range(2,33,2):
        for j in range(0,16001,500):
            for h in [250,500,1000,2000]:
                plan=schedule(n,j,h)
                r,s,w,e,strict,ok=design(n,j,h)
                worst=[4000]*(n//2)+[18000+j]*(n//2)
                # Independent enumeration: tightest grid close at every start.
                possible=[]
                continuous=False
                for start in range(0,D+1,h):
                    t=finish(worst,start)
                    close=up(t,h)
                    if close<=D:
                        possible.append((close-start,close,start,t-start-n*C))
                        if t==start+n*C:
                            continuous=True
                assert strict==continuous and ok==bool(possible)
                assert up(r,h)+w-e in (0,h)
                if ok:
                    assert min(possible)==(w,e,s,plan.worst_idle)
                    assert [(a,b) for a,b,f,v in plan.gates if f]==[(s,e)]
                    assert plan.worst_idle<=w-n*C<h
                else:
                    assert not plan.gates
                results.append([n,j,h,r,s,w,e,int(strict),int(ok),plan.worst_idle])
    save('grid','n j_ns h_ns threshold_ns start_ns width_ns end_ns no_idle_ok jcws_ok worst_idle_ns',results)
    print('grid',len(results),'strict',sum(z[7] for z in results),'JCWS',sum(z[8] for z in results))
    print('continuous at earliest close',sum(z[8] and not z[9] for z in results))
    print('earlier close, both feasible',sum(z[7] and z[9]>0 for z in results))

def main():
    print(platform.python_version())
    rows=[a for seed in seeds for a in trials(seed)]
    save('runs','seed method success_pct p99_us span_ontime_us video_frames',rows)
    summary=[]
    for name in dict.fromkeys(a[1] for a in rows):
        m=[a for a in rows if a[1]==name]
        avgs=[statistics.mean(col) for col in list(zip(*m))[2:]]
        sd=statistics.stdev(a[2] for a in m)
        summary.append([name]+avgs+[sd])
        print(name,avgs,sd)
    save('baseline','method success_pct p99_us span_ontime_us video_frames success_sd',summary)
    stress=[]
    for common in [False,True]:
        for j in range(4,19):
            vals=[]
            for seed in seeds:
                rng=random.Random(seed)
                # The same trace is used for each tested fixed window.
                counts=[0,0,0]
                for _ in range(N):
                    x=trace(rng,12,j*1000,common)
                    f=finish(x,0)
                    counts[0]+=f<=30000
                    counts[1]+=f<=E
                    counts[2]+=f<=35000
                    # For s+n*C <= e, F_n(s)<=e iff F_n(0)<=e.
                vals.append([100*v/N for v in counts])
            stress.append([int(common),j]+[v for c in zip(*vals) for v in (statistics.mean(c),statistics.stdev(c))])
    save('stress','shared jitter_us early_pct early_sd compact_pct compact_sd late_pct late_sd',stress)
    check_grid()
    save('candidates','joints start_ns width_ns close_ns worst_finish_ns status worst_idle_ns',[[n,q.start,q.width,q.end,q.start+n*C+q.worst_idle,q.status,q.worst_idle] for n in [4,6,8,10,12,14,16] for q in [schedule(n)]])
    save('scale','n threshold_ns start_ns width_ns end_ns no_idle_ok jcws_ok',[[n,*design(n,8000)] for n in range(4,31,2)])
    save('video','mac_bytes wide split compact pooled_split',[[l,966000//v,14000//v+970000//v,(T-W)//v,984000//v] for l in [500,750,1000,1250,1500] for v in [(l+20)*8]])

def replay_input():
    (P/'inet').mkdir(exist_ok=True)
    r=random.Random(42)
    with (P/'inet'/'arrivals.txt').open('w') as f:
        for _ in range(1001): print(*trace(r,12,8000),file=f)
if __name__=='__main__':main()
