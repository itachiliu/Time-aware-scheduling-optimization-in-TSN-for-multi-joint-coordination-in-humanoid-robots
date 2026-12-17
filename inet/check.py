"""Compare timestamps in nanoseconds. Cycle 0 is warmup."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
import sys
sys.path.insert(0,str(root.parent))
from study import S,W,T,V
cfg=(root/'omnetpp.ini').read_text().split('[Config Compact]')[1].split('[Config Split]')[0]
for gate in ('ctrl','bg'):
 assert f'*.{gate}.durations = [{W//1000}us,{(T-W)//1000}us]' in cfg
 assert f'*.{gate}.offset = -{S//1000}us' in cfg
assert S%1000==W%1000==0
data=[list(map(int,x.split())) for x in (root/'arrivals.txt').read_text().splitlines()]
assert len(data)==1001
with (root/'validation.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['config','feedback_count','max_error_ns','inet_video','python_video'])
 for conf,start,video in [('Wide',0,966000//12160),('Split',4000,14000//12160+970000//12160),('Compact',S,(T-W)//V)]:
  raw=(root/(conf+'.txt')).read_text().splitlines()
  assert len(raw)==1001*12+1
  diff=[]
  for k in range(1,len(data)):
   t=start
   for i,a in enumerate(data[k]):
    if conf=='Split' and i==6: t=26000
    t=max(t,a)+1184
    measured,index=map(int,raw[k*12+i].split())
    assert index==i
    diff.append(abs(measured-k*1000000-t))
  v=int(raw[-1].split()[1])
  row=[conf,len(diff),max(diff),v,video*1000]
  print(row)
  w.writerow(row)
  assert max(diff)==0 and v==video*1000
