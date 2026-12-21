#!/usr/bin/env bash
# Re-run the tracker with three thresholds and three bands. Writes data/robust_*.csv
set -euo pipefail
V="$1"
for thr in 110 130 150; do
  for rows in 205:225 212:232 219:239; do
    python3 "$(dirname "$0")/track_edge.py" "$V" 225 280 "data/robust_thr${thr}_rows${rows/:/-}.csv" --rows "$rows" --thr "$thr" &
  done
  wait
done
