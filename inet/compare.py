from pathlib import Path
from random import Random
import sys,csv
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from atas import Shaper,unsorted_trace
def write_input():
    hist=Random(10042);main=Random(42)
    with (root/'by_source.txt').open('w') as f:
        for k in range(1101):print(*unsorted_trace(hist if k<100 else main,12,8000),file=f)
def verify():
    arr=[list(map(int,r.split())) for r in (root/'by_source.txt').read_text().splitlines()]
    ref=[list(map(int,r.split())) for r in (root/'arrivals.txt').read_text().splitlines()]
    assert [sorted(a) for a in arr[100:]]==ref
    data=(root/'Adaptive.txt').read_text().splitlines()
    assert len(data)==12001 and len(arr)==1101
    sh=Shaper()
    errors=[]; first=0
    for k,x in enumerate(arr):
        if k==101:
            sh.serve_gap(k*1000000)
            first=sh.count-int(sh.now>k*1000000)
        done=sh.cycle(x,k*1000000)
        if k>=101:
            for i,src in enumerate(sorted(range(12),key=x.__getitem__)):
                t,sid=map(int,data[(k-101)*12+i].split())
                assert src==sid
                errors.append(abs(t-(k-101)*1000000-done[i]))
    video=sh.completed_before(len(arr)*1000000)-first
    expected=int(data[-1].split()[1])
    row=['ATAS',len(errors),max(errors),expected,video]
    print(row)
    with (root/'adaptive_check.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['config','feedback_count','max_error_ns','omnet_video','python_video']);w.writerow(row)
    assert expected==video and max(errors)==0
if __name__=='__main__':
    if '--generate' in sys.argv:write_input()
    else:verify()
