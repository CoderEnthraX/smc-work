#!/bin/sh
# after.sh - wait for planted_v2.py, then the re-try of its misses, then the live / force close / rates runs
cd "$(dirname "$0")"
while pgrep -f "planted_v2.py" > /dev/null; do sleep 10; done
NP=4 python3 planted2_v2.py > planted2_v2.log 2>&1
NP=4 python3 after_runs.py > after_runs.log 2>&1
