"""Synthesised cinematic score for the CES 2027 fly-through (12 s, 48 kHz stereo). Hit points mirror world.js T."""
import sys, wave
import numpy as np

SR, DUR = 48000, 12.0
N = int(SR * DUR)
rs = np.random.RandomState(2027)
T_SPACE, T_VEGAS, T_STRIP, T_HALL = 3.0, 4.5, 6.5, 10.0
BEAT = 0.5
mix = np.zeros((N, 2))      # dry bus
rev = np.zeros((N, 2))      # reverb send

def add(t0, sig, gain=1.0, pan=0.0, send=0.25):
    i0 = int(round(t0 * SR))
    if i0 < 0: sig = sig[-i0:]; i0 = 0
    n = min(len(sig), N - i0)
    if n <= 0: return
    if sig.ndim == 1:
        st = np.stack([sig[:n] * np.sqrt((1 - pan) / 2) * 1.414, sig[:n] * np.sqrt((1 + pan) / 2) * 1.414], 1)
    else:
        st = sig[:n]
    mix[i0:i0 + n] += st * gain; rev[i0:i0 + n] += st * gain * send

def tx(dur): return np.arange(int(dur * SR)) / SR

def band(x, lo, hi, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** order) / (1 + (f / hi) ** order)
    return np.fft.irfft(X * g, len(x))

def saw(f, dur, fc=2000.0, vib=0.0, phase=None):
    """band-limited saw with a static spectral tilt (cheap low-pass)"""
    x = tx(dur); K = int(min(48, (SR / 2 - 500) // f))
    ph = 2 * np.pi * f * x + (vib * np.sin(2 * np.pi * 5.2 * x) if vib else 0) + (rs.rand() * 6.28 if phase is None else phase)
    out = np.zeros(len(x))
    for k in range(1, K + 1):
        out += np.sin(k * ph) / k / (1 + (k * f / fc) ** 2)
    return out

def env(dur, a, d, s=0.0, r=0.05, hold=None):
    x = tx(dur); hold = dur - r if hold is None else hold
    e = np.minimum(1, x / max(a, 1e-4)) * (s + (1 - s) * np.exp(-np.maximum(0, x - a) / max(d, 1e-4)))
    return e * np.clip((dur - x) / r, 0, 1)

def sweep(f0, f1, dur, curve=1.0):
    x = tx(dur); f = f0 * (f1 / f0) ** ((x / dur) ** curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR), x

# ---------- instruments ----------
def braam(f, dur=3.0, g=1.0):
    out = np.zeros((int(dur * SR), 2))
    for mult, lvl in ((1, 1.0), (2, 0.8), (3, 0.35), (4, 0.3)):
        for det in (-9, -3, 4, 10):
            v = saw(f * mult * 2 ** (det / 1200), dur, fc=900 + 500 * mult) * lvl
            out[:, 0 if det < 0 else 1] += v
    x = tx(dur); e = np.minimum(1, x / 0.035) * (0.25 + 0.75 * np.exp(-x / 0.9)) * np.clip((dur - x) / 0.6, 0, 1)
    out = np.tanh(out * 0.9) * e[:, None]
    growl = 1 + 0.12 * np.sin(2 * np.pi * 27 * x) * np.exp(-x / 0.6)
    return out * growl[:, None] * g

def taiko(g=1.0, f0=120, f1=42, dur=0.9):
    s, x = sweep(f0, f1, dur, 0.28)
    body = np.tanh(s * np.exp(-x * 5.5) * 3.0)
    skin = band(rs.randn(len(x)), 90, 900) * np.exp(-x * 16) * 0.9
    stick = band(rs.randn(len(x)), 1500, 7000) * np.exp(-x * 90) * 0.45
    return (body + skin + stick) * g

def tom(g=1.0, f=95):
    s, x = sweep(f * 1.7, f, 0.35, 0.3)
    return (np.tanh(s * np.exp(-x * 11) * 2.2) + band(rs.randn(len(x)), 200, 2500) * np.exp(-x * 40) * 0.5) * g

def hat(g=1.0):
    x = tx(0.06); return band(rs.randn(len(x)), 6000, 14000) * np.exp(-x * 80) * g

def crash(dur=2.4, g=1.0):
    x = tx(dur); return band(rs.randn(len(x)), 3500, 15000, 2) * (np.exp(-x * 2.2) * 0.8 + np.exp(-x * 14) * 0.6) * g

def boom(dur=2.6, g=1.0):
    s, x = sweep(105, 30, dur, 0.3)
    return (np.tanh(s * np.exp(-x * 1.9) * 2.4) + band(rs.randn(len(x)), 25, 160) * np.exp(-x * 2.4) * 0.9) * g

def riser(dur, g=1.0, curve=3.0):
    x = tx(dur); u = x / dur; nz = rs.randn(len(x))
    s, _ = sweep(90, 900, dur, 1.7)
    return ((band(nz, 200, 1500) * (1 - u) + band(nz, 1800, 12000) * u) * 0.7 + s * 0.25) * u ** curve * g

def whoosh(dur=0.5, g=1.0):
    x = tx(dur); u = x / dur; nz = rs.randn(len(x))
    return (band(nz, 300, 2500) * (1 - u) + band(nz, 900, 9000) * u) * np.sin(np.pi * u) ** 2.5 * g

def spicc(f, g=1.0):       # short string stab
    d = 0.16; return (saw(f, d, 3200) + 0.6 * saw(f * 1.004, d, 3200) + 0.5 * saw(f * 2, d, 2600)) * env(d, 0.006, 0.05, 0, 0.03) * g

def horn(f, dur, g=1.0):
    v = sum(saw(f * 2 ** (c / 1200), dur, 1500, vib=0.06) for c in (-6, 0, 7))
    e = env(dur, 0.07, 0.6, 0.75, 0.12)
    return np.tanh(v * 0.7) * e * g

def pad(freqs, dur, attack=0.25, release=0.5, fc=1300):
    out = np.zeros((int(dur * SR), 2))
    for i, f in enumerate(freqs):
        out[:, 0] += saw(f * 2 ** (-7 / 1200), dur, fc) / (1 + i * 0.15)
        out[:, 1] += saw(f * 2 ** (7 / 1200), dur, fc) / (1 + i * 0.15)
    x = tx(dur); e = np.minimum(1, x / attack) * np.clip((dur - x) / release, 0, 1)
    return out * e[:, None] / len(freqs) ** 0.7

NOTE = {n: 440 * 2 ** ((i - 57) / 12) for i, n in enumerate(f"{p}{o}" for o in range(0, 8) for p in ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
CHORDS = [  # start, end, root (ostinato), pad voicing
    (0.0, T_SPACE, 'D3', ['D2', 'D3', 'F3', 'A3', 'D4']),
    (T_SPACE, T_VEGAS, 'A#2', ['A#1', 'A#2', 'D3', 'F3', 'A#3', 'D4']),
    (T_VEGAS, T_STRIP, 'F3', ['F2', 'F3', 'A3', 'C4', 'F4']),
    (T_STRIP, 8.5, 'C3', ['C2', 'C3', 'E3', 'G3', 'C4', 'E4']),
    (8.5, 9.25, 'G2', ['G1', 'G2', 'A#3', 'D4', 'G4']),
    (9.25, T_HALL, 'A2', ['A1', 'A2', 'C#4', 'E4', 'A4']),
]

# ---------- arrangement ----------
# big hits: brass + drum + sub + cymbal
for t0, root, g in ((0.0, 'D1', 1.0), (T_SPACE, 'A#0', 0.95), (T_VEGAS, 'F1', 1.0), (T_STRIP, 'C1', 1.0)):
    add(t0, braam(NOTE[root] * 2, 3.0, 0.5 * g), send=0.35)
    add(t0, taiko(1.0 * g, 130, 38, 1.2), send=0.45); add(t0, boom(2.4, 0.55 * g), send=0.2); add(t0, crash(2.2, 0.26 * g), send=0.5)

# pads
for a, b, _, voicing in CHORDS:
    add(a, pad([NOTE[v] for v in voicing], b - a + 0.25, 0.12 if a else 0.02, 0.3), 0.26 + 0.2 * a / T_HALL, send=0.5)

# string ostinato (16ths), crescendo towards the hall
PAT = [0, 0, 7, 0, 12, 0, 7, 0]
t = 0.5; i = 0
while t < T_HALL - 1e-6:
    root = next(NOTE[c[2]] for c in CHORDS if c[0] <= t < c[1])
    acc = 1.0 if i % 4 == 0 else 0.62
    g = (0.11 + 0.2 * (t / T_HALL) ** 1.2) * acc
    add(t, spicc(root * 2 ** (PAT[i % 8] / 12), g), pan=-0.35, send=0.35)
    add(t, spicc(root * 2 * 2 ** (PAT[(i + 4) % 8] / 12), g * 0.55), pan=0.35, send=0.35)
    t += BEAT / 4; i += 1

# percussion
def groove(a, b, level, kick=False, hats=False):
    t = a
    while t < b - 1e-6:
        for off, gg, f in ((0.0, 1.0, 82), (0.375, 0.7, 104), (0.75, 0.85, 92)):       # 3-3-2
            if a <= t + off < b: add(t + off, tom(level * gg, f), pan=(-0.25, 0.3, 0.0)[int(off * 8) % 3], send=0.4)
        if kick:
            for off in (0.0, 0.5):
                if t + off < b: add(t + off, taiko(level * 0.75, 110, 44, 0.6), send=0.3)
        if hats:
            for k in range(8):
                if t + k * 0.125 < b: add(t + k * 0.125, hat(level * (0.2 if k % 2 else 0.12)), pan=0.4 if k % 2 else -0.4, send=0.15)
        t += 1.0
groove(1.0, T_SPACE, 0.34)
groove(T_VEGAS, T_STRIP, 0.5, kick=True, hats=True)
groove(T_STRIP, 9.5, 0.62, kick=True, hats=True)
def roll(a, b, g0, g1, step0=0.125, step1=0.0625):
    t = a
    while t < b - 1e-6:
        u = (t - a) / (b - a); add(t, tom(lerp(g0, g1, u), 80 + 50 * u), pan=0.5 * np.sin(t * 40), send=0.4); t += lerp(step0, step1, u)
lerp = lambda a, b, u: a + (b - a) * u
roll(2.5, T_SPACE, 0.2, 0.6); roll(4.0, T_VEGAS, 0.2, 0.65); roll(6.0, T_STRIP, 0.25, 0.7); roll(9.25, T_HALL, 0.3, 0.95)
add(2.0, taiko(0.7), send=0.4); add(9.0, taiko(0.9, 125, 40, 1.0), send=0.4); add(9.0, crash(1.2, 0.14), send=0.4)

# brass theme
MELODY = [(1.0, 1.0, 'D4', 0.5), (2.0, 0.5, 'F4', 0.55), (2.5, 0.5, 'A4', 0.6), (3.0, 0.75, 'A#4', 0.7), (3.75, 0.75, 'D5', 0.75),
          (4.5, 1.0, 'A4', 0.85), (5.5, 0.5, 'C5', 0.85), (6.0, 0.5, 'F5', 0.9), (6.5, 1.0, 'E5', 0.95), (7.5, 0.5, 'D5', 0.9), (8.0, 0.5, 'C5', 0.9),
          (8.5, 0.5, 'D5', 0.95), (9.0, 0.25, 'G5', 1.0), (9.25, 0.75, 'A5', 1.05)]
for t0, d, n, g in MELODY:
    add(t0, horn(NOTE[n], d + 0.08, 0.2 * g), pan=0.15, send=0.55)
    add(t0, horn(NOTE[n] / 2, d + 0.08, 0.17 * g), pan=-0.15, send=0.55)

# flight FX: jet roar on the runway, sonic boom, risers into each cut, fly-bys
x = tx(T_SPACE); u = x / T_SPACE
jet = band(rs.randn(len(x)), 180, 5000, 2) * (0.25 + 0.75 * u ** 1.5) + sweep(260, 1900, T_SPACE, 1.4)[0] * 0.07 * u
add(0.0, jet * np.minimum(1, x / 0.3) * np.clip((T_SPACE - x) / 0.15, 0, 1), 0.17, send=0.2)
add(0.0, band(rs.randn(len(x)), 30, 120) * (1 - u) ** 0.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * x)), 0.22, send=0.1)   # runway rumble
for t0, d, g in ((T_SPACE, 0.9, 0.7), (T_VEGAS, 0.7, 0.75), (T_STRIP, 0.6, 0.6), (T_HALL, 1.0, 1.0)):
    add(t0 - d, riser(d, 0.3 * g), send=0.3)
x = tx(1.3); add(T_SPACE + 0.1, band(rs.randn(len(x)), 500, 9000, 2) * np.sin(np.pi * x / 1.3) ** 2, 0.16, send=0.3)   # hypersonic air
for t0, pan in ((5.25, -0.6), (5.8, 0.6), (6.42, 0.7), (6.95, -0.7), (7.45, 0.6), (7.95, -0.5), (8.3, 0.8), (9.55, 0.0)):
    add(t0 - 0.22, whoosh(0.45, 0.2), pan=pan, send=0.3)

# finale
# a breath of near-silence right before the final hit
for bus in (mix, rev):
    i0, i1 = int(9.86 * SR), int(T_HALL * SR); bus[i0:i1] *= np.linspace(1, 0.12, i1 - i0)[:, None]; bus[i1:] *= 0.5
add(T_HALL, braam(NOTE['D2'], 2.0, 0.8), send=0.4)
add(T_HALL, taiko(1.5, 135, 34, 1.6), send=0.5); add(T_HALL, boom(2.0, 0.95), send=0.25); add(T_HALL, crash(2.0, 0.42), send=0.6)
add(T_HALL, pad([NOTE[v] for v in ['D2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5']], DUR - T_HALL, 0.02, 1.3, 1800), 1.0, send=0.6)
for n, g in (('D5', 0.2), ('A5', 0.16), ('D6', 0.11), ('D4', 0.2)):
    add(T_HALL, horn(NOTE[n], DUR - T_HALL - 0.1, g) * np.exp(-tx(DUR - T_HALL - 0.1) / 1.4), pan=0.2 if n != 'D4' else -0.2, send=0.6)
add(T_HALL + 0.5, taiko(0.5, 110, 40, 1.0), send=0.5)

# ---------- reverb + master ----------
ir_n = int(2.6 * SR); ix = np.arange(ir_n) / SR
wet = np.zeros_like(mix)
for ch in range(2):
    ir = band(rs.randn(ir_n), 150, 6500, 2) * np.exp(-ix * 2.6); ir[: int(0.012 * SR)] = 0
    wet[:, ch] = np.fft.irfft(np.fft.rfft(rev[:, ch], N + ir_n) * np.fft.rfft(ir, N + ir_n))[:N]
wet *= 0.9 * np.sqrt(np.mean(rev ** 2) / (np.mean(wet ** 2) + 1e-12))
out = mix + wet
out = np.stack([band(out[:, c], 24, 16000, 2) for c in range(2)], 1)
out /= np.percentile(np.abs(out), 99.7)
out = np.tanh(out * 1.1)
tt = np.arange(N) / SR
out *= (np.minimum(1, tt / 0.004) * np.clip((DUR - tt) / 0.9, 0, 1))[:, None] * 0.92

with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'intro.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
print('ok peak', float(np.abs(out).max()), 'rms', float(np.sqrt(np.mean(out ** 2))))
