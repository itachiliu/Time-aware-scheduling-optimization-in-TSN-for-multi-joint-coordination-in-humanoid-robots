#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
: "${INET_ROOT:?Set INET_ROOT to the root directory of the built INET 4.6 distribution}"
export LD_LIBRARY_PATH="$INET_ROOT/src:${LD_LIBRARY_PATH:-}"
opp_makemake -f -o replay -I"$INET_ROOT/src" -L"$INET_ROOT/src" -lINET
make MODE=release -j2
python3 edge.py --generate
for conf in Wide Compact Split Waiting;do
 ./replay -u Cmdenv -n ".:$INET_ROOT/src" -x "$(paste -sd';' "$INET_ROOT/.nedexclusions")" -c "$conf" omnetpp.ini
done
python3 check.py
python3 edge.py
python3 compare.py --generate
./replay -u Cmdenv -n ".:$INET_ROOT/src" -x "$(paste -sd';' "$INET_ROOT/.nedexclusions")" -f events.ini
python3 compare.py
