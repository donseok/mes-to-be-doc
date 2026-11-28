"""Synthesised sound design for the CES 2027 intro (10 s, 48 kHz stereo). Timings mirror intro.js."""
import sys, wave
import numpy as np

SR, DUR = 48000, 10.0
N = int(SR * DUR)
t = np.arange(N) / SR
rs = np.random.RandomState(2027)
T_IMPACT, T_KW, KWD, T_MAP, T_IMPLODE, T_FINAL = 1.3, 3.2, 0.4, 5.6, 7.6, 7.9
mix = np.zeros((N, 2))

def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) * 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, len(x))

def seg(t0, dur):
    i0 = int(t0 * SR); n = min(int(dur * SR), N - i0)
    return i0, n, np.arange(n) / SR

def add(t0, sig, pan=0.0, gain=1.0):
    i0 = int(t0 * SR); n = min(len(sig), N - i0)
    mix[i0:i0 + n, 0] += sig[:n] * gain * np.sqrt((1 - pan) / 2) * 1.414
    mix[i0:i0 + n, 1] += sig[:n] * gain * np.sqrt((1 + pan) / 2) * 1.414

def sweep(f0, f1, dur, curve=1.0):
    x = np.arange(int(dur * SR)) / SR
    f = f0 * (f1 / f0) ** ((x / dur) ** curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR), x

def boom(dur=2.2, f0=95, f1=34, g=1.0):
    s, x = sweep(f0, f1, dur, 0.35)
    body = s * np.exp(-x * 2.2)
    crack = band(rs.randn(len(x)), 300, 9000) * np.exp(-x * 9) * 0.55
    rumble = band(rs.randn(len(x)), 30, 180) * np.exp(-x * 2.6) * 0.8
    return (np.tanh(body * 2.2) + crack + rumble) * g

def riser(dur, g=1.0, curve=3.0):
    x = np.arange(int(dur * SR)) / SR; u = x / dur
    nz = rs.randn(len(x))
    lo, hi = band(nz, 150, 1200), band(nz, 1500, 11000)
    s, _ = sweep(70, 720, dur, 1.6)
    env = u ** curve
    return ((lo * (1 - u) + hi * u) * 0.6 + s * 0.35 + np.sin(2 * np.pi * 55 * x) * 0.3) * env * g

def kick(f0=150, f1=46, dur=0.32):
    s, x = sweep(f0, f1, dur, 0.3)
    return np.tanh(s * np.exp(-x * 13) * 2.5) + band(rs.randn(len(x)), 2500, 12000) * np.exp(-x * 70) * 0.5

def blip(f, dur=0.5, decay=9.0):
    x = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 2.01 * x)) * np.exp(-x * decay) * np.minimum(1, x / 0.004)

def tick(dur=0.04, f=2600):
    x = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * x) * 0.6 + band(rs.randn(len(x)), 3000, 12000) * 0.5) * np.exp(-x * 150)

def pad(freqs, dur, attack, release):
    x = np.arange(int(dur * SR)) / SR; out = np.zeros((len(x), 2))
    for k, f in enumerate(freqs):
        for det, ch in ((-0.25, 0), (0.25, 1)):
            ph = rs.rand() * 6.28
            out[:, ch] += (np.sin(2 * np.pi * (f + det) * x + ph) + 0.3 * np.sin(2 * np.pi * (f * 2 + det) * x + ph)) / (1 + k * 0.35)
    env = np.minimum(1, x / attack) * np.minimum(1, np.maximum(0, (dur - x) / release))
    return out * env[:, None] / len(freqs)

# 1) warp riser → impact
add(0.0, riser(T_IMPACT, 0.75, 2.6))
add(T_IMPACT, boom(2.4, 100, 32, 1.0))
# 2) digit roll: fast ticks decelerating, then four locks
tk = T_IMPACT + 0.14; gap = 0.028
while tk < T_IMPACT + 1.0:
    add(tk, tick(), pan=rs.uniform(-0.5, 0.5), gain=0.16); gap *= 1.09; tk += gap
for i in range(4):
    add(T_IMPACT + 0.62 + i * 0.16, kick(210, 80, 0.14), pan=-0.4 + i * 0.27, gain=0.3)
    add(T_IMPACT + 0.62 + i * 0.16, blip(660 * 2 ** (i / 6), 0.3, 16), pan=-0.4 + i * 0.27, gain=0.14)
# 3) whoosh into keyword barrage
add(T_KW - 0.36, riser(0.36, 0.5, 2.0))
A1 = 55.0
for i in range(6):
    t0 = T_KW + i * KWD
    add(t0, kick(), gain=0.85)
    add(t0, band(rs.randn(int(0.18 * SR)), 1800, 9000) * np.exp(-np.arange(int(0.18 * SR)) / SR * 28), pan=(-1) ** i * 0.5, gain=0.22)
    i0, n, x = seg(t0, KWD)
    f = A1 * 2 ** ((0, 0, 3, 3, 5, 7)[i] / 12)
    bass = np.tanh(np.sin(2 * np.pi * f * x) * 2.0) * np.exp(-x * 3.5) * np.minimum(1, x / 0.005)
    add(t0, bass, gain=0.42)
    add(t0 + KWD / 2, tick(0.05, 5200), pan=(-1) ** (i + 1) * 0.6, gain=0.14)
    add(t0 + KWD * 0.78, riser(KWD * 0.22, 0.16, 1.5), pan=(-1) ** i * 0.4)
# 4) route scene: pad, pings, arc glide, team pops
add(T_MAP, boom(1.4, 70, 36, 0.45))
p = pad([110, 164.81, 220, 246.94, 329.63], T_FINAL - T_MAP + 0.1, 0.5, 0.35)
i0 = int(T_MAP * SR); mix[i0:i0 + len(p)] += p * 0.5
add(5.82, blip(1318.5, 0.9, 6), pan=-0.3, gain=0.2)
s, x = sweep(330, 990, 0.95, 1.0); u = x / 0.95
add(5.95, s * np.sin(np.pi * u) ** 1.5, pan=0.2, gain=0.07)
add(6.88, blip(1760, 1.0, 5), pan=0.5, gain=0.22)
for n_ in range(4):
    add(6.72 + n_ * 0.09, blip(880 * 2 ** ((0, 4, 7, 12)[n_] / 12), 0.35, 14), pan=-0.5 + n_ * 0.1, gain=0.15)
# 5) implode → final hit + sustained chord
add(T_IMPLODE - 0.25, riser(T_FINAL - T_IMPLODE + 0.25, 0.9, 3.2))
add(T_FINAL, boom(2.6, 110, 30, 1.1))
p = pad([55, 110, 164.81, 220, 277.18, 329.63, 440, 659.26], DUR - T_FINAL, 0.03, 1.2)
i0 = int(T_FINAL * SR); mix[i0:i0 + len(p)] += p * 0.95
i0, n, x = seg(T_FINAL, DUR - T_FINAL)
shim = band(rs.randn(n), 5000, 14000) * np.exp(-x * 2.2) * 0.12
add(T_FINAL, shim, pan=-0.3); add(T_FINAL, np.roll(shim, 700), pan=0.3)
add(8.85, blip(1760, 1.1, 4), pan=0.0, gain=0.07)  # light-sweep sparkle

# reverb (decaying-noise impulse), master
ir_n = int(1.9 * SR); ix = np.arange(ir_n) / SR
wet = np.zeros_like(mix)
for ch in range(2):
    ir = band(rs.randn(ir_n), 200, 7000) * np.exp(-ix * 3.4)
    wet[:, ch] = np.fft.irfft(np.fft.rfft(mix[:, ch], N + ir_n) * np.fft.rfft(ir, N + ir_n))[:N]
wet /= np.max(np.abs(wet)) + 1e-9
out = mix + wet * 0.22 * np.max(np.abs(mix))
out /= np.max(np.abs(out))
out = np.tanh(out * 1.5) / np.tanh(1.5)
fade = np.minimum(1, np.minimum(t / 0.02, (DUR - t) / 0.5))
out *= fade[:, None] * 0.89

with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'intro.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype('<i2').tobytes())
print('ok', out.shape, float(np.abs(out).max()))
