"""Small exhaustive check independent of the bound and rounding formulas."""
from itertools import product, combinations_with_replacement
from jcws import jcws,example
def exhaustive(u,c,h,d):
    # Enumerate realizable arrivals as well as every start and width.
    arrivals=[sorted(a) for a in product(*(range(b+1) for b in u))]
    feasible=[]
    ordinary=False
    for s in range(0,d+1,h):
        for w in range(h,d-s+1,h):
            ok=True
            continuous=True
            for a in arrivals:
                t=s
                for x in a:
                    if t<x: continuous=False
                    t=max(x,t)+c
                if t>s+w:
                    ok=False
                    break
            if ok:
                ordinary=True
                if continuous: feasible.append((s,w))
    return min(feasible,default=None),ordinary

def main():
    x=example()
    assert x.gates==((0,19000,0,1),(19000,34000,1,0),(34000,1000000,0,1))
    assert jcws([4000,27500]*6,1184,1000,35000,1000000).status=='DEADLINE_ONLY'
    assert jcws([4000,26000]*8,1184,1000,35000,1000000).status=='INFEASIBLE'
    count=0
    for n in range(1,4):
        for u in combinations_with_replacement(range(5),n):
            for c,h,d in product((1,2),(1,2,3),(4,5,6,7)):
                x=jcws(reversed(u),c,h,d,12)
                assert x==jcws(u,c,h,d,12,presorted=True)
                pair,ordinary=exhaustive(u,c,h,d)
                assert x.status==('OK' if pair else 'DEADLINE_ONLY' if ordinary else 'INFEASIBLE')
                if pair:
                    assert pair==(x.start,x.width)
                    assert sum(b-a for a,b,_,_ in x.gates)==12
                    assert [(a,b) for a,b,f,v in x.gates if f]==[(x.start,x.end)]
                else: assert not x.gates
                count+=1
    print('All-arrival exhaustive tests passed:',count)
if __name__=='__main__':main()
