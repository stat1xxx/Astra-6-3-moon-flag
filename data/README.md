# Data

Every number in the study, frame by frame.

| File | Rows | Contents |
| --- | ---: | --- |
| [`flag_edge.csv`](flag_edge.csv) | 2,702 | Free edge of the flag, 200 to 290 s, main setting |
| [`reference_stick_edge.csv`](reference_stick_edge.csv) | 2,702 | Edge of the metal stick in the ground, same frames |
| [`robust_thr*_rows*.csv`](.) | 1,652 each | The flag edge, 225 to 280 s, for each of the 9 tracker settings |
| [`windows.csv`](windows.csv) | 8 | Table 2 and Table 3 |
| [`robustness.csv`](robustness.csv) | 9 | Table 4 |

## Columns

| Column | Unit | Meaning |
| --- | --- | --- |
| `t_s` | s | Time in NASA's video file `Apollo_11_EVA_6_H264_720p.mov` |
| `edge_x_px` | px | Horizontal position of the edge in the 1280×720 frame. Empty if no edge was found in that frame |
| `std_px` | px | Standard deviation of the edge position in the window |
| `range_px` | px | Highest minus lowest position in the window |
| `settle_s` | s | Time from release (234.0 s) until the edge stays within 1 px of rest for 1 s |
