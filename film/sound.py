"""Sound design. The tone's pitch follows the measured flag edge.
Usage: python3 sound.py apollo11_flag.mov  (writes sound.wav)"""
import numpy as np, wave, sys
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else 'apollo11_flag.mov', '/dev/null']
import render as R

SR = 48000; T = R.TOTAL; N = int(SR * T)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
out = np.zeros((N, 2))

def env(x, a, d):
    e = np.ones_like(x); e = np.minimum(e, x / max(a, 1e-4)); return np.clip(e, 0, 1) * np.exp(-np.maximum(x, 0) / d)

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig)); s = sig[:j - i] * gain
    out[i:j, 0] += s * (1 - pan) ; out[i:j, 1] += s * (1 + pan)

def lp(x, k):  # cheap low-pass (moving average, applied twice)
    ker = np.ones(k) / k; return np.convolve(np.convolve(x, ker, 'same'), ker, 'same')

# 1) space drone: low detuned sines + filtered noise, swells at the end
drone = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 55.4 * t + 1) + 0.35 * np.sin(2 * np.pi * 82.5 * t)
         + 0.25 * np.sin(2 * np.pi * 110.3 * t))
drone *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t) ** 2
air = lp(rng.standard_normal(N), 60) * 3
dr = (drone * 0.05 + air * 0.025) * np.clip(t / 1.5, 0, 1) * np.where(t > 22, 1.6, 1.0) * np.clip((T - t) / 1.2, 0, 1)
out[:, 0] += dr; out[:, 1] += np.roll(dr, 240)

# 2) Quindar tones (the NASA radio beep, 2525 Hz, 250 ms) + radio static
def quindar(f=2525, d=0.25):
    x = np.arange(int(SR * d)) / SR; return np.sin(2 * np.pi * f * x) * np.clip(np.minimum(x, d - x) / 0.005, 0, 1)
def static(d):
    x = rng.standard_normal(int(SR * d)); x = x - lp(x, 8); return x * np.hanning(len(x))
add(static(0.9), 0.0, 0.06); add(quindar(), 0.15, 0.10)
add(static(0.7), 24.0, 0.06); add(quindar(2475), 24.15, 0.10)

# 3) sonified data: a tone whose pitch follows the measured flag displacement
f = np.zeros(N); amp = np.zeros(N)
for k in range(0, N, 480):
    tt = k / SR
    if tt < 0.8 or tt >= 22.0: continue
    d = R.disp(R.src_time(tt))
    f[k:k + 480] = 440 * 2 ** (np.clip(d, -26, 26) / 26)
    amp[k:k + 480] = 1.0
f = lp(f, 400); amp = lp(amp, 2000)
ph = 2 * np.pi * np.cumsum(f) / SR
tone = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * amp * 0.045
out[:, 0] += tone; out[:, 1] += tone

# 4) tracker ticks: fast while the hand is on the pole, slow when still
x = 0.9
while x < 22.0:
    seg = R.seg_at(x)[4]; d = abs(R.disp(R.src_time(x)))
    tick = np.sin(2 * np.pi * 3200 * np.arange(int(SR * 0.012)) / SR) * np.exp(-np.arange(int(SR * 0.012)) / (SR * 0.003))
    add(tick, x, 0.05 + min(d, 10) * 0.006, 0.3 if int(x * 10) % 2 else -0.3)
    x += 0.12 if (seg == 'B' or (seg == 'C' and R.src_time(x) < 234)) else 0.5

# 5) glitch whooshes on cuts
def whoosh(d=0.45):
    n = int(SR * d); x = rng.standard_normal(n); x = x - lp(x, 4)
    return x * np.sin(np.linspace(0, np.pi, n)) ** 2
def glitch():
    n = int(SR * 0.18); x = np.sign(np.sin(2 * np.pi * 90 * np.arange(n) / SR)) * rng.random(n)
    return x * np.exp(-np.arange(n) / (SR * 0.05))
for s0 in (3.0, 11.0, 17.0):
    add(whoosh(), s0 - 0.3, 0.12); add(glitch(), s0, 0.10)

# 6) slow-motion: low pulse, and a "release" ping at the hand-off
for k in range(6):
    n = int(SR * 0.5); x = np.arange(n) / SR
    add(np.sin(2 * np.pi * 48 * x) * np.exp(-x / 0.18), 11.0 + k, 0.25)
rel = 11.0 + (234.0 - 233.5) / 0.5
x = np.arange(int(SR * 1.6)) / SR
add((np.sin(2 * np.pi * 880 * x) + 0.5 * np.sin(2 * np.pi * 1320 * x)) * np.exp(-x / 0.5), rel, 0.09)

# 7) verdict hit at 22 s: sub drop + noise burst + chord
x = np.arange(int(SR * 2.5)) / SR
sub = np.sin(2 * np.pi * (60 * np.exp(-x * 1.5) + 30) * x) * np.exp(-x / 0.9)
add(sub, 22.0, 0.55); add(whoosh(0.8), 21.5, 0.18)
chord = sum(np.sin(2 * np.pi * fr * x) for fr in (220, 277.2, 329.6, 440)) * np.exp(-x / 1.4) * np.clip(x / 0.05, 0, 1)
add(chord, 22.0, 0.05)
for k, tt in enumerate((22.4, 22.65, 22.9)):
    xb = np.arange(int(SR * 0.15)) / SR
    add(np.sin(2 * np.pi * (1200 + 200 * k) * xb) * np.exp(-xb / 0.04), tt, 0.08)

out = np.tanh(out * 1.4) * 0.9
pk = np.abs(out).max(); out = out / pk * 0.89
with wave.open('sound.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok', pk)
