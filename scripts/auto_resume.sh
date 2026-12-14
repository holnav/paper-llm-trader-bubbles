#!/bin/bash
# Run run_market.py with the given args; on a usage stop (exit 3), wait until the
# 5-hour window resets (read from the last logged call) plus 2 minutes, then rerun.
# Logged calls are reused, so a rerun continues where the stop happened.
# Usage: scripts/auto_resume.sh <phase> <run_market args...>
cd "$(dirname "$0")/.." || exit 1
phase="$1"; shift
out="logs/${phase}_stdout.txt"
for attempt in 1 2 3 4 5 6; do
  echo "start $(date '+%F %T') args: --phase $phase $*" >> "$out"
  python3 scripts/run_market.py --phase "$phase" "$@" >> "$out" 2>&1
  rc=$?
  echo "exit=$rc" >> "$out"
  [ "$rc" -ne 3 ] && exit "$rc"
  reset=$(tail -1 "logs/$phase/calls.jsonl" | python3 -c '
import json,sys
r=json.loads(sys.stdin.read())
t=0
for l in r["stdout_raw"].splitlines():
    if "rate_limit_info" in l:
        t=json.loads(l)["rate_limit_info"].get("unifiedWindows",{}).get("five_hour",{}).get("resetsAt",0)
print(int(t))')
  [ -z "$reset" ] || [ "$reset" -eq 0 ] && reset=$(( $(date +%s) + 3600 ))
  echo "waiting until $(date -r $((reset+120)) '+%F %T')" >> "$out"
  until [ "$(date +%s)" -ge $((reset+120)) ]; do sleep 60; done
done
exit 3
