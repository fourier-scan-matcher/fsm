#!/bin/bash
# Runs the three parts of the replication and compares them with the paper and with the authors' logs.
#   STRIDE  part A uses every STRIDE-th scan of the five data sets (paper: all scans, 10 times)
#   REPS    part B repeats the 778 bundled scans REPS times (authors' logs: 100)
#   PAIRS   part C uses about PAIRS scans per configuration
#   PARTS   which parts to run (default "A B C")
#   JOBS    parallel processes
set -eo pipefail
OUT=${OUT:-/out}; STRIDE=${STRIDE:-25}; REPS=${REPS:-1}; PAIRS=${PAIRS:-20}; JOBS=${JOBS:-2}
PARTS=${PARTS:-A B C}
T=/opt/scan-matching-tests; F=/opt/fsm; HERE=$F/docker/demo
NAMES=(aces fr079 intel mit_csail mit_killian)
SIZES=(7373 4933 13630 1987 17479)            # as in run_experiments_360.sh, 45402 in total
DISP=("0.05 0.035" "0.1 0.07" "0.15 0.15" "0.2 0.3" "0.2 0.56" "0.2 0.786")
W=$OUT/work; mkdir -p "$W/logs" "$W/datasets" "$W/run"; ln -sfn "$F/dataset" "$W/dataset"
: > "$OUT/jobs.txt"

# directory name used by the authors' programs: REPS_ITER_DXY_DT_SIGMA_0_0_0
logdir() { printf '%s_%s_%.6f_%.6f_%.6f_0.000000_0.000000_0.000000' "$@"; }
mk() { mkdir -p "$1"/{poses,errors,trajectories,times,iterations,recoveries,statistics}; }

if [[ $PARTS == *A* ]]; then
  for k in 0 1 2 3 4; do                      # every STRIDE-th scan, renumbered with links
    d=$W/datasets/${NAMES[k]}; mkdir -p "$d"; n=0
    for ((i = STRIDE / 2; i < SIZES[k]; i += STRIDE)); do
      ln -sfn "$T/datasets/${NAMES[k]}/dataset_$i.txt" "$d/dataset_$n.txt"; n=$((n + 1))
    done
    for c in "${DISP[@]}"; do for s in 0.01 0.03 0.05 0.10 0.20; do
      # shellcheck disable=SC2086
      mk "$W/logs/FMT/${NAMES[k]}/$(logdir 1 5 $c $s)"
      echo "$T/build/s2msm_node 5 1 0 $n $c $s 0.0 0 0 360 360 FMT ${NAMES[k]}" >> "$OUT/jobs.txt"
    done; done
  done
fi
if [[ $PARTS == *B* ]]; then
  for c in "${DISP[@]}"; do for s in 0.00 0.01 0.03 0.05 0.10; do
    # shellcheck disable=SC2086
    mk "$W/logs/FSM/$(logdir $REPS 5 $c $s)"
    echo "$F/build/sm_node 5 $REPS 0 778 $c $s 0.0 0 0 360 360 FSM 200 0 3 10 0 0" >> "$OUT/jobs.txt"
  done; done
fi
echo "[demo] $(wc -l < "$OUT/jobs.txt") runs, $JOBS at a time, start $(date -u +%T)"
start=$SECONDS
# the authors' programs find ../dataset(s) and ../logs from the current directory
cd "$W/run"
xargs -a "$OUT/jobs.txt" -d '\n' -P "$JOBS" -I{} bash -c "{} 2>&1 >/dev/null | sort | uniq -c >> $OUT/messages.txt; exit \${PIPESTATUS[0]}"
echo "[demo] parts $PARTS: programs of the authors done in $((SECONDS - start)) s"

if [[ $PARTS == *C* ]]; then
  start=$SECONDS; mkdir -p "$OUT/pairs"; j=0; : > "$OUT/jobs_pairs.txt"
  for c in "${DISP[@]}"; do for s in 0.01 0.03 0.05 0.10 0.20; do
    for k in 0 1 2 3 4; do
      j=$((j + 1)); st=$((45402 / PAIRS))
      echo "$F/build_pairs/same_pairs $T/datasets/${NAMES[k]} $((j * 7 % st)) ${SIZES[k]} $st $c $s $j > $OUT/pairs/$j.txt" >> "$OUT/jobs_pairs.txt"
    done
  done; done
  xargs -a "$OUT/jobs_pairs.txt" -d '\n' -P "$JOBS" -I{} bash -c '{}'
  echo "[demo] part C done in $((SECONDS - start)) s"
fi
python3 "$HERE/compare.py" --work "$W" --pairs "$OUT/pairs" --parts "$PARTS" --reps "$REPS" \
  --paper "$HERE/paper_fig4.csv" --authors "$T/logs" --csv "$OUT"
