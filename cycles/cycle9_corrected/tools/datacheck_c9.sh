#!/bin/bash
# Abaqus datacheck (input and tie processing only, no solve) of every new deck; outputs in ..\datacheck
W="$(cd "$(dirname "$0")/.." && pwd -W)"; mkdir -p "$W/datacheck"; cd "$W/datacheck" || exit 1
for f in "$W"/p2_submodels/*.inp "$W"/p3_tie/*.inp "$W"/p4_screen/*.inp; do
  j="$(basename "$f" .inp)_dc"; w="$(cygpath -w "$f")"
  grep -qs "DATACHECK COMPLETE\|COMPLETED" "$j.log" && continue
  cmd //c "abaqus job=$j input=$w datacheck cpus=4 memory=13gb ask_delete=OFF interactive" > "$j.log" 2>&1
  n=$(tr -s ' \n' ' ' < "$j.dat" | grep -o "INSTANCE LATTICE-1 WILL NOT BE TIED" | wc -l)
  echo "$j errors=$(grep -c '\*\*\*ERROR' "$j.dat") untied=$n $(grep -o 'Abaqus JOB .* COMPLETED\|exited with errors' "$j.log" | tail -1)"
  rm -f "$j".{prt,com,sim,mdl,stt,res,abq,pac,sel,023,ipm,odb}
done
df -h /d | tail -1
echo DATACHECK DONE
