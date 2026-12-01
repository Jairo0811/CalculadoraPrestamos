"""Música original del tráiler LoanCalcRD — Web + Mobile.

Electrónica futurista instrumental sintetizada desde cero con NumPy/SciPy
(sin muestras ni bucles de terceros): obra original, libre de derechos.

120 BPM en 4/4 → un compás = 2 s = una escena del tráiler.
  0–2 s  Am  intro: pad, destello del logotipo
  2–4 s  F   entra el pulso (bombo, bajo, arpegio)
  4–6 s  C   portal: barrido + golpe cuando aparece el teléfono
  6–8 s  G   ambos dispositivos: subida de tensión
  8–10 s Am  impacto final y cola con desvanecimiento

Uso: python3 trailer/scripts/music.py trailer/build/music.wav
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48_000
DUR = 10.0
N = int(SR * DUR)
BEAT = 0.5
rng = np.random.default_rng(2026)
t = np.arange(N) / SR


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def env_adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    e = np.ones(n) * s
    e[:a] = np.linspace(0, 1, a, endpoint=False) if a else e[:a]
    e[a:a + d] = np.linspace(1, s, max(d, 1))[: len(e[a:a + d])]
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def place(buf, sig, start):
    i = int(start * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[: j - i]


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, 'high', fs=SR, output='sos'), x)


def saw(freq, n, detune=0.0):
    ph = np.cumsum(np.full(n, freq * (1 + detune)) / SR)
    return 2 * (ph % 1) - 1


L = np.zeros(N)
R = np.zeros(N)

# Acordes (MIDI) por compás: Am, F, C, G, Am
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62], [57, 60, 64, 69]]
roots = [45, 41, 48, 43, 45]

# 1) Pad: sierras desafinadas y filtradas, entrada suave
for bar, chord in enumerate(chords):
    start, length = bar * 2.0, 2.3 if bar < 4 else 2.0
    n = int(length * SR)
    for k, note in enumerate(chord):
        for side, det in ((L, -0.004), (R, 0.004)):
            sig = saw(hz(note), n, det) + 0.6 * saw(hz(note + 12), n, -det)
            sig = lp(sig, 1400 if bar < 4 else 2400) * env_adsr(n, 0.35, 0.4, 0.75, 0.5)
            place(side, 0.035 * sig, start)

# 2) Bajo sub con pulso de corcheas desde el compás 2
for bar in range(1, 4):
    for step in range(8):
        n = int(0.24 * SR)
        x = np.arange(n) / SR
        f = hz(roots[bar] - 12)
        sig = np.sin(2 * np.pi * f * x) * env_adsr(n, 0.005, 0.08, 0.6, 0.08)
        start = bar * 2.0 + step * 0.25
        place(L, 0.28 * sig, start)
        place(R, 0.28 * sig, start)

# 3) Bombo en negras (2–7.5 s) con pausa antes del impacto
def kick(amp=1.0, dur=0.45):
    n = int(dur * SR)
    x = np.arange(n) / SR
    freq = 45 + 120 * np.exp(-x * 28)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return amp * np.sin(ph) * np.exp(-x * 7)


for b in range(4, 15):
    place(L, 0.55 * kick(), b * BEAT)
    place(R, 0.55 * kick(), b * BEAT)

# 4) Hi-hats en corcheas desde 4 s
for i in range(16, 32):
    n = int(0.06 * SR)
    noise = hp(rng.standard_normal(n), 8000) * np.exp(-np.arange(n) / SR * 70)
    amp = 0.05 if i % 2 else 0.03
    place(L if i % 4 else R, amp * noise, i * 0.25 + 0.0)
    place(R if i % 4 else L, amp * 0.6 * noise, i * 0.25)

# 5) Arpegio pluck en semicorcheas (2–8 s) con eco estéreo
for bar in range(1, 4):
    notes = chords[bar] + [chords[bar][0] + 12]
    for step in range(16):
        note = notes[[0, 1, 2, 3, 2, 1, 2, 3][step % 8]] + 12
        n = int(0.22 * SR)
        x = np.arange(n) / SR
        tri = 2 * np.abs(2 * ((hz(note) * x) % 1) - 1) - 1
        sig = lp(tri, 5000) * np.exp(-x * 18)
        start = bar * 2.0 + step * 0.125
        gain = 0.05 + 0.02 * (bar - 1)
        place(L, gain * sig, start)
        place(R, gain * 0.55 * sig, start + 0.1875)  # eco a 3/8 de pulso

# 6) Efectos: destello (0.4 s), barrido (3.6–4.2), golpe del teléfono (4.3), subida (6–8)
def boom(amp, dur=1.6, f0=70):
    n = int(dur * SR)
    x = np.arange(n) / SR
    freq = f0 * np.exp(-x * 1.2) + 30
    body = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-x * 2.2)
    crack = hp(rng.standard_normal(n), 1500) * np.exp(-x * 25) * 0.25
    return amp * (body + crack)


def whoosh(dur, rising=True, amp=0.12):
    n = int(dur * SR)
    x = np.linspace(0, 1, n)
    noise = rng.standard_normal(n)
    # Filtro de paso de banda variable aproximado por bloques
    out = np.zeros(n)
    blocks = 24
    for k in range(blocks):
        a, b = k * n // blocks, (k + 1) * n // blocks
        pos = (k + 0.5) / blocks
        fc = 400 + (7000 if rising else -0) * (pos if rising else 1 - pos)
        seg = noise[max(0, a - 2048):b]
        filt = lp(hp(seg, max(120, fc * 0.4)), min(fc * 1.6, 20000))
        out[a:b] = filt[-(b - a):]
    shape = np.sin(np.pi * x) ** 1.5 if not rising else x ** 2.2
    return amp * out * shape


def bell(note, amp=0.12, dur=2.4):
    n = int(dur * SR)
    x = np.arange(n) / SR
    f = hz(note)
    sig = sum(np.sin(2 * np.pi * f * m * x) * np.exp(-x * (2.5 + m)) / m for m in (1, 2.76, 5.4))
    return amp * sig


place(L, boom(0.45), 0.40); place(R, boom(0.45), 0.40)
place(L, bell(81), 0.40); place(R, bell(88, 0.08), 0.42)
w = whoosh(0.7, rising=False, amp=0.14)
place(L, w, 3.55); place(R, w[::-1] * 0.8, 3.55)
place(L, boom(0.5, 1.4, 90), 4.30); place(R, boom(0.5, 1.4, 90), 4.30)
place(L, bell(76, 0.08), 4.32); place(R, bell(83, 0.08), 4.34)
riser = whoosh(2.0, rising=True, amp=0.16)
place(L, riser, 6.0); place(R, riser, 6.0)
# subida tonal (sierra que sube una octava)
n = int(2.0 * SR)
x = np.arange(n) / SR
freq = hz(57) * 2 ** (x / 2.0)
ris = np.sin(2 * np.pi * np.cumsum(freq) / SR) * (x / 2.0) ** 2
place(L, 0.05 * lp(ris, 3000), 6.0); place(R, 0.05 * lp(ris, 3000), 6.0)

# 7) Impacto final (8 s): bombo grande + sub + campana
place(L, 1.0 * kick(1.0, 1.2), 8.0); place(R, 1.0 * kick(1.0, 1.2), 8.0)
place(L, boom(0.7, 2.0, 55), 8.0); place(R, boom(0.7, 2.0, 55), 8.0)
place(L, bell(69, 0.14, 2.0), 8.0); place(R, bell(76, 0.12, 2.0), 8.02)

# Reverberación: convolución con ruido de caída exponencial (estéreo decorrelado)
ir_n = int(1.8 * SR)
ir_t = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-ir_t * 3.2)
irR = rng.standard_normal(ir_n) * np.exp(-ir_t * 3.2)
irL, irR = lp(irL, 6000), lp(irR, 6000)
wetL = fftconvolve(L, irL)[:N] * 0.018
wetR = fftconvolve(R, irR)[:N] * 0.018
L, R = L + wetL, R + wetR

# Master: limpieza de graves, saturación suave, desvanecimiento final
L, R = hp(L, 28), hp(R, 28)
mix = np.stack([L, R], axis=1)
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.max(np.abs(mix)) / 10 ** (-1.0 / 20)  # pico a -1 dBFS
fade = int(0.45 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
fade_in = int(0.02 * SR)
mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]

out = sys.argv[1] if len(sys.argv) > 1 else 'music.wav'
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
print(f'{out}: {DUR:.1f} s, {SR} Hz, estéreo')
