# Analysis

Tracks the free edge of the Apollo 11 flag frame by frame and turns it into the tables in the [main README](../README.md).

## Files

| File | What it does |
| --- | --- |
| [`track_edge.py`](track_edge.py) | The tracker. One video, a time range and a band of rows in, one edge position per frame out |
| [`robustness.sh`](robustness.sh) | Runs the tracker with 3 thresholds × 3 bands |
| [`stats.py`](stats.py) | Windows, settle time, flag vs stick, robustness table. Prints every table in the README |

## How the tracker works

1. Take rows 212 to 232 (the top of the flag) and columns 740 to 920 of each frame.
2. Blur lightly and average the rows into one brightness profile.
3. Find the last column brighter than 130: bright cloth on the left, black sky on the right.
4. Interpolate between that column and the next to get the crossing to a fraction of a pixel.

`stats.py` then applies a 5-frame median, which removes single damaged video frames without touching anything that lasts longer than a sixth of a second.

## Run

```sh
python3 track_edge.py ../apollo11_flag.mov 200 290 ../data/flag_edge.csv
python3 stats.py
```
