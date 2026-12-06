#!/bin/bash
# C9 solver queue: preflight -> solve -> post, one job at a time, scratch on D:.
# Usage:  bash run_c9.sh [--check] p2 [p3] [p4] [p7]      (--check = preflight only, nothing solved)
# Re-running skips completed jobs. An incomplete ODB stops the queue; nothing is deleted.
HERE="$(cd "$(dirname "$0")" && pwd -W)"
W="$HERE/.."
SIM="C:/Users/ASUS/.claude/skills/sim-pipeline/scripts"
PV='D:\Topology_DfAM_Work_2026-10-14\LatticeOpt_20261125\cycles\cycle_graded_diamond_verification_20261202\post_verify.py'
CHECK=0; [ "$1" = "--check" ] && { CHECK=1; shift; }
[ $# -gt 0 ] || { echo "usage: bash run_c9.sh [--check] p2 [p3] [p4] [p7]"; exit 1; }

done_ok() { grep -q "COMPLETED SUCCESSFULLY" "$1.sta" 2>/dev/null; }

run_job() { # <folder> <job> <sub|global|buckle>
  local D="$W/$1" J="$2"
  cd "$D" || exit 1
  if done_ok "$J"; then echo "SKIP solve $J (completed)"
  elif [ -e "$J.odb" ]; then echo "STOP: $D/$J.odb exists but the job is not completed. Check it; nothing was deleted."; exit 1
  else
    echo "== preflight $J"
    python "$SIM/abaqus_preflight.py" "$J.inp" --scratch D: --margin 1.5 || { echo "STOP: preflight blocked $J"; exit 1; }
    [ $CHECK = 1 ] && return 0
    bash "$SIM/sim_lane.sh" c9 "$D" 20 /d -- "abaqus job=$J input=$J.inp cpus=4 memory=13gb ask_delete=OFF interactive" || exit 1
    done_ok "$J" || { echo "STOP: $J did not complete, see $J.msg"; exit 1; }
  fi
  [ $CHECK = 1 ] && return 0
  grep -qF "| $J |" "$W/RESULTS.md" && { echo "SKIP post $J (row exists)"; return 0; }
  if [ "$3" = sub ]; then
    bash "$SIM/sim_lane.sh" c9post "$D" 5 /d -- "abaqus python ..\\tools\\post_c9.py sub $J" || exit 1
  elif [ "$3" = buckle ]; then
    bash "$SIM/sim_lane.sh" c9post "$D" 5 /d -- "abaqus python ..\\tools\\post_c9.py buckle $J.dat" || exit 1
  else
    bash "$SIM/sim_lane.sh" c9post "$D" 5 /d -- "abaqus python $PV $J --out ${J}_verify.json" \
      "abaqus python ..\\tools\\post_c9.py global ${J}_verify.json $J.inp $J.dat" || exit 1
  fi
}

for P in "$@"; do
  case "$P" in
    p2) # c9_grad_h020_box7 is identical to the solved sub_h020_box7_c3d8 and is already in RESULTS.md
        for J in c9_grad_h030_box7 c9_unif_h030_box7 c9_unif_h030_pk7 c9_unif_h020_box7 c9_unif_h020_pk7 \
                 c9_grad_h015_box7 c9_unif_h015_box7 c9_unif_h015_pk7; do run_job p2_submodels $J sub; done ;;
    p3) for J in c9_graded_tie045 c9_graded_tie080; do run_job p3_tie $J global; done ;;
    p4) for J in c9_diamond_L12_r36 c9_gyroid_L10_r36 c9_schwarzp_L10_r27; do run_job p4_screen $J global; done ;;
    p7) run_job p7_buckle c9_buckle_graded buckle ;;
    *) echo "unknown phase $P"; exit 1 ;;
  esac
done
echo "ALL REQUESTED PHASES DONE"
