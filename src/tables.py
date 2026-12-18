"""Convert the simulation output to the units and precision used in the paper."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def write(number, header, rows):
    with (ROOT / f'table{number}.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)

def baseline():
    paired = read('atas_compare')
    stress = {(r['shared'], r['jitter_us']): r for r in read('stress')}
    for r in paired:
        x = stress[r['shared'], r['jitter_us']]
        assert math.isclose(float(r['compact_pct']), float(x['compact_pct']))
    a = next(r for r in paired if r['shared']=='0' and r['jitter_us']=='8')
    keys = ('success_pct', 'p99_us', 'span_ontime_us', 'video_frames')
    rows = {r['method']:[r[k] for k in keys] for r in read('baseline')}
    rows['ATAS'] = [a[k] for k in ('atas_pct','atas_p99_us','atas_span_ontime_us','atas_video')]
    oracle = read('oracle')[-1]
    rows['Oracle'] = [oracle[k] for k in keys]
    assert rows['Wide'][:3] == rows['Oracle'][:3]
    names = {'SP':'严格优先级', 'ATAS':'ATAS', 'Oracle':'理想预知', 'Wide':'宽窗口',
             'Split':'双窗口', 'Early':'前移窗口', 'Late':'后移窗口', 'Compact':'JCWS'}
    write(1, ['调度方案','按时到齐率（%）','整组完成时刻P99（μs）','首末帧平均完成时间差（μs）','每周期平均视频帧数'],
          [[label, *[f'{float(v):.3f}' for v in rows[key]]] for key,label in names.items()])

def grid():
    records = read('grid')
    rows = []
    for h in (250, 500, 1000, 2000):
        group = [r for r in records if int(r['h_ns']) == h]
        rows.append([f'{h/1000:.2f}', len(group), sum(int(r['no_idle_ok']) for r in group),
                     sum(int(r['jcws_ok']) for r in group)])
    rows.append(['合计', *[sum(r[j] for r in rows) for j in (1,2,3)]])
    write(2, ['门控粒度（μs）','测试数','强制连续','JCWS可行'], rows)

def scale():
    rows = []
    for r in read('candidates'):
        rows.append([r['joints'], int(r['start_ns'])//1000, int(r['width_ns'])//1000,
                     format(int(r['worst_finish_ns'])/1000, '.3f'),
                     format(int(r['worst_idle_ns'])/1000, '.3f'),
                     '可行' if r['status']=='OK' else '不可行'])
    write(3, ['关节数','候选起点（μs）','候选窗宽（μs）','最坏完成时刻（μs）','最大累计空闲（μs）','可行性'], rows)

if __name__ == '__main__':
    baseline()
    grid()
    scale()
