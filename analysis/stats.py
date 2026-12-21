"""Summary statistics for the flag study. Prints the tables used in the README
and writes data/windows.csv and data/robustness.csv."""
import csv, glob, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
RELEASE = 234.0                       # last frame with the hand on the pole (read off the footage)
QUIET = [(237, 248), (254, 269), (281, 290)]   # windows where nobody touches the flag or the reference stick
WINDOWS = [('hand on the pole', 214.0, 233.5), ('hands off, settling', 233.5, 237.0),
           ('flag alone', 237.0, 254.0), ('astronaut walks past', 254.0, 259.0), ('flag alone, later', 259.0, 276.0)]

def load(path):
    a = np.genfromtxt(path, delimiter=',', skip_header=1); t, x = a[:, 0], a[:, 1]
    ok = ~np.isnan(x); x = np.interp(t, t[ok], x[ok])
    xm = np.array([np.median(x[max(0, i - 2):i + 3]) for i in range(len(x))])   # 5-frame median: drops video dropouts
    return t, xm

def settle_time(t, x, rest, tol=1.0, hold=1.0):
    """Seconds from release until the edge stays within tol px of rest for hold seconds."""
    m = t >= RELEASE; tt, xx = t[m], x[m]
    inside = np.abs(xx - rest) < tol
    for i in range(len(tt)):
        j = np.searchsorted(tt, tt[i] + hold)
        if j < len(tt) and inside[i:j].all(): return tt[i] - RELEASE
    return float('nan')

def window_stats(t, x, a, b):
    m = (t >= a) & (t < b); s = x[m]
    return dict(n=int(m.sum()), std=float(np.std(s)), range=float(s.max() - s.min()))

def main():
    t, x = load(os.path.join(D, 'flag_edge.csv'))
    rest = float(np.median(x[(t > 240) & (t < 276)]))
    print(f'rest position: {rest:.2f} px')
    rows = []
    for name, a, b in WINDOWS:
        s = window_stats(t, x, a, b); d = x[(t >= a) & (t < b)] - rest
        rows.append([name, a, b, s['n'], round(s['std'], 2), round(s['range'], 1), round(float(d.min()), 1), round(float(d.max()), 1)])
        print(f'{name:24s} {a:6.1f}-{b:6.1f} s  n={s["n"]:4d}  std={s["std"]:5.2f}  range={s["range"]:5.1f}  min={d.min():+6.1f}  max={d.max():+6.1f}')
    print(f'settle time: {settle_time(t, x, rest):.2f} s')
    tr, xr = load(os.path.join(D, 'reference_stick_edge.csv'))
    fs = [np.std(x[(t >= a) & (t < b)]) for a, b in QUIET]; rs = [np.std(xr[(tr >= a) & (tr < b)]) for a, b in QUIET]
    print('quiet windows   flag std   stick std')
    for (a, b), f1, r1 in zip(QUIET, fs, rs): print(f'  {a}-{b} s      {f1:.2f}       {r1:.2f}')
    with open(os.path.join(D, 'windows.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['window', 'start_s', 'end_s', 'frames', 'std_px', 'range_px', 'min_disp_px', 'max_disp_px']); w.writerows(rows)
        for (a, b), f1, r1 in zip(QUIET, fs, rs): w.writerow([f'quiet {a}-{b} flag vs stick', a, b, '', round(f1, 2), round(r1, 2), '', ''])
    out = []
    for p in sorted(glob.glob(os.path.join(D, 'robust_*.csv'))):
        thr, r0, r1 = map(int, re.findall(r'thr(\d+)_rows(\d+)-(\d+)', p)[0])
        tt, xx = load(p); rr = float(np.median(xx[(tt > 240) & (tt < 276)]))
        on = xx[(tt >= 226) & (tt < 233.5)] - rr; still = xx[(tt >= 237) & (tt < 276)]
        out.append([thr, f'{r0}-{r1}', round(float(np.abs(on).max()), 1), round(settle_time(tt, xx, rr), 2), round(float(np.std(still)), 2)])
    print('thr  rows     max|disp| hand on   settle s   still std')
    for r in out: print(f'{r[0]:4d} {r[1]:8s} {r[2]:10.1f} {r[3]:10.2f} {r[4]:10.2f}')
    with open(os.path.join(D, 'robustness.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['threshold', 'rows', 'max_abs_disp_hand_on_px', 'settle_s', 'still_std_px']); w.writerows(out)

if __name__ == '__main__':
    main()
