#!/bin/bash
# Generic Abaqus lane: preflight disk/time -> run -> scratch cleanup. Jobs run one at a time in a lane;
# run several lanes in parallel (each 4 CPUs; this PC has 16 threads) with different scratch drives.
# Usage: bash job_lane.sh <lane_name> <workdir> <min_free_GB_scratch_drive> <scratch_drive:/c|/d> -- "<cmd 1>" "<cmd 2>" ...
# Each <cmd> is a Windows command line run via cmd /c inside <workdir>, e.g.
#   "set LATTICE_SY=new&& abaqus cae noGUI=optimize_core_01_density_ladder.py"
# Writes <workdir>/lane_<name>.log with START/END lines; stops the lane (exit 1) on low disk or a failed job.
LANE="$1"; WD="$2"; NEED="$3"; DRV="$4"; shift 5
cd "$WD" || exit 1
LOG="lane_${LANE}.log"
free_gb() { df -BG "$1" | tail -1 | awk '{print $4}' | tr -d G; }
clean() { # Abaqus scratch only; keeps odb/dat/sta/msg/inp/cae/json/md/png
  find "${1:-.}" -maxdepth 2 \( -name '*.prt' -o -name '*.com' -o -name '*.sim' -o -name '*.mdl' -o -name '*.stt' \
    -o -name '*.res' -o -name '*.abq' -o -name '*.pac' -o -name '*.sel' -o -name '*.023' -o -name '*.ipm' \
    -o -name 'abaqus.rpy*' -o -name '*.rec' \) -newer "$LOG" -delete 2>/dev/null; }
for CMD in "$@"; do
  f=$(free_gb "$DRV"); fc=$(free_gb /c)
  if [ "$f" -lt "$NEED" ] || [ "$fc" -lt 8 ]; then echo "STOP lane $LANE: ${f}G free on $DRV (need $NEED), ${fc}G on C:" | tee -a "$LOG"; exit 1; fi
  echo "START $(date +%H:%M) [$f G free] $CMD" | tee -a "$LOG"
  cmd //c "$CMD" > "lane_${LANE}_last.out" 2>&1; rc=$?
  # abaqus.bat returns 0 even when CAE dies, so treat its error banner / Python errors as failure
  grep -qE "Abaqus Error|Traceback|Error: |exited with an error" "lane_${LANE}_last.out" && rc=1
  grep -E "Error|assert|ITER|Converged|DONE" "lane_${LANE}_last.out" | tail -8 | tee -a "$LOG"
  clean .
  echo "END $(date +%H:%M) rc=$rc" | tee -a "$LOG"
  [ $rc -ne 0 ] && { echo "STOP lane $LANE: job failed" | tee -a "$LOG"; exit 1; }
done
df -h /c /d | tail -2 | tee -a "$LOG"
