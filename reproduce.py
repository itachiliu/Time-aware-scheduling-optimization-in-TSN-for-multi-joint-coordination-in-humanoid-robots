"""Rebuild JCWS in an isolated directory. Only Python's standard library is required."""
import argparse
import csv
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent

def verify(actual, reference):
    """Compare CSVs logically, allowing insignificant floating-point differences."""
    def rows(path):
        with path.open(encoding='utf-8', newline='') as f:
            return list(csv.reader(f))
    def equal(a, b):
        if a == b:
            return True
        try:
            return math.isclose(float(a), float(b), rel_tol=1e-11, abs_tol=1e-12)
        except ValueError:
            return False
    predicted, expected = rows(actual), rows(reference)
    if len(predicted) != len(expected):
        raise ValueError(f'{actual.name}: row count {len(predicted)} != {len(expected)}')
    for n,(x,y) in enumerate(zip(predicted,expected),1):
        if len(x) != len(y) or not all(equal(a,b) for a,b in zip(x,y)):
            raise ValueError(f'{actual.name}, row {n}: {x} != {y}')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true', help='Recompute all 8 schemes, jitter sweeps and tables')
    parser.add_argument('--inet',action='store_true',help='Recompile the event models on Linux with INET_ROOT set')
    parser.add_argument('--plots',action='store_true',help='Redraw graphs from the computed data (requires --full, Matplotlib and Chinese fonts)')
    args = parser.parse_args()
    if args.plots and not args.full:
        parser.error('--plots requires --full')
    if sys.version_info < (3,10) or not __debug__:
        parser.error('Use Python 3.10 or newer with assertions enabled')
    (ROOT/'build').mkdir(exist_ok=True)
    work=Path(tempfile.mkdtemp(prefix='run-',dir=ROOT/'build'))
    print('Working directory:',work,flush=True)
    for p in (ROOT/'src').glob('*.py'):
        shutil.copy2(p,work/p.name)
    shutil.copytree(ROOT/'inet',work/'inet',ignore=shutil.ignore_patterns('__pycache__','out','Makefile','replay','results'))
    for p in (ROOT/'data/replay').glob('*.txt'):
        if args.inet and p.name not in ('arrivals.txt','by_source.txt'):
            continue
        shutil.copy2(p,work/'inet'/p.name)
    def run(script):
        print('Running',script,flush=True)
        subprocess.run([sys.executable,'-B',script],cwd=work,check=True)
    run('jcws.py')
    run('test_jcws.py')
    run('diagram.py')
    if (work/'figure1.svg').read_text(encoding='utf-8') != (ROOT/'figures/figure1.svg').read_text(encoding='utf-8'):
        raise ValueError('Figure 1 differs from the reference')
    if args.full:
        for script in ('study.py','extra.py','oracle.py','tables.py'):
            run(script)
    if args.inet:
        subprocess.run(['bash','inet/run.sh'],cwd=work,check=True)
    else:
        run('inet/check.py')
        run('inet/compare.py')
    if args.plots:
        run('plots.py')
    targets = [Path('jcws_gcl.csv'),Path('inet/validation.csv'),Path('inet/adaptive_check.csv')]
    if args.full:
        targets=sorted(p.relative_to(ROOT/'results') for p in (ROOT/'results').rglob('*.csv'))
    for name in targets:
        verify(work/name,ROOT/'results'/name)
    print(f'PASS: {len(targets)} CSV files and Figure 1 verified. Outputs: {work}')

if __name__ == '__main__':
    main()
