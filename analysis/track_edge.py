"""Track the free (right) edge of the Apollo 11 flag, frame by frame.

For every frame: take a horizontal band of rows across the top of the flag,
average it into one brightness profile, and find where the profile last
crosses a threshold. The flag is bright, the sky behind its free edge is
black, so that crossing is the edge. Linear interpolation gives sub-pixel
positions.

Usage:
    python3 track_edge.py VIDEO START END OUT.csv [--rows 212:232] [--cols 740:920] [--thr 130]
"""
import argparse, csv
import cv2, numpy as np

def edge_profile(gray, rows, cols, thr):
    band = cv2.GaussianBlur(gray[rows[0]:rows[1], cols[0]:cols[1]].astype(np.float32), (5, 5), 0).mean(0)
    idx = np.nonzero(band > thr)[0]
    if len(idx) == 0 or idx.max() + 1 >= len(band):
        return float('nan')
    i = idx.max(); a, b = band[i], band[i + 1]
    return cols[0] + i + (a - thr) / (a - b + 1e-6)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('video'); p.add_argument('start', type=float); p.add_argument('end', type=float); p.add_argument('out')
    p.add_argument('--rows', default='212:232'); p.add_argument('--cols', default='740:920'); p.add_argument('--thr', type=float, default=130)
    a = p.parse_args()
    rows = tuple(map(int, a.rows.split(':'))); cols = tuple(map(int, a.cols.split(':')))
    cap = cv2.VideoCapture(a.video); cap.set(cv2.CAP_PROP_POS_MSEC, a.start * 1000)
    with open(a.out, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['t_s', 'edge_x_px'])
        while True:
            t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            ok, fr = cap.read()
            if not ok or t > a.end: break
            x = edge_profile(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), rows, cols, a.thr)
            w.writerow([f'{t:.4f}', '' if np.isnan(x) else f'{x:.3f}'])

if __name__ == '__main__':
    main()
