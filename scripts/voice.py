"""python voice.py <project>: finds every phrase and word in the voice recording, then fits the shots to it -> out/timing.json, out/voice.wav
With no recording it guesses the pace from the word count, so the picture can be judged before any voice is made."""
import json, os, subprocess, sys
import numpy as np

D = sys.argv[1]; OUT = os.path.join(D, "out"); os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(D, "story.json"), encoding="utf-8")); SHOTS = S["shots"]; SR = 48000; FPS = 30
STYLES = ["stick-figure", "minecraft"]; SPEED = float(S.get("speed", 1))
if not .5 <= SPEED <= 2: sys.exit("speed must be between 0.5 and 2")
plain = lambda c: c.replace("*", "").replace("|", " ")
PH = [(i, j, p) for i, s in enumerate(SHOTS) for j, p in enumerate(s["phrases"])]
SAY = [p.get("say") or plain(p["caption"]) for _, _, p in PH]; CAP = [plain(p["caption"]).split() for _, _, p in PH]
VOICE = S.get("voice") and os.path.join(D, S["voice"])
VOICE = VOICE if VOICE and os.path.exists(VOICE) else next((f for f in (os.path.join(D, "voice." + e) for e in ("mp3", "wav", "m4a")) if os.path.exists(f)), None)
def load(sr, extra=()): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", VOICE, *extra, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(np.float64)

def phrases(x, sr):
    """splits the recording at its pauses, then gives each phrase the run of pieces whose length fits its text best"""
    h = sr // 100; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, np.ones(3) / 3, "same"); on = e > max(np.percentile(e, 95) * .035, 1e-5)
    for quiet in (12, 9, 6, 4, 3):                    # shortest pause that counts, in 10 ms steps
        c = []; k = 0
        while k < len(on):
            if not on[k]: k += 1; continue
            b = k
            while k < len(on) and on[k:k + quiet].any(): k += 1
            if k - b >= 5: c.append((b / 100, min(k, len(on)) / 100))
        if len(c) >= len(SAY) * 1.4: break
    M, n = len(c), len(SAY)
    if M < n: sys.exit(f"The recording has {M} separate pieces but the story has {n} phrases. Was the whole script recorded? If so, join phrases that were read without a pause.")
    size = np.array([len(t.replace(" ", "")) + 2.0 for t in SAY]); rate = sum(b - a for a, b in c) / size.sum(); want = size * rate; INF = 1e9
    best = np.full((n + 1, M + 1), INF); frm = np.zeros((n + 1, M + 1), int); best[0][0] = 0
    for i in range(1, n + 1):
        for m in range(i, M - (n - i) + 1):
            for b in range(i - 1, m):
                if best[i - 1][b] >= INF: continue
                d = c[m - 1][1] - c[b][0]; cost = best[i - 1][b] + ((d - want[i - 1]) / (want[i - 1] + .35)) ** 2 - (1.1 * min(c[m][0] - c[m - 1][1], .6) if m < M else 0)
                if cost < best[i][m]: best[i][m] = cost; frm[i][m] = b
    out = []; m = M
    for i in range(n, 0, -1): b = frm[i][m]; out.append((max(0, c[b][0] - .04), min(len(x) / sr, c[m - 1][1] + .08))); m = b
    return out[::-1]

def spread(words, a, b): z = np.array([len(w) + 1.2 for w in words]); z = a + (b - a) * np.concatenate([[0], np.cumsum(z) / z.sum()]); return [[z[k], z[k + 1]] for k in range(len(words))]

guessed = 0
if VOICE:
    raw = load(16000); span = phrases(raw, 16000); model = None
    try:
        import stable_whisper
        model = stable_whisper.load_model(S.get("whisper", "base"), device="cpu", download_root=os.environ.get("WHISPER_DIR"))
    except ImportError: print("stable-ts is not installed: words are spread evenly inside each phrase")
    words = []
    for (a, b), say, cap in zip(span, SAY, CAP):
        w = None; est = spread(cap, a + .04, b - .08)
        if model is not None and len(say.split()) == len(cap):
            try: w = [[a + max(0, q.start), a + q.end] for s in model.align(np.concatenate([raw[int(a * 16000):int(b * 16000)], np.zeros(4800)]).astype(np.float32), say, language=S.get("language", "en")).segments for q in s.words]
            except Exception: w = None
            if w and (len(w) != len(cap) or any(abs(p[0] - q[0]) > .6 for p, q in zip(w, est)) or any(w[k + 1][0] - w[k][0] < .04 for k in range(len(w) - 1))): w = None
        elif model is not None: print(f'! spoken text and caption have different word counts, so words are estimated: "{" ".join(cap)}"')
        guessed += w is None; words.append(w or est)
else:
    span, words, k = [], [], 0.0
    for cap in CAP: d = .25 + .34 * len(cap); span.append((k, k + d)); words.append(spread(cap, k + .04, k + d - .08)); k += d + .3
tempo = lambda a, b: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", VOICE, "-af", f"atempo={SPEED}", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(np.float64).copy()

track = np.zeros(int((sum(b - a for a, b in span) / SPEED + 4 * len(SHOTS) + sum(p.get("pause", 0) for _, _, p in PH) + 60) * SR)); cut = 0.0; out = []; n = 0; hit = None; LAND = S["music"].get("land") if isinstance(S.get("music"), dict) else None
for i, s in enumerate(SHOTS):
    W = []; starts = []; ends = []; group = 0; add = 0; first = span[n][0]; lead = s.get("lead", .12 if i == 0 else .25)
    for p in s["phrases"]:
        a, b = span[n]; add += p.get("pause", 0); at = lambda t: cut + lead + (t - first) / SPEED + add; starts.append(at(a)); ends.append(at(b))
        if VOICE: x = tempo(a, b); f = min(len(x) // 2, int(.015 * SR)); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); q = int(at(a) * SR); track[q:q + len(x)] += x
        k = 0
        for part in p["caption"].split("|"):
            for w in part.split(): W.append(dict(c=group, w=w.replace("*", ""), hot="*" in w, a=round(at(words[n][k][0]), 3), z=round(at(words[n][k][1]), 3))); k += 1
            group += 1
        n += 1
    nxt = round((ends[-1] + s.get("tail", .45)) * FPS) / FPS
    def when(x):
        """'start', 'end', 'phrase:2', 'word:5', each with an optional +0.2 or -0.1, or a plain number of seconds after the cut -> seconds of the reel"""
        if isinstance(x, (int, float)): return cut + x
        t = x.replace("-", "+-").split("+"); name, _, k = t[0].partition(":"); d = sum(float(q) for q in t[1:])
        try: return {"start": lambda: cut, "end": lambda: nxt, "voiceend": lambda: ends[-1], "phrase": lambda: starts[int(k) - 1], "word": lambda: W[int(k) - 1]["a"]}[name]() + d
        except (KeyError, IndexError, ValueError): sys.exit(f'shot {i + 1}: cannot find the moment "{x}"')
    maps = {}
    for st in STYLES:
        keys = s.get("keys") or [["start", 0], ["end", s.get("scene", round(nxt - cut, 3))]]; keys = keys.get(st) if isinstance(keys, dict) else keys
        m = [[round(when(a) - cut, 4), float(b)] for a, b in keys]
        if m[0][0] > 0: m.insert(0, [0, m[0][1] - m[0][0]])
        if m[-1][0] < nxt - cut - 1e-3: m.append([round(nxt - cut, 4), m[-1][1] + nxt - cut - m[-1][0]])
        if any(m[k + 1][0] <= m[k][0] for k in range(len(m) - 1)): sys.exit(f"shot {i + 1}: the moments in keys must come one after the other, got {m}")
        maps[st] = m
    cards = [dict(text=c["text"], a=round(when(c.get("at", "start")), 3), z=round(when(c.get("until", "end")), 3)) for c in ([s["card"]] if "card" in s else s.get("cards", []))]
    mu = s.get("music", "soft"); mu = [["start", mu]] if isinstance(mu, str) else mu; music = [[round(when(a), 3), lv] for a, lv in mu]
    fx = [dict(e, at=round(when(e["at"]), 3)) if isinstance(e["at"], str) else dict(e, scene=True) for e in s.get("sfx", [])]
    for e in fx:
        if "until" in e: e["for"] = round(when(e.pop("until")) - (cut if e.get("scene") else e["at"]), 3)
    if LAND and str(LAND).split("/")[0] == str(i + 1): hit = when((str(LAND).split("/") + ["start"])[1])
    out.append(dict(cut=cut, next=nxt, phrases=[round(q, 3) for q in starts], words=W, maps=maps, cards=cards, music=music, sfx=fx)); cut = nxt
json.dump(dict(total=cut, draft=not VOICE, title=S.get("title", []), shots=out, hit=hit), open(os.path.join(OUT, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False)
if VOICE: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", os.path.join(OUT, "voice.wav")], input=track[:int(cut * SR)].tobytes(), check=True)
elif os.path.exists(os.path.join(OUT, "voice.wav")): os.remove(os.path.join(OUT, "voice.wav"))
print(("Voice: " + os.path.basename(VOICE) + f", {len(SAY)} phrases, {guessed} with estimated words") if VOICE else "No voice recording: DRAFT timing"); print(f"Total {cut:.1f} s")
for i, s in enumerate(out): print(f"  shot {i + 1:2d}  {s['cut']:6.2f} -> {s['next']:6.2f}  phrases at {s['phrases']}  {' '.join(w['w'] for w in s['words'])[:70]}")
