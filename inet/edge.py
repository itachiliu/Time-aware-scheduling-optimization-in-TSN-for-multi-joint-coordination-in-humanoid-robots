"""Validate the nonzero-wait window with INET, including the all-latest case."""
import csv
from pathlib import Path
from random import Random
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from study import C, T, V, schedule, trace

plan = schedule(12, 9500)
assert (plan.start, plan.end, plan.worst_idle) == (20000, 35000, 396)
assert plan.status == 'OK'

def generate():
    rng = Random(42)
    with (root / 'edge.txt').open('w') as out:
        for _ in range(1000):
            print(*trace(rng, 12, 9500), file=out)
        print(*([4000]*6 + [27500]*6), file=out)

def check():
    data = (root / 'edge.txt').read_text().splitlines()
    log = (root / 'Waiting.txt').read_text().splitlines()
    assert len(data) == 1001 and len(log) == 1001*12 + 1
    error = 0
    for k in range(1, 1001):
        t = plan.start
        values = list(map(int, data[k].split()))
        assert len(values) == 12
        for i, arrival in enumerate(values):
            t = max(t, arrival) + C
            measured, index = map(int, log[k*12+i].split())
            assert index == i and t <= plan.end
            error = max(error, abs(measured-k*T-t))
    assert values == [4000]*6 + [27500]*6
    video = int(log[-1].split()[1])
    assert error == 0 and video == (T-plan.width)//V*1000
    assert t == 34604 and t-plan.start-12*C == plan.worst_idle
    row = ['Waiting',12000,error,video,t,plan.worst_idle]
    with (root / 'edge_check.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow('config frames max_error_ns video last_finish_ns last_wait_ns'.split())
        writer.writerow(row)
    print(row)

if __name__ == '__main__':
    if '--generate' in sys.argv:
        generate()
    else:
        check()
