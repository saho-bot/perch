import numpy as np, wave
from scipy.signal import butter, sosfilt

sr = 48000
m = np.zeros((sr * 28, 2))
rng = np.random.default_rng(926)


def hit(t, d, kind, gain, n=60, p=0):
    start = round(sr * t)
    s = np.arange(round(sr * d)) / sr
    tau = np.pi * 2
    f = 440 * 2 ** ((n - 69) / 12)
    ph = tau * f * s
    a = np.exp(-4 * s / d)
    noise = rng.normal(size=len(s))

    def bp(x, l, h):
        return sosfilt(butter(2, [l, h], "bandpass", fs=sr, output="sos"), x)

    if kind == "key":
        y = (
            np.sin(ph + 0.55 * np.sin(2 * ph) * np.exp(-14 * s))
            + 0.4 * np.sin(ph * 1.003)
            + 0.22 * np.sin(2 * ph)
        ) * a
    elif kind == "bass":
        y = np.tanh(
            1.4 * np.sin(ph + 0.55 * np.sin(ph) * np.exp(-8 * s))
            + 0.34 * np.sin(ph * 2)
            + 0.2 * np.sin(ph * 3)
        ) * np.exp(-1.9 * s / d)
    elif kind == "kick":
        y = np.sin(48 * tau * s + 18 * (1 - np.exp(-53 * s))) * np.exp(
            -13 * s
        ) + 0.18 * noise * np.exp(-300 * s)
    elif kind == "snap":
        y = (
            bp(noise, 800, 9300)
            * (a**2 + 0.6 * (s > 0.014) * np.exp(-50 * (s - 0.014)))
            + 0.3 * np.sin(184 * tau * s) * a
        )
    elif kind == "hat":
        y = bp(noise, 7600, 15000) * a**1.5
    elif kind == "swish":
        y = (
            bp(noise, 480, 6800) * np.sin(np.pi * s / d) ** 3
            + bp(noise, 95, 500) * np.sin(np.pi * s / d) ** 2
        )
    elif kind == "blip":
        y = np.sin(ph * (1 + 0.4 * s / d)) * a + 0.2 * np.sin(2 * ph) * a
    elif kind == "tap":
        y = bp(noise, 1200, 6000) * a + 0.45 * np.sin(ph * 1.18) * a
    elif kind == "bell":
        y = (np.sin(ph) + 0.35 * np.sin(2.004 * ph) + 0.16 * np.sin(3.01 * ph)) * a
    y *= np.minimum(s * 880, 1) * np.minimum((d - s) * 100, 1) * gain

    def put(at, size, pan):
        at = round(at)
        l = min(len(y), len(m) - at)
        if l > 0:
            m[at : at + l] += y[:l, None] * np.array([1 - pan, 1 + pan]) * size

    put(start, 1, p)
    if kind in ["key", "bell", "blip"]:
        put(start + 0.185 * sr, 0.17, -p)
        put(start + 0.379 * sr, 0.09, p)


for b in range(14):
    base = 2 * b
    root, ch = [
        [38, [57, 61, 64, 66]],
        [42, [57, 61, 64, 68]],
        [35, [57, 61, 62, 66]],
        [40, [56, 59, 62, 66]],
    ][b % 4]
    if b == 13:
        root, ch = 38, [57, 61, 64, 66]
    for dt in [0, 0.77, 1.51] if b not in [2, 4, 11, 13] else [0]:
        for j, n in enumerate(ch):
            hit(
                base + dt + 0.012 * j,
                0.73 if b != 13 else 1.75,
                "key",
                0.054,
                n,
                p=(j - 1.5) * 0.21,
            )
    if b in [2, 11]:
        continue
    for dt in [0, 0.75, 1.25, 1.76] if b != 13 else [0]:
        hit(
            base + dt,
            0.37 if b != 13 else 1.64,
            "bass",
            0.175,
            root + (12 if dt == 0.75 else 0),
        )
    for dt in [0, 1, 1.75] if b not in [0, 4, 13] else [0]:
        hit(base + dt, 0.4, "kick", 0.31)
    if b == 13:
        continue
    for dt in [0.5, 1.5]:
        hit(base + dt, 0.21, "snap", 0.122, 71, 0.06)
    for dt in range(8):
        hit(
            base + 0.25 * dt + 0.018 * (dt % 2),
            0.104 if dt != 7 else 0.2,
            "hat",
            0.036 if dt % 2 == 0 else 0.067,
            52,
            (-1) ** dt * 0.19,
        )
    if b in [1, 3, 6, 7, 8, 9, 10, 12]:
        for i, n in enumerate([ch[2], ch[3], ch[1], ch[0]]):
            hit(base + [0.26, 0.51, 1.13, 1.52][i], 0.39, "key", 0.055, n + 12, p=0.26)
for at in [1.31, 9.69, 10.45, 11.38, 13.92, 19.49, 20.31]:
    hit(at, 0.078, "tap", 0.2, 84)
for at in [1.53, 3.95, 5.1, 6.28, 8.16, 11.57, 13.91, 17.97, 20.97, 23.04, 24.27]:
    hit(at, 0.64, "swish", 0.128, 64, -0.21)
for i in range(10):
    hit(1.91 + 0.229 * i, 0.175, "swish", 0.15, 72, 0.27)
for i in range(19):
    hit(12.18 + 0.056 * i, 0.052, "tap", 0.066, 76 + i % 4, (-1) ** i * 0.13)
for i in range(17):
    hit(14.98 + 0.052 * i, 0.108, "blip", 0.022, 59 + rng.integers(0, 24), -0.25)
for t, n in [
    (0.29, 78),
    (4.55, 76),
    (4.75, 81),
    (7.76, 81),
    (7.89, 86),
    (11.45, 81),
    (14.5, 85),
    (18.71, 81),
    (19.6, 83),
    (20.41, 85),
    (21.62, 78),
    (21.78, 81),
    (25.13, 74),
    (25.34, 81),
    (25.55, 85),
    (26, 86),
]:
    hit(t, 0.80, "bell", 0.106, n)
m = np.tanh(m * 1.54) * np.minimum(1, (28 - np.arange(len(m)) / sr) * 1.35)[:, None]
with wave.open("pop.wav", "wb") as o:
    o.setparams((2, 2, sr, 0, "NONE", ""))
    o.writeframes((m * 31700).astype("<i2").tobytes())
