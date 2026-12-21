"""Draws every figure in the README from the CSVs in ../data."""
import os, sys
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'analysis'))
from stats import load, RELEASE, QUIET, D

INK, GRID, CY, GOLD, GRN, RED = '#1b2430', '#d9dee5', '#0aa5c2', '#d99a00', '#1f9d55', '#d64545'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': INK, 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150})
OUT = os.path.dirname(os.path.abspath(__file__))
t, x = load(os.path.join(D, 'flag_edge.csv')); rest = float(np.median(x[(t > 240) & (t < 276)])); d = x - rest

# 1. whole timeline
fig, ax = plt.subplots(figsize=(10, 3.6))
ax.axvspan(214, 233.5, color=GOLD, alpha=0.12, lw=0); ax.text(223.7, 9, 'hand on the pole', ha='center', color=GOLD)
ax.axvspan(254, 259, color=CY, alpha=0.12, lw=0); ax.text(256.5, 9, 'astronaut\nwalks past', ha='center', color=CY, va='top')
ax.plot(t, d, color=INK, lw=1); ax.axvline(RELEASE, color=GRN, ls='--', lw=1.2); ax.text(RELEASE + 0.5, -24, 'hands off', color=GRN)
ax.set_xlim(210, 290); ax.set_ylim(-28, 12); ax.set_xlabel('time in the NASA video (s)'); ax.set_ylabel('free edge vs rest (px)')
fig.tight_layout(); fig.savefig(os.path.join(OUT, '01-displacement.png')); plt.close(fig)

# 2. the release
fig, ax = plt.subplots(figsize=(7, 3.4)); m = (t > 231) & (t < 240)
ax.axhspan(-1, 1, color=GRN, alpha=0.12, lw=0); ax.plot(t[m], d[m], color=INK, lw=1.6, marker='o', ms=2)
ax.axvline(RELEASE, color=GRN, ls='--', lw=1.2); ax.text(RELEASE + 0.1, 3.2, 'hands off', color=GRN)
ax.set_xlabel('time in the NASA video (s)'); ax.set_ylabel('free edge vs rest (px)')
fig.tight_layout(); fig.savefig(os.path.join(OUT, '02-release.png')); plt.close(fig)

# 3. flag at rest vs a metal stick in the ground
tr, xr = load(os.path.join(D, 'reference_stick_edge.csv'))
fs = [np.std(x[(t >= a) & (t < b)]) for a, b in QUIET]; rs = [np.std(xr[(tr >= a) & (tr < b)]) for a, b in QUIET]
fig, ax = plt.subplots(figsize=(6.5, 3.4)); k = np.arange(len(QUIET))
ax.bar(k - 0.18, fs, 0.34, color=CY, label='flag, free edge'); ax.bar(k + 0.18, rs, 0.34, color='#8a96a3', label='metal stick in the ground')
ax.set_xticks(k, [f'{a}-{b} s' for a, b in QUIET]); ax.set_ylabel('frame-to-frame scatter, std (px)'); ax.set_ylim(0, max(fs + rs) * 1.4); ax.legend(frameon=False, ncol=2, loc='upper left')
fig.tight_layout(); fig.savefig(os.path.join(OUT, '03-flag-vs-stick.png')); plt.close(fig)

# 4. robustness
import csv
rows = list(csv.DictReader(open(os.path.join(D, 'robustness.csv'))))
lab = [f"{r['threshold']} / {r['rows']}" for r in rows]
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
axs[0].barh(lab, [float(r['settle_s']) for r in rows], color=GRN); axs[0].set_xlabel('settle time after hands off (s)'); axs[0].invert_yaxis()
axs[1].barh(lab, [float(r['still_std_px']) for r in rows], color=CY); axs[1].set_xlabel('scatter at rest, std (px)'); axs[1].invert_yaxis(); axs[1].set_yticklabels([])
axs[0].set_ylabel('threshold / rows'); fig.tight_layout(); fig.savefig(os.path.join(OUT, '04-robustness.png')); plt.close(fig)
print('figures written')
