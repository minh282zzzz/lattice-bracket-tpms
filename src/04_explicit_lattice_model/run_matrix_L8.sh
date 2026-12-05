#!/bin/bash
HERE="$(cd "$(dirname "$0")" && pwd)"
# Run cycle-8 coarse then test jobs one at a time (disk check + scratch clean via sim_lane), then post-process.
R=D:/Topology_DfAM_Work_2026-10-14/LatticeOpt_20261125
C=$R/cycles/cycle8_real_lattice
for tag in _coarse _test; do
  for t in schwarzp gyroid iwp diamond; do
    python "$HERE/../09_pipeline/job_queue.py" run c8$t$tag "$C/$t$tag" 90 d "abaqus job=c8_$t input=c8_$t.inp cpus=4 memory=13gb interactive" 2>&1 | grep "START\|END\|STOP"
    grep -h "THE ANALYSIS HAS COMPLETED\|ERROR" "$C/$t$tag/c8_$t.sta" "$C/$t$tag/c8_$t.msg" 2>/dev/null | tail -1
  done
  (cd $R && C8_TAG=$tag "C:/SIMULIA/Commands/abaqus.bat" python "$HERE/../05_postprocessing/extract_results_L8.py" 2>&1 | grep -v "^ " | tail -6)
done
echo ALL DONE
