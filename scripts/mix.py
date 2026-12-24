"""python mix.py <project> <style>: voice + optional music + effects made here from scratch (no sound files needed) -> out/mix-<style>.wav at -14 LUFS"""
import json, os, subprocess, sys
import numpy as np

D, STYLE = sys.argv[1:3]; OUT = os.path.join(D, "out"); T = json.load(open(os.path.join(OUT, "timing.json"), encoding="utf-8")); S = json.load(open(os.path.join(D, "story.json"), encoding="utf-8"))
SR = 48000; TOT = T["total"]; N = int(round(TOT * SR)); R = np.random.default_rng(4); fx = np.zeros((N + 4 * SR, 2))
def load(f, extra=()): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, *extra, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)

# ---------------------------------------------------------------- effects
def put(x, at, v, pan=0.0):
    if x.ndim == 1: x = np.stack([x, x], 1)
    a = int(at * SR); o = max(0, -a); e = min(len(fx), a + len(x))
    if e > a + o: fx[a + o:e] += x[o:e - a] * v * np.array([min(1, 1 - pan), min(1, 1 + pan)])
def band(n, lo, hi):
    f = np.fft.rfft(R.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); x = np.fft.irfft(f * np.exp(-((np.log((q + 1) / np.sqrt(lo * hi))) / np.log(hi / lo)) ** 2 * 2.5), n); return x / np.abs(x).max()
def ramp(s): n = int(s * SR); return n, np.arange(n) / SR
def thump(at, v=1, f=(170, 55), ln=.32): n, t = ramp(ln); put(np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f[1] + (f[0] - f[1]) * np.exp(-t * 16)) / SR)) * np.exp(-t * 3 / ln) * np.minimum(1, t * 400), at, .42 * v)
def tone(at, midi, v, pan=0.0, ln=1.4): n, t = ramp(ln); f = 440 * 2 ** ((midi - 69) / 12); put(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 4), (2, .45, 7), (3.01, .2, 11), (5.4, .1, 20))) * np.minimum(1, t * 800), at, v, pan)
def chime(at, v=1, notes=(76, 81, 84, 88)): [tone(at + .09 * i, m, .13 * v, .15 * i - .25) for i, m in enumerate(notes)]
def whoosh(at, v=1, ln=.42):
    n, t = ramp(ln); u = t / ln; lo, hi = band(n, 250, 900), band(n, 1200, 5000); put(np.stack([(lo * (1 - u) + hi * u) * np.sin(np.pi * u) ** 2 * (1 - .5 * u), (lo * (1 - u) + hi * u) * np.sin(np.pi * u) ** 2 * (.5 + .5 * u)], 1), at - ln * .55, .42 * v)
def scuff(at, v=1, ln=.4): n, t = ramp(ln); u = t / ln; put(band(n, 450, 2600) * np.minimum(1, u * 20) * (1 - u) ** 1.7, at, .36 * v)
def snap(at, v=1): n, t = ramp(.09); put(band(n, 900, 2600) * np.exp(-t * 62) * np.minimum(1, t * 3000), at, .5 * v, float(R.random() * .3 - .15))
def pop(at, v=1): n, t = ramp(.09); put(np.sin(2 * np.pi * np.cumsum(420 + 900 * np.minimum(1, t / .05)) / SR) * np.exp(-t * 45) * np.minimum(1, t * 900), at, .42 * v)
def boom(at, v=1): thump(at, 1.5 * v, (110, 37), 1.3); n, t = ramp(.7); put(band(n, 60, 700) * np.exp(-t * 7), at, .5 * v)
def splash(at, v=1): n, t = ramp(.8); put(band(n, 700, 6000) * np.exp(-t * 6) * np.minimum(1, t * 60), at, .4 * v); [pop(at + .12 + .07 * i, .3 * v) for i in range(5)]
# these four last for a while: "for" seconds, default to the end of the shot
def steps(at, ln, v=1, every=.32):
    for i, b in enumerate(np.arange(at, at + ln, every)): thump(b, (.32 + .08 * (i % 2)) * v); scuff(b, .14 * v, .06)
def crickets(at, ln, v=1):
    n, t = ramp(.045)
    for i, b in enumerate(np.arange(at, at + ln, .62)): [put(np.sin(2 * np.pi * (4350 + 90 * (i % 2)) * t) * np.sin(np.pi * t / .045), b + .05 * (i % 3) + .06 * j, .035 * v, (-1) ** i * .6) for j in range(3)]
def claps(at, ln, v=1, every=np.pi / 12): [snap(b, .8 * v) for b in np.arange(at, at + ln, every)]
def crowd(at, ln, v=1):
    for _ in range(int(ln * 70)): b = R.random() * ln; n, t = ramp(.09); put(band(n, 900, 2600) * np.exp(-t * 62) * np.minimum(1, t * 3000), at + b, .06 * v * (.5 + R.random()) * min(1, b / .4, (ln - b) / .5), float(R.random() * 1.6 - .8))
def rain(at, ln, v=1): n, t = ramp(ln); put(np.stack([band(n, 900, 7000), band(n, 900, 7000)], 1) * (np.minimum(1, t / .5) * np.minimum(1, (ln - t) / .5))[:, None], at, .09 * v)
ONE = dict(thump=thump, chime=chime, whoosh=whoosh, scuff=scuff, clap=snap, pop=pop, boom=boom, splash=splash); LONG = dict(steps=steps, crickets=crickets, claps=claps, crowd=crowd, rain=rain)
def reel_time(s, t):   # scene second -> reel second, through this style's map
    m = s["maps"][STYLE]; k = next((k for k in range(1, len(m)) if t <= m[k][1]), len(m) - 1); a, b = m[k - 1], m[k]; return s["cut"] + a[0] + (t - a[1]) * (b[0] - a[0]) / max(1e-6, b[1] - a[1])
for i, s in enumerate(T["shots"]):
    for e in s["sfx"]:
        at = reel_time(s, e["at"]) if e.get("scene") else e["at"]; v = e.get("v", 1)
        if e["play"] in ONE: ONE[e["play"]](at, v)
        elif e["play"] in LONG: LONG[e["play"]](at, e.get("for", s["next"] - at), v, **({"every": e["every"]} if "every" in e else {}))
        else: sys.exit(f'shot {i + 1}: no effect called "{e["play"]}". There are: {", ".join([*ONE, *LONG])}')
fx = fx[:N]

# ---------------------------------------------------------------- loudness tools
def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.tobytes(), capture_output=True).stderr.decode(); s = p[p.rfind("Summary"):]
    return float(s.split("I:")[1].split("LUFS")[0]), float(s.split("Peak:")[1].split("dBFS")[0].replace("-inf", "-99"))
def limit(x, c=.84):   # look-ahead limiter, 4 ms
    from numpy.lib.stride_tricks import sliding_window_view as sw
    w = int(.004 * SR); need = np.minimum(1, c / np.maximum(np.abs(x).max(1), 1e-9)); q = sw(np.pad(need, (w, w), constant_values=1), 2 * w + 1).min(1); r = np.empty_like(q); z = 1.0; k = 1 - np.exp(-1 / (.09 * SR))
    for i, v in enumerate(q): z = v if v < z else z + (v - z) * k; r[i] = z
    return x * np.convolve(np.pad(r, (w // 2, w - w // 2 - 1), mode="edge"), np.ones(w) / w, "valid")[:len(x), None]

# ---------------------------------------------------------------- voice, song, balance
vf = os.path.join(OUT, "voice.wav"); vo = np.zeros((N, 2)); on = np.zeros(N)
if not T["draft"] and os.path.exists(vf):
    v = load(vf, ["-af", "highpass=f=80,equalizer=f=280:t=q:w=1:g=-1.5,equalizer=f=3800:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2.2:attack=10:release=150:makeup=2"]); n = min(N, len(v)); vo[:n] = v[:n]; vo *= 10 ** ((-15 - lufs(vo)[0]) / 20)
    e = np.abs(vo).max(1); w = int(.02 * SR); h = int(.3 * SR); on = np.clip(np.convolve((np.convolve(e, np.ones(w) / w, "same") > .02).astype(float), np.ones(h) / h, "same") * 1.6, 0, 1)
M = S.get("music"); M = {"file": M} if isinstance(M, str) else M or {}; mf = os.path.join(D, M.get("file", "music.mp3")); mus = np.zeros((N, 2)); LEVEL = dict(full=-15, soft=-20, low=-25, off=-90)
if os.path.exists(mf):
    s = load(mf); X = min(int(1.5 * SR), len(s) // 4); f = np.sin(np.linspace(0, np.pi / 2, X))[:, None]; loop = s[:-X].copy(); loop[:X] = loop[:X] * f + s[-X:] * f[::-1]    # the song loops without a gap if the reel is longer
    start = M.get("from", 0) if T["hit"] is None else M["peak"] - T["hit"]; mus = np.take(loop, np.arange(N) + int(start * SR), axis=0, mode="wrap").copy()
    if start < 0: k = min(N, int(-start * SR)); print(f"! the song's peak comes {-start:.1f} s too early to land there, so its opening is looped")
    pts = [(a, lv) for q in T["shots"] for a, lv in q["music"]]; bad = [lv for _, lv in pts if lv not in LEVEL]
    if bad: sys.exit(f"no music level called {bad[0]!r}: use {', '.join(LEVEL)}")
    want = np.zeros(N)
    for a, lv in pts: want[int(a * SR):] = LEVEL[lv]
    mute = want < -80; lv = 20 * np.log10(np.sqrt(np.convolve((mus ** 2).mean(1), np.ones(int(1.6 * SR)) / (1.6 * SR), "same")) + 1e-5); w = int(.8 * SR); g = np.clip((np.where(mute, -25, want) - lv) * .8, -30, 24)
    g = np.convolve(np.pad(g, (w // 2, w - w // 2 - 1), mode="edge"), np.ones(w) / w, "valid"); q = int(.05 * SR); keep = np.convolve(np.pad((~mute).astype(float), (q, 0), mode="edge"), np.ones(q) / q, "valid")[:N]
    mus *= (10 ** (g / 20) * keep)[:, None]; mus *= 10 ** ((-19 - lufs(mus)[0]) / 20); mus *= 10 ** (-6.5 * on[:, None] / 20)
else: print("No music file: voice and effects only")
mix = vo + mus + fx * .55 * 10 ** (-3 * on[:, None] / 20)
if np.abs(mix).max() < 1e-6: print("! nothing to hear yet")
else:
    for _ in range(2): mix = limit(mix * 10 ** ((-14 - lufs(mix)[0]) / 20))
    k = int(.05 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]; a, b = lufs(mix); print(f"Sound: {a} LUFS, peak {b} dB")
    db = lambda x, m: 10 * np.log10((x[m] ** 2).mean() + 1e-12)
    if on.any() and mus.any(): m = on > .9; print(f"While someone speaks: voice {db(vo, m):.0f} dB, music {db(mus, m):.0f} dB, effects {db(fx * .55, m):.0f} dB")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", os.path.join(OUT, f"mix-{STYLE}.wav")], input=mix.tobytes(), check=True)
