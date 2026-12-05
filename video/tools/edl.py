"""Cut the voiceover: keep ranges, tighten pauses, remap word timings."""
import json, sys, subprocess, numpy as np
SR = 48000
pcm, tjson, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
a = np.fromfile(pcm, dtype=np.int16).astype(np.float32) / 32768  # mono 48k
hop = SR // 100
n = len(a) // hop
db = 20*np.log10(np.sqrt((a[:n*hop].reshape(n, hop)**2).mean(1)) + 1e-9)
thr = np.percentile(db, 10) + 8

def snap(t, win=0.08):
    i0, i1 = max(0, int((t-win)*100)), min(n, int((t+win)*100))
    return (i0 + int(np.argmin(db[i0:i1]))) / 100

# (source start, source end, label) -- order = output order
KEEP = [
    (7.05, 10.82, "hook"),       # Korang tahu tak Finland 3-4 tahun lepas tak sama macam sekarang
    (0.62, 7.10, "intro"),       # Assalamualaikum ... tahun-tahun sebelumnya
    (12.85, 28.47, "p1"),        # Salji ... berubah   (skips "Sebab apa? Jom aku share")
    (28.47, 40.50, "p2"),        # Yang kedua ... alam yang hijau  (skips "Dia bukan macam tu")
    (41.95, 53.62, "p3"),        # Yang ketiga ... Christmas
    (53.62, 55.62, "p4a"),       # Yang keempat ...
    (56.70, 66.60, "p4b"),       # Pada musim ... berkembang  (skips "Hari ni menarik")
    (67.30, 82.62, "p5"),        # Yang kelima ... Finland ni
    (82.62, 104.25, "outro"),    # Jadi persoalannya ... Assalamualaikum
]
MIN_PAUSE, KEEP_PAUSE = 0.16, 0.09
pieces = []   # (src_s, src_e, label)
for s, e, lab in KEEP:
    s, e = snap(s), snap(e)
    i, j = int(s*100), int(e*100)
    low = db[i:j] < thr
    cur = s; k = 0
    while k < len(low):
        if low[k]:
            m = k
            while m < len(low) and low[m]: m += 1
            ps, pe = s + k/100, s + m/100
            if pe - ps >= MIN_PAUSE and k > 0 and m < len(low):
                half = KEEP_PAUSE/2
                pieces.append((cur, ps + half, lab)); cur = pe - half
            k = m
        else: k += 1
    pieces.append((cur, e, lab))

# build output map
out, t = [], 0.0
for s, e, lab in pieces:
    out.append({"src_s": round(s, 3), "src_e": round(e, 3), "out_s": round(t, 3), "label": lab}); t += e - s
total = t
def remap(x):
    for p in out:
        if p["src_s"] - 0.02 <= x <= p["src_e"] + 0.02:
            return p["out_s"] + min(max(x - p["src_s"], 0), p["src_e"] - p["src_s"])
    return None

d = json.load(open(tjson))
words = []
for seg in d["segments"]:
    for w in seg["words"]:
        # keep word if its midpoint is inside a kept piece
        mid = (w["s"] + w["e"]) / 2
        hit = [p for p in out if p["src_s"] <= mid <= p["src_e"]]
        if not hit: continue
        # order of output matters (hook reuses nothing twice) -- place by midpoint piece
        p = hit[0]
        os_ = p["out_s"] + max(w["s"] - p["src_s"], 0)
        oe = p["out_s"] + min(w["e"] - p["src_s"], p["src_e"] - p["src_s"])
        words.append({"w": w["w"].strip(), "s": round(os_, 3), "e": round(max(oe, os_ + 0.08), 3), "label": p["label"]})
words.sort(key=lambda w: w["s"])

# render cut audio with 8ms fades at each joint
src = sys.argv[4]
fl, labels = [], []
for i, p in enumerate(out):
    dur = p["src_e"] - p["src_s"]
    fl.append(f"[0:a]atrim={p['src_s']}:{p['src_e']},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(dur-0.008,0)}:d=0.008[a{i}]")
    labels.append(f"[a{i}]")
fl.append("".join(labels) + f"concat=n={len(out)}:v=0:a=1[cut]")
open(f"{outdir}/cut.filter", "w").write(";\n".join(fl))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex_script", f"{outdir}/cut.filter",
                "-map", "[cut]", "-ac", "1", "-ar", "48000", f"{outdir}/vo_cut.wav"], check=True)
json.dump({"total": round(total, 3), "pieces": out, "words": words}, open(f"{outdir}/edl.json", "w"), indent=1)
src_total = sum(e - s for s, e, _ in KEEP)
print(f"pieces={len(out)} kept_src={src_total:.2f}s -> output={total:.2f}s (pauses removed {src_total-total:.2f}s)")
for lab in dict.fromkeys(p['label'] for p in out):
    ps = [p for p in out if p['label'] == lab]
    print(f"  {lab:6s} starts {ps[0]['out_s']:6.2f}")
