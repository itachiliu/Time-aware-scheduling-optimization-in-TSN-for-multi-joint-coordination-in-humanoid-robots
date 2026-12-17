"""Evaluate fixed schedules on paired arrivals. Internal times are in ns."""
from bisect import bisect_right
from random import Random

from atas import primed, unsorted_trace
from study import C, D, E, N, S, T, V, finish, save, schedule, seeds, trace

METHODS = ('sp', 'atas', 'wide', 'jcws')


def sample(seed):
    rng = Random(seed)
    predictor = primed(seed, 8000, False)
    port_free = 0
    samples = [[] for _ in METHODS]
    for k in range(N):
        arrivals = unsorted_trace(rng, 12, 8000, False)
        ordered = sorted(arrivals)
        base = k * T
        # Strict priority cannot interrupt a video frame already in flight.
        for arrival in ordered:
            gap = base + arrival - port_free
            port_free += max(0, (gap + V - 1) // V) * V + C
        predicted = predictor.cycle(arrivals, (100 + k) * T)[-1]
        wide = finish(ordered, 0)
        compact = finish(ordered, S)
        assert wide <= 34000 and compact <= E and E <= D
        for column, value in zip(samples, (port_free - base, predicted, wide, compact)):
            column.append(value)
    return [sorted(column) for column in samples]


def sweep():
    # Apply each deadline to the same completion times, without retuning.
    totals = {d: [0] * len(METHODS) for d in range(35, 61)}
    for seed in seeds:
        data = sample(seed)
        for d, counts in totals.items():
            for i, column in enumerate(data):
                counts[i] += bisect_right(column, d * 1000)

    rows = []
    for d, counts in totals.items():
        plan = schedule(12, 8000, deadline=d * 1000)
        assert plan.status == 'OK' and (plan.start, plan.end) == (S, E)
        rows.append([d] + [100 * count / (N * len(seeds)) for count in counts])
    assert rows[0][1:] == [63.691, 76.543, 100.0, 100.0]
    assert rows[5][1:] == [98.558, 97.995, 100.0, 100.0]
    assert all(a <= b for p, q in zip(rows, rows[1:]) for a, b in zip(p[1:], q[1:]))
    assert next(row[0] for row in rows if min(row[1:]) == 100) == 44
    save('deadline', 'deadline_us ' + ' '.join(k + '_pct' for k in METHODS), rows)


def margin():
    # Both windows see the same second batch arriving together, J = 9 us.
    plans = [schedule(12, j) for j in (8000, 9000)]
    assert all(p.status == 'OK' and p.end <= D for p in plans)
    assert (plans[1].start, plans[1].end) == (20000, 35000)
    assert schedule(12, 12000).status == 'INFEASIBLE'
    counts = [0, 0]
    for seed in seeds:
        rng = Random(seed)
        for _ in range(N):
            arrivals = trace(rng, 12, 9000, common=True)
            for i, plan in enumerate(plans):
                counts[i] += finish(arrivals, plan.start) <= plan.end
    rows = [[i, p.start, p.end, 100 * counts[i] / (N * len(seeds))]
            for i, p in enumerate(plans)]
    assert [r[-1] for r in rows] == [98.837, 100.0]
    save('margin', 'margin_us start_ns end_ns success_pct', rows)


if __name__ == '__main__':
    sweep()
    margin()
