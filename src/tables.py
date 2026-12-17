"""Assemble the published results and verify paired static simulations."""
from pathlib import Path
import csv,math
from study import save
P=Path(__file__).resolve().parent
def read(name):
    with (P/(name+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
z=read('atas_compare')
stress=read('stress')
for r in z:
    x=next(s for s in stress if s['shared']==r['shared'] and s['jitter_us']==r['jitter_us'])
    assert math.isclose(float(r['compact_pct']),float(x['compact_pct']))
a=next(r for r in z if r['shared']=='0' and r['jitter_us']=='8')
rows={r['method']:[r[k] for k in ['success_pct','p99_us','span_ontime_us','video_frames']] for r in read('baseline')}
rows['ATAS']=[a[k] for k in ['atas_pct','atas_p99_us','atas_span_ontime_us','atas_video']]
rows['Oracle']=[read('oracle')[-1][k] for k in ['success_pct','p99_us','span_ontime_us','video_frames']]
assert rows['Wide'][:3]==rows['Oracle'][:3]
data=[[k]+[f'{float(v):.3f}' for v in rows[k]] for k in ['SP','ATAS','Oracle','Wide','Split','Early','Late','Compact']]
save('table1','method success_pct p99_us span_ontime_us video_frames',data)
grid=read('grid')
g=[]
for h in [250,500,1000,2000]:
    zz=[r for r in grid if int(r['h_ns'])==h]
    g.append([h,len(zz),sum(int(r['no_idle_ok']) for r in zz),sum(int(r['deadline_only_ok']) for r in zz)])
save('table2','h_ns total continuous deadline',g)
print(data,g)
