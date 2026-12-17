"""Run the JCWS experiments in a fresh working directory."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='Verify tables 1-3 and run the deadline and margin checks')
    parser.add_argument('--deadline', action='store_true', help='Run deadline and margin checks')
    parser.add_argument('--inet', action='store_true', help='Build and run OMNeT++ and INET on Linux')
    args = parser.parse_args()
    if sys.version_info < (3,10) or not __debug__:
        parser.error('Use Python 3.10 or newer with assertions enabled')
    if args.inet and not os.environ.get('INET_ROOT'):
        parser.error('Set INET_ROOT to the built INET directory first')
    (ROOT / 'build').mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='run-', dir=ROOT / 'build'))
    print('Outputs:', work, flush=True)
    for p in (ROOT / 'src').glob('*.py'):
        shutil.copy2(p, work / p.name)

    def run(*cmd):
        subprocess.run([sys.executable, '-B', *cmd], cwd=work, check=True)

    run('jcws.py')
    run('test_jcws.py')
    if args.full:
        for name in ('study.py', 'extra.py', 'oracle.py', 'tables.py'):
            print('Running', name, flush=True)
            run(name)
        for i in (1,2,3):
            name = f'table{i}.csv'
            actual = (work / name).read_text(encoding='utf-8')
            expected = (ROOT / 'results' / name).read_text(encoding='utf-8')
            if actual.splitlines() != expected.splitlines():
                raise ValueError(f'Result differs from results/{name}')
        print('PASS: tables 1-3', flush=True)
    if args.full or args.deadline:
        run('deadline.py')
        print('PASS: deadline and margin', flush=True)
    if args.inet:
        (work / 'inet').mkdir()
        for p in (ROOT / 'inet').iterdir():
            if p.suffix in {'.cc','.ned','.ini','.py','.sh'}:
                shutil.copy2(p, work / 'inet' / p.name)
        run('-c', 'from study import replay_input; replay_input()')
        subprocess.run(['bash', 'inet/run.sh'], cwd=work, check=True)
        print('PASS: cross-platform comparison')

if __name__ == '__main__':
    main()
