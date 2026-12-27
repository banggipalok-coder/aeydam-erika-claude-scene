"""Musik satu tema + efek suara untuk Erika Eiffel -> music.wav, sfx.wav, ruang.wav. Semua disintesis, tanpa sampel unduhan.
Efek dibaca dari work/bunyi.json (dibuat check.mjs dari daftar BUNYI di web/story.js). Efek tanpa penyebab di gambar DITOLAK."""
import json, sys, wave, zlib, numpy as np
D = json.load(open("work/bunyi.json")); SR, DUR = 48000, D["total"] / 30; N = int(DUR * SR); rng = np.random.default_rng(7)
def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / f) ** 4)
    return np.fft.irfft(X, len(x))
def T(d): return np.arange(max(8, int(d * SR))) / SR
def noise(d): return rng.standard_normal(len(T(d)))
def put(buf, s, t, g=1.0):
    i = int(t * SR); i, s = (0, s[-i:]) if i < 0 else (i, s); j = min(len(buf), i + len(s))
    if j > i: buf[i:j] += s[:j - i] * g
def tepi(s, a=.02, b=.05): n = len(s); t = np.arange(n) / SR; return s * np.minimum(1, t / a) * np.clip((n / SR - t) / b, 0, 1)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def gema(x, d=.9, g=.25): # gema pendek supaya bunyi berada di dalam ruang
    k = noise(d) * np.exp(-T(d) * 5.5); k = filt(k, 180, 4200); k /= np.sqrt((k ** 2).sum()); n = len(x) + len(k); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k, n), n)[:len(x)] * g + x

# ================= MUSIK: satu tema 5 not (D F# E C# D) untuk piano dan gesek. Nasib Erika hanya mengubah lapisan, tempo tetap.
music = np.zeros(N); BPM = 88; B8 = 60 / BPM / 2
def piano(m, d=1.2, br=1.0): t = T(d); f = mid(m); return (sum(np.sin(2 * np.pi * f * k * t * (1 + .00035 * k * k)) * np.exp(-t * (1.7 + 1.25 * k)) / k ** (1.55 - .5 * br) for k in range(1, 9)) + filt(noise(d), 800, 3000) * np.exp(-t * 90) * .10) * np.minimum(1, t / .003) * .8
def senar(m, d): t = T(d); ph = 2 * np.pi * np.cumsum(mid(m) * (1 + .0045 * np.sin(2 * np.pi * 5.1 * t) * np.minimum(1, t / .5))) / SR; return filt(sum(np.sin(k * ph + k) / k ** 1.35 for k in range(1, 8)), None, 2300) * np.minimum(1, t / .16) * np.clip((d - t) / .30, 0, 1) * .5
def alas(ms, d): t = T(d); s = sum(np.sin(2 * np.pi * mid(m) * k * t * (1 + .0012 * np.sin(m)) + m) / k ** 1.8 for m in ms for k in range(1, 5)); return filt(s, None, 1100) * np.minimum(1, t / .45) * np.clip((d - t) / .5, 0, 1) / len(ms)
def bas(m, d=.6): t = T(d); return (np.sin(2 * np.pi * mid(m) * t) + .35 * np.sin(4 * np.pi * mid(m) * t)) * np.exp(-t * 3.6) * np.minimum(1, t / .008)
def drum(): t = T(.6); return np.sin(2 * np.pi * np.cumsum(46 + 62 * np.exp(-t * 26)) / SR) * np.exp(-t * 7)
def tik(): t = T(.07); return filt(noise(.07), 3000, 9000) * np.exp(-t * 75)
# tema "Erika": lima nada yang naik ragu lalu pulang ke rumah, sama di seluruh video; warnanya ikut nasib tokoh
Bm, Gj, Em, Fs, Dj, A, Fm, Dsus = [47, 59, 62, 66, 71], [43, 55, 59, 62, 67], [40, 52, 59, 64, 67], [42, 54, 58, 61, 66], [38, 50, 57, 62, 66], [45, 52, 57, 61, 69], [42, 54, 57, 61, 66], [38, 50, 57, 62, 64]
JALUR = {"normal": [Dj, A, Bm, Gj], "terancam": [Bm, Gj, Em, Fs], "duka": [Bm, Fm, Gj, Fs], "tipis": [Bm, Dsus, Gj, A], "harap": [Gj, A, Dsus, Dj], "bangkit": [Dj, A, Gj, A], "puncak": [Bm, Gj, Em, Fs]}
TEMA, TEMA_M = [74, 78, 76, 73, 74], [71, 74, 73, 70, 71]
for a, b, mood in D["nasib"]:
    if mood == "jeda": continue
    t0, t1 = a / 30, (b + 1) / 30; J = JALUR[mood]; tm = TEMA_M if mood in ("normal", "bangkit", "harap") else TEMA; i = 0; t = t0
    while t < t1 - .06:
        c = J[(i // 8) % 4]; q = i % 8; sisa = t1 - t
        if q == 0:
            put(music, tepi(alas(c[1:], min(B8 * 8.8, sisa + .4))), t, {"tipis": .20, "duka": .34, "harap": .32, "puncak": .36}.get(mood, .26)); put(music, bas(c[0], 1.0), t, .22 if mood in ("tipis", "duka") else .32)
        if mood == "normal": put(music, piano(c[[1, 3, 2, 4, 3, 2, 4, 3][q]] + 12, .9, .7), t, .13)
        if mood == "terancam":
            put(music, piano(c[1] + (12 if q % 2 else 0), .4, 1.2), t, .15); put(music, tik(), t, .07 + .05 * (q % 2 == 0))
            if q in (0, 3, 6): put(music, drum(), t, .40)
        if mood == "puncak":
            if q in (0, 2, 3, 4, 6): put(music, drum(), t, .42)
            put(music, senar(c[2] if q % 2 else c[1], .30), t, .17)
        if mood == "bangkit":
            put(music, piano(c[[1, 3, 4, 3, 2, 4, 3, 4][q]] + 12, .9, .9), t, .15)
            if q in (0, 4): put(music, drum(), t, .26)
            if q in (2, 6): put(music, tik(), t, .14)
        if mood == "tipis" and q in (0, 3, 6): put(music, piano(c[3] + 12, 1.4, .3), t, .11)
        if mood in ("duka", "harap") and q in (0, 4): put(music, piano(c[2 + (q == 4)], 1.6, .4), t, .15)
        if i % 16 == 0 and mood not in ("tipis", "puncak"):
            for k, x in enumerate(tm):
                tt = t + k * B8 * 2.6
                if tt < t1 - .2: put(music, (senar if mood in ("duka", "harap", "bangkit") else piano)(x + (12 if mood in ("bangkit", "normal") else 0), min(B8 * 3.2, t1 - tt + .2)), tt, {"duka": .20, "harap": .20, "bangkit": .17}.get(mood, .14))
        t += B8; i += 1
put(music, tepi(alas([50, 57, 62, 66, 69], 1.0), .02, .4), DUR - .75, .4); put(music, piano(74, .9), DUR - .75, .16)

# ================= EFEK SUARA: bahan menentukan frekuensi, momen besar = hentakan + bahan + gema
def denyut(f, d, k=10, tek=0): t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + tek * np.exp(-t * 30))) / SR) * np.exp(-t * k)
def des(d, lo, hi, p=2): t = T(d); return filt(noise(d), lo, hi) * np.sin(np.pi * np.minimum(1, t / d)) ** p
def pecah(d, lo, hi, k): t = T(d); return filt(noise(d), lo, hi) * np.exp(-t * k)
def logam(fs, d, k): t = T(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * k * (1 + .35 * i)) for i, f in enumerate(fs)) / len(fs)
def angin(d, lo, hi, v=.35): t = T(d); return tepi(filt(noise(d), lo, hi) * (.65 + .35 * np.sin(2 * np.pi * v * t + 1)), .06, .12)
def gemuruh(d, hi=110): t = T(d); return tepi(filt(noise(d), 22, hi) * 3 * (.7 + .3 * np.sin(2 * np.pi * 3.1 * t)), .03, .3)
def tumpuk(*P):
    n = max(int(o * SR) + len(s) for s, o, _ in P); x = np.zeros(n)
    for s, o, g in P: i = int(o * SR); x[i:i + len(s)] += s * g
    return x
def ledakan(d=2.2): t = T(d); return np.tanh(tumpuk((denyut(38, d, 2.2, 2.2), 0, 1.5), (pecah(d, 30, 900, 2.8), 0, 1.6), (pecah(d, 900, 6500, 7), 0, .9), (pecah(d * .8, 200, 2500, 3), .12, .5)))
def suara(f0, f1, d, br=.25): t = T(d); f = f0 + (f1 - f0) * t / d; ph = np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 6 * t))) / SR; g = (np.mod(ph, 1) < .35) * 1.0 - .35; return tepi(filt(g + noise(d) * br, 350, 2600), .04, .10)
def retih(d, n, lo, hi, k=60, naik=0): # n butir kecil acak: kerikil, tepuk, percik
    x = np.zeros(len(T(d)) + SR); r = np.random.default_rng(n + int(lo))
    for q in np.sort(r.random(n)) ** (1 + naik): e = .04 + .05 * r.random(); put(x, pecah(e, lo * (.7 + .6 * r.random()), hi, k), q * d, .4 + .6 * r.random())
    return x[:len(T(d)) + SR // 5]
def ramai(d, n, lo, hi): # banyak suara berseru
    x = np.zeros(len(T(d))); r = np.random.default_rng(n)
    for i in range(n): f = lo + (hi - lo) * r.random(); q = .3 + .5 * r.random(); put(x, suara(f * .9, f * 1.18, q, .3), r.random() * max(.05, d - q) * .7, .5 + .5 * r.random())
    return tepi(x, .06, .25)
def tetesan(d, i): # satu tetes air ke genangan
    x = np.zeros(len(T(d))); t = T(.09); put(x, np.sin(2 * np.pi * np.cumsum(900 + 260 * (i % 3) + 900 * np.exp(-t * 60)) / SR) * np.exp(-t * 45), .08 + i * .27 + .09 * (i % 4), .5 + .5 * (i % 2)); return x
def gelembung(d, n, lo=260, hi=900): # gelembung naik: nada pendek yang meluncur ke atas
    x = np.zeros(len(T(d)) + SR); r = np.random.default_rng(n * 7 + 1)
    for q in np.sort(r.random(n)): e = .05 + .07 * r.random(); t = T(e); f = lo + (hi - lo) * r.random(); put(x, np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / e)) / SR) * np.sin(np.pi * t / e) ** .7, q * d, .3 + .7 * r.random())
    return x[:len(T(d))]
def tetesB(f=1150): t = T(.16); return np.sin(2 * np.pi * np.cumsum(f * (.55 + .75 * np.minimum(1, t / .05))) / SR) * np.exp(-t * 26)
def kaca(f, d=.7, k=7): return logam([f, f * 2.32, f * 4.25, f * 6.63], d, k)
def ombakS(d, per=3.4): t = T(d); return tepi(filt(noise(d), 180, 2400) * (.28 + .72 * np.sin(np.pi * ((t / per) % 1)) ** 3), .1, .2)
def kilauan(d, ms): return tumpuk(*[(tepi(kaca(mid(m), .9, 4), .004, .2), i * d / len(ms), .9 - .04 * i) for i, m in enumerate(ms)])
def orang(d, n, lo, hi, sd=3): # gumam banyak orang: vokal pendek acak
    x = np.zeros(len(T(d)) + SR); r = np.random.default_rng(sd)
    for q in np.sort(r.random(n)): e = .10 + .16 * r.random(); f = lo + (hi - lo) * r.random(); put(x, suara(f, f * (.86 + .3 * r.random()), e, .3), q * d, .25 + .5 * r.random())
    return tepi(filt(x[:len(T(d))], 160, 2600), .1, .2)
def hahaha(d, f, sd): # satu orang tertawa: suku "ha" berulang yang menurun
    x = np.zeros(len(T(d)) + SR); r = np.random.default_rng(sd); q = .04 * sd % .3; k = 0
    while q < d - .15: g = f * (1.18 - .30 * (k % 6) / 6); put(x, tumpuk((suara(g * 1.1, g * .86, .12, .3), 0, 1), (tepi(filt(noise(.09), 700, 3600), .01, .05), 0, .35)), q, .9 - .06 * (k % 6)); q += .15 + .03 * r.random() + (.22 if k % 6 == 5 else 0); k += 1
    return x[:len(T(d))]
def kicau(d): # burung taman jarang-jarang
    x = np.zeros(len(T(d)) + SR); r = np.random.default_rng(int(d * 100))
    for q in np.arange(.2, d, .9):
        for m in range(1 + int(r.random() * 3)): t = T(.09); f = 2700 + 1500 * r.random(); put(x, np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * t / .09))) / SR) * np.sin(np.pi * t / .09), q + .5 * r.random() + m * .12, .22)
    return x[:len(T(d))]
P = {
 "angin_tinggi": lambda d: angin(d, 150, 900, .30) + angin(d, 700, 1900, .45) * .28, "taman": lambda d: angin(d, 140, 600, .2) * .45 + kicau(d) * .5, "burung": lambda d: angin(d, 140, 600, .2) * .4 + kicau(d) * .7, "kantor": lambda d: angin(d, 90, 320, .15) * .4 + tepi((np.mod(T(d), 1.0) < .010) * filt(noise(d), 1800, 5200), .01, .05) * .5, "kamar": lambda d: angin(d, 80, 260, .15) * .5, "sungai": lambda d: tepi(filt(noise(d), 260, 2100) * (.42 + .14 * np.sin(2 * np.pi * .6 * T(d))), .1, .2) + kicau(d) * .25, "debu": lambda d: angin(d, 90, 520, .4) * .8 + retih(d, int(14 * d) + 2, 500, 3200, 90)[:len(T(d))] * .35, "hujan": lambda d: tepi(filt(noise(d), 700, 7800) * .7 + retih(d, int(70 * d), 900, 4200, 90)[:len(T(d))] * .7 + angin(d, 90, 500, .5) * .5, .10, .3), "ramai": lambda d: orang(d, int(16 * d) + 4, 110, 290) * .8 + angin(d, 140, 600, .2) * .3, "malam": lambda d: angin(d, 100, 420, .15) * .45 + tepi(np.sin(2 * np.pi * 4300 * T(d)) * (np.sin(2 * np.pi * 14 * T(d)) > .4) * (np.sin(2 * np.pi * .7 * T(d)) > 0) * .035, .1, .2), "studio": lambda d: angin(d, 70, 260, .1) * .4 + .06 * np.sin(2 * np.pi * 100 * T(d)),
 "sambar": lambda d: tumpuk((des(.18, 500, 3800, 1.6), 0, 1), (denyut(170, .12, 30), .02, .9), (pecah(.05, 500, 3200, 70), .02, .6)), "tali_dengung": lambda d: tumpuk((logam([196, 392, 589], max(d, .7), 5), 0, .5), (angin(max(d, .7), 300, 1500, .5), 0, .35)), "desir": lambda d: des(max(d, .4), 160, 1500, 1.6) * 1.2, "whip": lambda d: des(.4, 260, 2600, 2.4) * 1.3, "cap": lambda d: tumpuk((denyut(92, .22, 17, 1.0), 0, 1.3), (pecah(.07, 260, 3000, 55), 0, 1), (denyut(240, .08, 40), .004, .5)), "blitz": lambda d: tumpuk((pecah(.03, 1800, 9000, 120), 0, 1), (des(.35, 2500, 7500, .7), .01, .45)),
 "tarik_busur": lambda d: tepi((np.mod(T(max(d, .5)) * (18 + 26 * T(max(d, .5))), 1) < .12) * filt(noise(max(d, .5)), 500, 2600) * 1.1 + suara(90, 150, max(d, .5), .2) * .18, .03, .04), "lepas": lambda d: tumpuk((logam([147, 294, 441, 588], .35, 12), 0, 1), (pecah(.05, 700, 6000, 70), 0, .9), (des(.26, 900, 5200, 1.2), .01, .8)), "tancap": lambda d: tumpuk((denyut(130, .18, 22, .8), 0, 1.2), (pecah(.06, 300, 3600, 60), 0, 1), (logam([88, 176], .5, 9), .01, .35)), "langkah_rumput": lambda d: tumpuk((des(.12, 300, 2400, 1), 0, .9), (denyut(95, .09, 34), 0, .6)), "langkah_kerikil": lambda d: tumpuk((retih(.12, 9, 900, 5200, 110), 0, .9), (denyut(100, .09, 34), 0, .6)), "langkah_besi": lambda d: tumpuk((logam([310, 742, 1190], .22, 20), 0, .75), (denyut(120, .11, 28), 0, 1)),
 "derit": lambda d: tepi(suara(210, 330, max(d, .8), .5) * .5 + suara(480, 390, max(d, .8), .6) * .25 + retih(max(d, .8), 9, 400, 2600, 40)[:len(T(max(d, .8)))] * .8, .06, .1), "patah": lambda d: np.tanh(tumpuk((pecah(.25, 200, 5200, 14), 0, 1.6), (logam([98, 233, 410, 690], .9, 5), 0, 1), (denyut(52, .5, 7, 1.0), 0, 1.2))), "ambruk": lambda d: np.tanh(tumpuk((gemuruh(max(d, 1.6), 190) * np.exp(-T(max(d, 1.6)) * 1.3), 0, 1.8), (denyut(38, 1.0, 4, 1.4), 0, 1.4), (tepi(filt(noise(1.2), 260, 4200) * np.exp(-T(1.2) * 3), .02, .3), .03, 1.1), (logam([120, 287, 512], 1.2, 4), .05, .5))), "keling": lambda d: tumpuk((kaca(1900, .3, 16), 0, .7), (denyut(210, .09, 36), 0, .9)), "kilau": lambda d: kilauan(max(d, .8), [62, 66, 69, 74, 78, 81]) * .8, "sentuh_besi": lambda d: tumpuk((logam([98, 196, 294, 441], 1.1, 3.4), 0, .9), (denyut(150, .10, 32), 0, .7)), "rambat": lambda d: tumpuk((kilauan(max(d, 1), [50, 57, 62, 66, 69, 74, 78, 81]), 0, .8), (des(max(d, 1), 180, 1600, 1.2), 0, .4)),
 "sorak": lambda d: tumpuk((orang(max(d, .9), 26, 240, 520, 9), 0, 1.1), (retih(max(d, .9), 34, 900, 4200, 60), .02, .7)), "cincin": lambda d: tumpuk((kaca(2350, 1.1, 4), 0, 1), (kaca(3140, .8, 6), .03, .5)), "huruf": lambda d: tumpuk((pecah(.04, 500, 3600, 75), 0, 1), (denyut(310, .08, 40), 0, 1)), "kertas": lambda d: tumpuk((des(.22, 900, 6200, 1), 0, 1), (tepi(filt(noise(max(d, .7)), 1200, 5200) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 9 * T(max(d, .7))))) * np.linspace(.6, .1, len(T(max(d, .7)))), .02, .2), .15, .5)), "usap_besi": lambda d: tepi(filt(noise(max(d, .6)), 500, 3000) * .6 + .12 * np.sin(2 * np.pi * 220 * T(max(d, .6))), .1, .15), "lap": lambda d: tumpuk((des(.2, 700, 3400, .8), 0, 1), (des(.18, 600, 2800, .8), .2, .8)), "kelip": lambda d: kilauan(max(d, 1.2), [81, 86, 90, 93, 86, 98, 93, 90]) * .7, "lampu_studio": lambda d: tumpuk((denyut(70, .3, 12, .8), 0, 1.1), (pecah(.05, 600, 4200, 70), 0, .9), (logam([420, 980], .4, 10), .01, .3)),
 "tawa": lambda d: tumpuk(*[(hahaha(max(d, 1.2), f, k + 1), .05 * k, .7) for k, f in enumerate([165, 215, 290, 345, 190])]), "palu": lambda d: tumpuk((logam([1240, 2710, 4300], .20, 22), 0, .8), (denyut(190, .12, 28), 0, 1.2), (pecah(.04, 500, 4200, 80), 0, .9)), "spanduk": lambda d: tumpuk((des(.35, 200, 2200, 1), 0, 1), (denyut(90, .2, 18), .26, .8), (pecah(.08, 300, 2600, 45), .26, .7)),
}
sfx, ruang = np.zeros(N), np.zeros(N); jumlah = {"kontak": 0, "gerak": 0, "ruang": 0}
for b in D["bunyi"]:
    if not b.get("sebab") or b.get("jenis") not in jumlah: sys.exit(f"DITOLAK: efek '{b['n']}' di frame {b['f']} tidak punya penyebab di gambar")
    if b["n"] not in P: sys.exit(f"DITOLAK: bunyi '{b['n']}' belum dibuat")
    rng = np.random.default_rng(zlib.crc32(f"{b['n']}{b['f']}".encode())); d = (b.get("dur") or 24) / 30; s = P[b["n"]](d); s = s / max(1e-9, np.abs(s).max()); jumlah[b["jenis"]] += 1
    if b["jenis"] == "ruang": put(ruang, s / max(1e-9, np.sqrt((s ** 2).mean())), b["f"] / 30, b["g"])
    else: put(sfx, s, b["f"] / 30, b["g"])   # sampel pertama tepat di frame sentuh
sfx = gema(sfx, .8, .16); music = gema(music, 1.4, .22)
def save(p, x, puncak=.9):
    x = x / max(1e-9, np.abs(x).max()) * puncak
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
save("music.wav", music); save("sfx.wav", sfx); save("ruang.wav", ruang); print(f"music.wav, sfx.wav, ruang.wav siap: {DUR:.2f} detik, {jumlah}")
