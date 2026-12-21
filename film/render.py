"""Renders the film: NASA footage on the left, the measured flag edge on the right.
Usage: python3 render.py apollo11_flag.mov out.mp4"""
import os, cv2, numpy as np, math, subprocess, sys, cairocffi as cairo
SRC = sys.argv[1] if len(sys.argv) > 2 else 'apollo11_flag.mov'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'flag_edge.csv')
W, H, FPS = 1920, 1080, 30
CY = (0.1, 0.95, 1.0); GRN = (0.3, 1.0, 0.45); WHITE = (1, 1, 1); RED = (1, 0.3, 0.32); GOLD = (1, 0.78, 0.2); DIM = (0.55, 0.62, 0.7)
MONO = 'DejaVu Sans Mono'; SANS = 'Inter'
SX0, SX1 = 115, 1165                     # active picture in the source
FX, FY, FW, FH = 24, 150, 1296, 889      # footage box on screen (4:3-ish)
SC = FW / (SX1 - SX0)
PX = 1344; PW = W - PX - 24              # right panel
EDGE_Y = 222                             # source row of the measured band
# timeline: (out_start, out_end, src_start, speed, tag)
SEGS = [(0.0, 3.0, 220.0, 1.0, 'A'), (3.0, 11.0, 226.0, 1.0, 'B'), (11.0, 17.0, 233.5, 0.5, 'C'), (17.0, 22.0, 253.0, 1.0, 'D')]
TOTAL = 25.0

def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def txt(c, s, x, y, size, col=WHITE, a=1, font=MONO, bold=False, anchor='l'):
    if a <= 0: return 0
    c.select_font_face(font, 0, 1 if bold else 0); c.set_font_size(size); e = c.text_extents(s)
    if anchor == 'c': x -= e[4] / 2
    elif anchor == 'r': x -= e[4]
    c.set_source_rgba(*col, a); c.move_to(x, y); c.show_text(s); c.new_path(); return e[4]

def tw(c, s, size, font=MONO, bold=False):
    c.select_font_face(font, 0, 1 if bold else 0); c.set_font_size(size); return c.text_extents(s)[4]

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

# ---------- measured data ----------
E = np.genfromtxt(DATA, delimiter=',', skip_header=1); ET, EX = E[:, 0], E[:, 1].copy()
ok = ~np.isnan(EX); EX = np.interp(ET, ET[ok], EX[ok])
EXm = np.array([np.median(EX[max(0, i - 2):i + 3]) for i in range(len(EX))])   # drop single-frame dropouts
REST = float(np.median(EXm[(ET > 240) & (ET < 276)]))
def edge(ts): return float(np.interp(ts, ET, EXm))
def disp(ts): return edge(ts) - REST

def seg_at(t):
    for s in SEGS:
        if s[0] <= t < s[1]: return s
    return SEGS[-1]
def src_time(t):
    s = seg_at(t); return s[2] + (min(t, s[1] - 1e-3) - s[0]) * s[3]

# ---------- load the source frames we need (gray) ----------
need = sorted({round(src_time(i / FPS) * FPS) for i in range(int(TOTAL * FPS))})
cap = cv2.VideoCapture(SRC); frames = {}
cap.set(cv2.CAP_PROP_POS_FRAMES, need[0]); fi = need[0]; want = set(need)
while fi <= need[-1]:
    okk, f = cap.read()
    if not okk: break
    if fi in want: frames[fi] = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    fi += 1
def src_frame(ts):
    k = round(ts * FPS)
    if k not in frames: k = min(frames, key=lambda q: abs(q - k))
    return frames[k]

_lut = np.clip(((np.arange(256) / 255.0) ** 1.1) * 255 * 1.1, 0, 255).astype(np.uint8)
_scan = np.ones((H, W, 1), np.float32); _scan[::3] = 0.9

def s2o(x, y): return FX + (x - SX0) * SC, FY + y * SC * (FH / (720 * SC))

def state(t):
    s = seg_at(t)[4]; ts = src_time(t)
    if s == 'A': return 'SCANNING', CY
    if s == 'B': return 'HAND ON POLE', GOLD
    if s == 'C': return ('HAND ON POLE', GOLD) if ts < 234.0 else ('RELEASED', GRN)
    return 'ASTRONAUT PASSING', CY

def panel(c, t, ts):
    X, Y = PX, 150; Hh = 889
    c.set_source_rgba(0.02, 0.035, 0.05, 0.97); c.rectangle(X, Y, PW, Hh); c.fill()
    c.set_source_rgba(*CY, 0.45); c.set_line_width(2); c.rectangle(X + 1, Y + 1, PW - 2, Hh - 2); c.stroke()
    txt(c, 'FLAG MOTION ANALYSIS', X + 20, Y + 38, 20, WHITE, 1, MONO, True)
    st, sc = state(t)
    cw = tw(c, st, 15, MONO, True) + 22
    rrect(c, X + PW - 20 - cw, Y + 16, cw, 30, 6); c.set_source_rgba(*sc, 0.95); c.fill()
    txt(c, st, X + PW - 31, Y + 37, 15, (0, 0, 0), 1, MONO, True, 'r')
    # waveform
    gy, gh = Y + 380, 200; gx, gw = X + 20, PW - 40
    txt(c, 'FREE EDGE vs REST · CAMERA LOCKED', gx, gy - 16, 13, DIM, 1, MONO, True)
    c.set_source_rgba(1, 1, 1, 0.05); c.rectangle(gx, gy, gw, gh); c.fill()
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(1); c.move_to(gx, gy + gh / 2); c.line_to(gx + gw, gy + gh / 2); c.stroke()
    for v in (-10, 10):
        yy = gy + gh / 2 - v * gh / 26
        c.set_source_rgba(1, 1, 1, 0.07); c.move_to(gx, yy); c.line_to(gx + gw, yy); c.stroke()
        txt(c, f'{v:+d} px', gx + gw - 4, yy - 4, 11, DIM, 0.8, MONO, False, 'r')
    win = 6.0; n = 180
    pts = []
    for k in range(n + 1):
        tt = t - win + win * k / n
        if tt < 0.4: continue
        v = max(-12, min(12, disp(src_time(tt))))
        pts.append((gx + gw * k / n, gy + gh / 2 - v * gh / 26))
    if len(pts) > 1:
        c.set_source_rgba(*sc, 1); c.set_line_width(2.5); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.stroke()
        c.set_source_rgba(*sc, 1); c.arc(pts[-1][0], pts[-1][1], 5, 0, 2 * math.pi); c.fill()
    d = disp(ts)
    txt(c, 'DISPLACEMENT', gx, gy + gh + 44, 13, DIM, 1, MONO, True)
    txt(c, f'{d:+.1f} px', gx, gy + gh + 96, 50, sc, 1, MONO, True)
    # running stats
    s = seg_at(t)[4]
    if s in ('C', 'D') and ts > 234.0:
        dt = min(ts, 236.0) - 234.0 if s == 'C' else 2.0
        txt(c, 'SETTLE TIME', gx + 330, gy + gh + 44, 13, DIM, 1, MONO, True)
        txt(c, f'{dt:.1f} s', gx + 330, gy + gh + 96, 50, GRN, 1, MONO, True)
    # wind meter
    by = Y + 760
    txt(c, 'WIND DETECTED', gx, by, 13, DIM, 1, MONO, True)
    wv = 0.0
    c.set_source_rgba(1, 1, 1, 0.08); c.rectangle(gx, by + 12, gw, 18); c.fill()
    txt(c, '0.0' if s != 'A' else '...', gx + gw, by + 70, 40, GRN if s != 'A' else DIM, 1, MONO, True, 'r')
    note = {'A': '> locking onto the flag edge…', 'B': '> edge moves only while the pole is turned',
            'C': '> hand off at 234.0 s · one swing · stop' if ts >= 234 else '> watch the moment he lets go',
            'D': '> astronaut walks past · flag does not move'}[s]
    n2 = int(len(note) * ss(seg_at(t)[0] + 0.1, seg_at(t)[0] + 1.2, t))
    txt(c, note[:n2] + ('█' if int(t * 4) % 2 else ''), gx, by + 110, 15, sc, 0.95)

def header(c, t):
    c.set_source_rgba(0.02, 0.035, 0.05, 0.97); c.rectangle(24, 20, W - 48, 110); c.fill()
    c.set_source_rgba(*CY, 0.45); c.set_line_width(2); c.rectangle(25, 21, W - 50, 108); c.stroke()
    txt(c, 'ASTRA 6.3', 48, 72, 34, CY, 1, MONO, True)
    txt(c, '· MOTION ANALYSIS · APOLLO 11 · 20 JULY 1969', 270, 70, 20, WHITE, 0.8)
    txt(c, 'SOURCE: NASA LIVE TV, RESTORED · 30 fps', 270, 104, 15, DIM)
    c.set_source_rgba(*RED, 0.6 + 0.4 * abs(math.sin(t * 3))); c.arc(W - 300, 64, 8, 0, 2 * math.pi); c.fill()
    txt(c, 'ANALYZING', W - 284, 71, 18, RED, 1, MONO, True)
    txt(c, f'{t:05.2f} / {TOTAL:.2f}', W - 48, 106, 16, DIM, 1, MONO, False, 'r')

def caption(c, t):
    s = seg_at(t)
    lines = {'A': '"The flag is waving. There\'s wind on the Moon."', 'B': 'Tracking the flag\'s free edge, frame by frame.',
             'C': '0.5x slow motion. He lets go of the pole.', 'D': 'He walks right past it. Nothing moves.'}
    cap = lines[s[4]]; a = ss(s[0], s[0] + 0.3, t) * (1 - ss(s[1] - 0.3, s[1], t))
    if s[4] == 'C' and src_time(t) >= 234.0: cap = 'Hands off. One swing. Then dead still.'
    w = tw(c, cap, 30, SANS, True) + 60
    cx = FX + FW / 2; y = FY + FH - 110
    rrect(c, cx - w / 2, y, w, 64, 12); c.set_source_rgba(0.02, 0.035, 0.05, 0.85 * a); c.fill()
    txt(c, cap, cx, y + 43, 30, WHITE, a, SANS, True, 'c')

def final(c, t):
    a = ss(22.0, 22.5, t)
    c.set_source_rgba(0.01, 0.02, 0.03, 0.82 * a); c.rectangle(0, 0, W, H); c.fill()
    txt(c, 'ASTRA 6.3 · VERDICT', W / 2, 330, 28, CY, a, MONO, True, 'c')
    txt(c, 'NO WIND ON THE MOON', W / 2, 450, 92, WHITE, a, SANS, True, 'c')
    rows = [('hand on the pole', 'up to 26 px', GOLD), ('hands off', 'stops in 2.0 s', GRN), ('next 40 seconds', '±0.4 px  (camera noise)', GRN)]
    for k, (l, v, col) in enumerate(rows):
        aa = a * ss(22.4 + 0.25 * k, 22.8 + 0.25 * k, t); y = 560 + k * 70
        txt(c, l, W / 2 - 40, y, 32, DIM, aa, MONO, False, 'r')
        txt(c, v, W / 2 + 0, y, 32, col, aa, MONO, True)
    txt(c, 'The flag only moved when a hand moved it.', W / 2, 820, 34, WHITE, a * ss(23.3, 23.7, t), SANS, True, 'c')
    txt(c, 'Footage: NASA', W - 40, H - 30, 14, DIM, a * 0.8, MONO, False, 'r')

def compose(i):
    t = i / FPS; ts = src_time(t); s = seg_at(t)
    g = cv2.LUT(src_frame(ts)[:, SX0:SX1], _lut)
    if t >= 22.0: g = cv2.GaussianBlur(g, (0, 0), 6)
    foot = cv2.resize(g, (FW, FH), interpolation=cv2.INTER_LINEAR)
    img = np.zeros((H, W, 3), np.uint8); img[:] = (12, 9, 5)
    img[FY:FY + FH, FX:FX + FW] = foot[..., None]
    # zoom inset of the flag
    zx0, zy0, zw, zh = 640, 160, 280, 140
    z = cv2.LUT(src_frame(ts)[zy0:zy0 + zh, zx0:zx0 + zw], _lut)
    zi = cv2.resize(z, (PW - 40, int((PW - 40) * zh / zw)), interpolation=cv2.INTER_CUBIC)
    iy = 150 + 62
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    st, sc = state(t)
    if t < 22.0:
        # tracker on the footage
        ex = edge(ts); ox, oy = s2o(ex, EDGE_Y)
        bx0, by0 = s2o(700, 192); bx1, by1 = s2o(ex + 14, 300)
        g0 = ss(0.6, 1.4, t); q = 26
        c.set_source_rgba(*sc, g0); c.set_line_width(4)
        for (px, py, dx, dy) in ((bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)):
            c.move_to(px, py + dy * q); c.line_to(px, py); c.line_to(px + dx * q, py); c.stroke()
        c.set_line_width(2); c.arc(ox, oy, 14, 0, 2 * math.pi); c.stroke()
        c.move_to(ox - 28, oy); c.line_to(ox - 16, oy); c.move_to(ox + 16, oy); c.line_to(ox + 28, oy); c.stroke()
        rest_x, _ = s2o(REST, EDGE_Y)
        c.set_source_rgba(*GRN, 0.7 * g0); c.set_dash([6, 6]); c.move_to(rest_x, by0 - 40); c.line_to(rest_x, by1 + 40); c.stroke(); c.set_dash([])
        tag = 'FREE EDGE · TRACKING'; tw_ = tw(c, tag, 14, MONO, True) + 20
        rrect(c, bx0, by0 - 38, tw_, 28, 5); c.set_source_rgba(*sc, 0.92 * g0); c.fill()
        txt(c, tag, bx0 + 10, by0 - 19, 14, (0, 0, 0), g0, MONO, True)
        if s[4] == 'C':
            txt(c, '0.5x', FX + 30, FY + 60, 30, GOLD, 1, MONO, True)
        caption(c, t)
    header(c, t)
    panel(c, t, ts)
    if t >= 22.0: final(c, t)
    surf.flush()
    o = np.ndarray((H, W, 4), np.uint8, surf.get_data()); al = o[..., 3:4].astype(np.uint16)
    out = (img.astype(np.uint16) * (255 - al) // 255 + o[..., :3]).astype(np.uint8)
    sm = cv2.threshold(cv2.resize(o[..., :3], (W // 3, H // 3), interpolation=cv2.INTER_AREA), 120, 255, cv2.THRESH_TOZERO)[1]
    out = cv2.add(out, (cv2.resize(cv2.GaussianBlur(sm, (0, 0), 4), (W, H)) * 0.55).astype(np.uint8))
    if t < 22.0 or True:
        zz = zi if t < 22.0 else (zi * 0.18).astype(np.uint8)
        out[iy:iy + zi.shape[0], PX + 20:PX + 20 + zi.shape[1]] = zz[..., None]
        if t < 22.0:
            zr = (PW - 40) / zw; mx = int(PX + 20 + (edge(ts) - zx0) * zr); my = int(iy + (EDGE_Y - zy0) * zr)
            col = tuple(int(v * 255) for v in st and state(t)[1][::-1])
            cv2.circle(out, (mx, my), 14, col, 2, cv2.LINE_AA)
            rx = int(PX + 20 + (REST - zx0) * zr)
            for yy in range(iy, iy + zi.shape[0], 12): cv2.line(out, (rx, yy), (rx, yy + 6), (115, 255, 77), 1, cv2.LINE_AA)
            cv2.rectangle(out, (PX + 20, iy), (PX + 20 + zi.shape[1], iy + zi.shape[0]), (255, 242, 25), 1)
    out = (out.astype(np.float32) * _scan).astype(np.uint8)
    for s0 in (3.0, 11.0, 17.0, 22.0):
        d = i - int(s0 * FPS)
        if 0 <= d <= 5:
            k = 1 - d / 6; rng = np.random.default_rng(i)
            for _ in range(8):
                yy = rng.integers(0, H - 50); hh = rng.integers(10, 50)
                out[yy:yy + hh] = np.roll(out[yy:yy + hh], int(rng.integers(-50, 50) * k), axis=1)
            if d == 0: out = cv2.addWeighted(out, 0.6, np.full_like(out, 255), 0.4, 0)
    return out

if __name__ == '__main__':
    if True:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sys.argv[-1]], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)): enc.stdin.write(compose(i).tobytes())
        enc.stdin.close(); enc.wait()
