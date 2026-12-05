"""Generate index.html (HyperFrames composition) for the Finland 2026 reel.

Inputs: assets/words.json (word timings on the final cut audio).
Output: index.html. Run: python3 tools/build.py [--preview]
"""
import json, html, math, random, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
VO_DUR = 87.72
END = 88.5          # composition length (VO + tail)
words = json.load(open(os.path.join(ROOT, "assets/words.json")))

# ---------------------------------------------------------------- grades
GRADE = {
    # sunny city: tame blown sky, lift face (lighting), teal shadows / warm highlights
    "hel": {"adjust": {"exposure": 0.04, "contrast": 0.2, "highlights": -0.55, "shadows": 0.5,
                       "whites": -0.08, "blacks": -0.14, "temperature": 0.06, "tint": -0.02,
                       "vibrance": 0.25, "saturation": -0.08},
            "wheels": {"shadows": {"hue": 200, "amount": 0.16}, "highlights": {"hue": 35, "amount": 0.12}},
            "details": {"vignette": 0.3, "grain": 0.1}},
    # snow: clean bright whites, cool but not grey
    "lap": {"adjust": {"exposure": 0.12, "contrast": 0.16, "highlights": -0.2, "shadows": 0.15,
                       "whites": 0.18, "blacks": -0.12, "temperature": -0.06, "vibrance": 0.18},
            "wheels": {"shadows": {"hue": 215, "amount": 0.14}},
            "details": {"vignette": 0.26, "grain": 0.1}},
    # night look for the aurora scene
    "night": {"adjust": {"exposure": -1.25, "contrast": 0.25, "highlights": -0.4, "shadows": -0.1,
                         "blacks": -0.2, "temperature": -0.55, "tint": 0.05, "saturation": -0.3},
              "details": {"vignette": 0.5, "grain": 0.14}},
    # real aurora: deepen the sky, richer greens, keep stars clean
    "aurora": {"adjust": {"exposure": 0.22, "contrast": 0.22, "highlights": -0.1, "shadows": -0.05,
                          "blacks": -0.18, "temperature": -0.12, "vibrance": 0.35, "saturation": 0.08},
               "details": {"vignette": 0.35, "grain": 0.12}},
    # indoor / terminals: warm, contrasty
    "indoor": {"adjust": {"exposure": 0.02, "contrast": 0.16, "highlights": -0.3, "shadows": 0.2,
                          "blacks": -0.1, "temperature": 0.1, "vibrance": 0.15},
               "details": {"vignette": 0.3, "grain": 0.1}},
    # dimmed background for graphic-heavy scenes
    "dim": {"adjust": {"exposure": -0.4, "contrast": 0.1, "highlights": -0.5, "temperature": -0.2,
                       "saturation": -0.35}, "details": {"vignette": 0.45, "grain": 0.1}},
}

els = []        # html strings
tl = []         # gsap lines
uid = [0]
def nid(p):
    uid[0] += 1; return f"{p}{uid[0]}"
def esc(s): return html.escape(s, quote=True)

# ---------------------------------------------------------------- footage
def shot(src, start, end, mstart, grade, move="push", z=1):
    """Place a footage clip. src: 'hel' (portrait) or 'lap' (landscape, panned)."""
    i = nid("v"); d = round(end - start, 3)
    g = esc(json.dumps(GRADE[grade]))
    landscape = src in ("lap", "hk2", "hk3")
    file = {"hel": "assets/helsinki_slow.mp4", "lap": "assets/lapland_husky.mp4"}.get(src, f"assets/broll/{src}.mp4")
    if not landscape:
        style = f"left:0;top:0;width:{W}px;height:{H}px;object-fit:cover;"
    else:
        vw = round(H * 1920 / 1080)  # 3413
        style = f"left:{(W - vw)//2}px;top:0;width:{vw}px;height:{H}px;object-fit:cover;"
    els.append(f'<video id="{i}" class="clip media" data-start="{start}" data-duration="{d}" '
               f'data-media-start="{mstart}" src="{file}" muted playsinline data-color-grading="{g}" '
               f'style="{style}z-index:{z}"></video>')
    if landscape:
        dx = {"left": (900, -900), "right": (-900, 900), "push": (300, -300), "hold": (0, 0)}[move]
        tl.append(f'tl.fromTo("#{i}",{{x:{dx[0]},scale:1.08}},{{x:{dx[1]},scale:1.0,duration:{d},ease:"none"}},{start});')
    else:
        s0, s1 = (1.12, 1.0) if move == "pull" else (1.0, 1.1)
        tl.append(f'tl.fromTo("#{i}",{{scale:{s0}}},{{scale:{s1},duration:{d},ease:"none"}},{start});')
    return i

def flash(t, dur=0.35, color="#fff", peak=0.85):
    i = nid("fl")
    els.append(f'<div id="{i}" class="clip fx" data-start="{t-0.05}" data-duration="{dur+0.1}" '
               f'style="background:{color};opacity:0;z-index:40"></div>')
    tl.append(f'tl.fromTo("#{i}",{{opacity:{peak}}},{{opacity:0,duration:{dur},ease:"power2.out"}},{t});')

def leak(t, dur=1.2):
    """warm light-leak sweep across the frame"""
    i = nid("lk")
    els.append(f'<div id="{i}" class="clip leak" data-start="{t}" data-duration="{dur}" style="z-index:39"></div>')
    tl.append(f'tl.fromTo("#{i}",{{opacity:0,x:-700}},{{opacity:0.9,x:0,duration:{dur*0.45},ease:"sine.out"}},{t});')
    tl.append(f'tl.to("#{i}",{{opacity:0,x:600,duration:{dur*0.55},ease:"sine.in"}},{t+dur*0.45});')

# ---------------------------------------------------------------- sound
def sfx(name, t, vol=0.6):
    i = nid("s")
    dur = {"whoosh": 0.9, "swipe": 0.35, "impact": 1.8, "pop": 0.16, "ding": 1.6, "riser": 1.6,
           "shimmer": 2.6, "tick": 0.05}[name]
    els.append(f'<audio id="{i}" data-start="{round(t,3)}" data-duration="{dur}" src="assets/sfx/{name}.wav" data-volume="{vol}"></audio>')

# ---------------------------------------------------------------- text blocks
def header(num, title, start, end, accent="#FFC94A"):
    """Section title: lands big + floats, then docks to the top as a chip."""
    i = nid("hd"); d = round(end - start, 3)
    els.append(f'''<div id="{i}" class="clip header" data-start="{start}" data-duration="{d}" style="z-index:30">
  <div class="hd-float"><div class="hd-num" style="color:{accent}">{num}</div>
  <div class="hd-title">{title}</div></div></div>''')
    tl.append(f'tl.fromTo("#{i} .hd-num",{{y:80,opacity:0,scale:1.6}},{{y:0,opacity:1,scale:1,duration:0.55,ease:"back.out(2)"}},{start});')
    tl.append(f'tl.fromTo("#{i} .hd-title",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"power3.out"}},{start+0.12});')
    # floating: gentle bob for the whole stay
    bobs = int((d - 0.6) / 1.6)
    if bobs > 0:
        tl.append(f'tl.to("#{i} .hd-float",{{y:-18,rotation:-0.6,duration:1.6,ease:"sine.inOut",yoyo:true,repeat:{bobs-1}}},{start+0.6});')
    # dock upward after 3s
    tl.append(f'tl.to("#{i}",{{y:-250,scale:0.62,duration:0.6,ease:"power3.inOut"}},{start+3.0});')
    tl.append(f'tl.to("#{i}",{{opacity:0,duration:0.25}},{end-0.25});')
    sfx("impact", start, 0.45); sfx("whoosh", start - 0.35, 0.35)

def chip(text, start, end, top, cls="chip", sound="pop"):
    i = nid("c"); d = round(end - start, 3)
    els.append(f'<div id="{i}" class="clip {cls}" data-start="{start}" data-duration="{d}" style="top:{top}px;z-index:31"><span>{text}</span></div>')
    tl.append(f'tl.fromTo("#{i} span",{{scale:0.3,opacity:0,y:30}},{{scale:1,opacity:1,y:0,duration:0.45,ease:"back.out(2.4)"}},{start});')
    bobs = int((d - 0.8) / 1.4)
    if bobs > 0:
        tl.append(f'tl.to("#{i} span",{{y:-12,duration:1.4,ease:"sine.inOut",yoyo:true,repeat:{bobs-1}}},{start+0.5});')
    tl.append(f'tl.to("#{i} span",{{opacity:0,scale:0.9,duration:0.25}},{end-0.25});')
    if sound: sfx(sound, start, 0.5)
    return i

def pin(place, sub, start, end, top=980):
    i = nid("pin"); d = round(end - start, 3)
    els.append(f'''<div id="{i}" class="clip pin" data-start="{start}" data-duration="{d}" style="top:{top}px;z-index:31">
  <div class="pin-dot"><div class="pin-ring"></div></div><div class="pin-label"><b>{place}</b><small>{sub}</small></div></div>''')
    tl.append(f'tl.fromTo("#{i} .pin-dot",{{scale:0}},{{scale:1,duration:0.4,ease:"back.out(3)"}},{start});')
    tl.append(f'tl.fromTo("#{i} .pin-ring",{{scale:0.4,opacity:0.9}},{{scale:2.6,opacity:0,duration:1.2,ease:"power2.out",repeat:{max(int(d/1.2)-1,0)}}},{start+0.2});')
    tl.append(f'tl.fromTo("#{i} .pin-label",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"power3.out"}},{start+0.15});')
    tl.append(f'tl.to("#{i}",{{opacity:0,duration:0.3}},{end-0.3});')
    sfx("ding", start, 0.35)

# ---------------------------------------------------------------- particles
rnd = random.Random(2026)
def snow(start, end, n=70):
    i = nid("sn"); d = round(end - start, 3)
    flakes = []
    for k in range(n):
        x = rnd.uniform(0, W); sz = rnd.uniform(4, 14); dl = rnd.uniform(0, 4)
        flakes.append((x, sz, dl, rnd.uniform(5, 9), rnd.uniform(-80, 80)))
    inner = "".join(f'<i style="left:{x:.0f}px;width:{s:.1f}px;height:{s:.1f}px;opacity:{0.35+s/28:.2f}"></i>' for x, s, *_ in flakes)
    els.append(f'<div id="{i}" class="clip snow" data-start="{start}" data-duration="{d}" style="z-index:20">{inner}</div>')
    for k, (x, s, dl, sp, drift) in enumerate(flakes):
        reps = max(int((d + dl) / sp), 1)
        tl.append(f'tl.fromTo("#{i} i:nth-child({k+1})",{{y:-60,x:0}},{{y:{H+60},x:{drift:.0f},duration:{sp:.2f},ease:"none",repeat:{reps}}},{start - dl:.2f});')

def stars(start, end, n=60):
    i = nid("st"); d = round(end - start, 3)
    inner = ""
    for k in range(n):
        x, y, s = rnd.uniform(0, W), rnd.uniform(0, H*0.55), rnd.uniform(2, 5)
        inner += f'<i style="left:{x:.0f}px;top:{y:.0f}px;width:{s:.1f}px;height:{s:.1f}px"></i>'
        tw = rnd.uniform(0.8, 2.2)
        tl.append(f'tl.fromTo("#{i} i:nth-child({k+1})",{{opacity:0.2}},{{opacity:1,duration:{tw:.2f},ease:"sine.inOut",yoyo:true,repeat:{int(d/tw)}}},{start+rnd.uniform(0,1):.2f});')
    els.append(f'<div id="{i}" class="clip stars" data-start="{start}" data-duration="{d}" style="z-index:5">{inner}</div>')

def aurora(start, end):
    i = nid("au"); d = round(end - start, 3)
    bands = [("#3dffb0", 120, 260, -8), ("#29d3ff", 330, 360, 6), ("#b26bff", 520, 300, -4), ("#5cffc8", 220, 520, 10)]
    inner = "".join(f'<b style="top:{t}px;height:{h}px;background:radial-gradient(ellipse at center,{c} 0%,transparent 70%);transform:rotate({r}deg)"></b>' for c, t, h, r in bands)
    els.append(f'<div id="{i}" class="clip aurora" data-start="{start}" data-duration="{d}" style="z-index:6">{inner}</div>')
    tl.append(f'tl.fromTo("#{i}",{{opacity:0}},{{opacity:1,duration:1.4,ease:"sine.out"}},{start});')
    for k in range(len(bands)):
        p = 3.2 + k*0.9
        tl.append(f'tl.fromTo("#{i} b:nth-child({k+1})",{{x:{-120 if k%2 else 120},scaleY:0.8,opacity:0.55}},{{x:{120 if k%2 else -120},scaleY:1.25,opacity:0.95,duration:{p:.1f},ease:"sine.inOut",yoyo:true,repeat:{int(d/p)}}},{start});')
    tl.append(f'tl.to("#{i}",{{opacity:0,duration:0.4}},{end-0.4});')

def overlay(start, end, css, z=8):
    i = nid("ov")
    els.append(f'<div id="{i}" class="clip" data-start="{start}" data-duration="{round(end-start,3)}" style="{css};z-index:{z}"></div>')
    return i

# ================================================================= TIMELINE (v2: anchored to spoken words)
def _norm(s): return s.lower().strip(",.?!")
def at(word, n=1):
    """start time of the n-th occurrence of a spoken word (prefix match)"""
    k = 0
    for w in words:
        if _norm(w["w"]) == word:
            k += 1
            if k == n: return round(w["s"], 3)
    raise KeyError(f"{word}#{n}")
def prev_word(word, n=1):
    k = 0
    for i, w in enumerate(words):
        if _norm(w["w"]) == word:
            k += 1
            if k == n: return round(words[i-1]["s"], 3)
def seq(cuts, end, z=1):
    """cuts: list of (start, clip, media_start, grade, move); each runs to the next start"""
    ids = []
    for k, (s, clip, ms, g, mv) in enumerate(cuts):
        e = cuts[k+1][0] if k + 1 < len(cuts) else end
        ids.append(shot(clip, s, round(e + 0.02, 3), ms, g, mv, z))
    return ids

S_INTRO = at("assalamualaikum", 1)
S1 = at("salji", 1)
S2 = prev_word("kedua")
S3 = prev_word("ketiga")
S4 = prev_word("keempat")
S5 = prev_word("kelima")
S6 = at("jadi", 3)
S_END = at("assalamualaikum", 2)

# --- HOOK: rapid montage of the best moments
hook_clips = [("au1", 3.0, "aurora"), ("santa", 1.0, "lap"), ("rd1", 2.0, "lap"),
              ("lap", 8.2, "lap"), ("cath", 1.0, "hel"), ("au2", 1.5, "aurora")]
step = S_INTRO / len(hook_clips)
seq([(round(k*step, 3), c, ms, g, "push" if c != "lap" else "right") for k, (c, ms, g) in enumerate(hook_clips)], S_INTRO)
flash(0.0, 0.5)
for k in range(1, len(hook_clips)): flash(round(k*step, 3), 0.18, peak=0.5); sfx("swipe", k*step - 0.05, 0.35)
sfx("impact", 0.02, 0.7); sfx("riser", S_INTRO - 1.6, 0.4)
els.append(f'''<div id="hook" class="clip hook" data-start="0" data-duration="{S_INTRO}" style="z-index:30">
 <div class="hk-float"><div class="hk-a">FINLAND</div><div class="hk-b">2026</div>
 <div class="hk-c"><span>TAK SAMA</span> MACAM DULU</div></div></div>''')
tl.append('tl.fromTo("#hook .hk-a",{scale:2.4,opacity:0,filter:"blur(18px)"},{scale:1,opacity:1,filter:"blur(0px)",duration:0.45,ease:"expo.out"},0.02);')
tl.append('tl.fromTo("#hook .hk-b",{y:120,opacity:0},{y:0,opacity:1,duration:0.5,ease:"back.out(2)"},0.32);')
tl.append(f'tl.fromTo("#hook .hk-c",{{scaleX:0,opacity:0}},{{scaleX:1,opacity:1,duration:0.45,ease:"expo.out"}},{at("tak",2)});')
tl.append('tl.to("#hook .hk-float",{y:-16,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:1},0.5);')
tl.append(f'tl.to("#hook",{{scale:1.25,opacity:0,filter:"blur(12px)",duration:0.3,ease:"power2.in"}},{S_INTRO-0.28});')

# --- INTRO
seq([(S_INTRO, "hel", 0.5, "hel", "push"), (at("finland", 2), "pl1", 3.5, "hel", "push"),
     (at("tahun-tahun"), "sn3", 0.5, "lap", "push")], S1)
flash(S_INTRO, 0.4); leak(S_INTRO + 0.06, 1.4); sfx("swipe", at("finland", 2) - 0.05, 0.35)
sfx("impact", S_INTRO, 0.55); sfx("shimmer", S_INTRO + 0.16, 0.3)
els.append(f'''<div id="title" class="clip titlecard" data-start="{S_INTRO+0.26}" data-duration="{round(S1-S_INTRO-0.2,3)}" style="z-index:30">
 <div class="tc-float"><div class="tc-kicker">PERBEZAAN</div><div class="tc-big"><em>5</em> PERKARA</div>
 <div class="tc-sub">FINLAND <b>2026</b> vs DULU</div><div class="tc-line"></div></div></div>''')
t0 = S_INTRO + 0.26
tl.append(f'tl.fromTo("#title .tc-kicker",{{y:40,opacity:0,scaleX:1.4}},{{y:0,opacity:1,scaleX:1,duration:0.7,ease:"power3.out"}},{t0});')
tl.append(f'tl.fromTo("#title .tc-big",{{y:90,opacity:0,scale:0.8}},{{y:0,opacity:1,scale:1,duration:0.6,ease:"back.out(1.8)"}},{t0+0.15});')
tl.append(f'tl.fromTo("#title .tc-sub",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"power3.out"}},{t0+0.4});')
tl.append(f'tl.fromTo("#title .tc-line",{{scaleX:0}},{{scaleX:1,duration:0.8,ease:"expo.out"}},{t0+0.5});')
tl.append(f'tl.to("#title .tc-float",{{y:-22,rotation:0.8,duration:1.7,ease:"sine.inOut",yoyo:true,repeat:2}},{t0+0.7});')
tl.append(f'tl.to("#title",{{opacity:0,y:-60,duration:0.35,ease:"power2.in"}},{S1-0.5});')

# --- P1 SALJI
seq([(S1, "sn1", 1.0, "lap", "push"), (at("korang", 3), "street", 0.5, "hel", "push"),
     (at("confirm"), "sib", 0.5, "hel", "pull"), (at("sekarang", 2), "sn2", 1.0, "lap", "push"),
     (at("climate"), "hk3", 0.0, "lap", "left"), (at("terutamanya"), "lap", 0.0, "lap", "right"),
     (at("rovaniemi", 1), "rd4", 0.5, "lap", "push")], S2)
flash(S1, 0.35)
for w_, n_ in [("korang", 3), ("confirm", 1), ("sekarang", 2), ("climate", 1), ("terutamanya", 1), ("rovaniemi", 1)]:
    sfx("swipe", at(w_, n_) - 0.05, 0.3)
header("01", "SALJI TAK SAMA<br>MACAM DULU", S1, S2 - 0.1, "#9fe7ff")
snow(S1, at("korang", 3)); snow(at("sekarang", 2), S2)
chip("☀️ Bukan semua tempat <b>putih</b>", at("jangan"), at("sekarang", 2) - 0.1, 1000)
chip("🌡️ CLIMATE CHANGE", at("climate"), at("terutamanya") + 1.0, 1000, "chip warn")
pin("ROVANIEMI", "Lapland · Finland", at("rovaniemi", 1), S2 - 0.1)

# --- P2 NORTHERN LIGHTS (real aurora footage)
seq([(S2, "au4", 0.5, "aurora", "push"), (at("aurora", 1), "au1", 3.0, "aurora", "pull"),
     (at("cuma", 1), "au2", 1.5, "aurora", "push"), (at("aurora", 2), "au1", 17.0, "aurora", "push"),
     (at("dia", 1), "au3", 2.0, "aurora", "push"), (at("bayar"), "au1", 41.0, "aurora", "pull")], S3)
stars(S2, S3, 40)
flash(S2, 0.45, "#7affd0", 0.5)
sfx("shimmer", S2 + 0.1, 0.45); sfx("shimmer", at("aurora", 1), 0.3); sfx("shimmer", at("aurora", 2), 0.25)
for w_, n_ in [("cuma", 1), ("dia", 1), ("bayar", 1)]: sfx("swipe", at(w_, n_) - 0.05, 0.22)
header("02", "NORTHERN LIGHTS<br>MASIH ADA", S2, S3 - 0.1, "#5cffc8")
chip("✅ Aurora masih ada!", at("aurora", 1), at("cuma", 1) - 0.1, 1000, "chip ok")
chip("🌌 Fenomena <b>alam</b>", at("cuma", 1) + 0.3, at("dia", 1) - 0.05, 1000)
chip("💳 Bayar ≠ <b>dijamin</b> nampak", at("bayar") - 0.3, S3 - 0.15, 1000, "chip warn")

# --- P3 PELANCONG
seq([(S3, "cr1", 0.0, "lap", "push"), (at("ini", 1), "cr2", 0.0, "indoor", "push"),
     (at("finland", 4), "cr4", 1.0, "indoor", "push"), (at("rovaniemi", 2), "huts", 1.0, "lap", "push"),
     (at("rebutan"), "cr3", 0.5, "indoor", "push"), (at("especially", 2), "santa", 0.0, "lap", "pull")], S4)
flash(S3, 0.35)
for w_, n_ in [("ini", 1), ("finland", 4), ("rovaniemi", 2), ("rebutan", 1), ("especially", 2)]: sfx("swipe", at(w_, n_) - 0.05, 0.3)
header("03", "PELANCONG<br>SEMAKIN RAMAI", S3, S4 - 0.1, "#ffb36b")
icons = "".join('<i></i>' for _ in range(12))
c0 = at("ini", 1)
els.append(f'<div id="crowd" class="clip crowd" data-start="{c0}" data-duration="{round(at("finland",4)-c0+0.3,3)}" style="z-index:31"><div class="cr-label">CONCERN UTAMA</div><div class="cr-row">{icons}</div></div>')
tl.append(f'tl.fromTo("#crowd",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{c0});')
for k in range(12):
    t = c0 + 0.25 + k*0.07
    tl.append(f'tl.fromTo("#crowd i:nth-child({k+1})",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:"back.out(3)"}},{t:.2f});')
    sfx("tick", t, 0.3)
tl.append(f'tl.to("#crowd",{{opacity:0,duration:0.3}},{at("finland",4)});')
pin("ROVANIEMI", "Rebutan pelancong dunia", at("rovaniemi", 2), at("especially", 2) - 0.1)
chip("🎄 Paling sesak: <b>CHRISTMAS</b>", at("especially", 2) + 0.2, S4 - 0.1, 1000, "chip warn")

# --- P4 PENERBANGAN
seq([(S4, "ap", 0.5, "indoor", "push"), (at("musim", 1), "pl2", 0.5, "dim", "push"),
     (at("mengumumkan"), "pl3", 1.0, "dim", "push"), (at("berbanding", 2), "pl1", 4.5, "hel", "push"),
     (at("jadi", 1), "sn3", 1.0, "lap", "pull")], S5)
flash(S4, 0.35)
for w_, n_ in [("musim", 1), ("mengumumkan", 1), ("berbanding", 2), ("jadi", 1)]: sfx("swipe", at(w_, n_) - 0.05, 0.3)
header("04", "PILIHAN PENERBANGAN<br>SEMAKIN BANYAK", S4, S5 - 0.1, "#7fb8ff")
routes = [(-80, 1500), (60, 1180), (1140, 1240), (1000, 1560), (180, 1720), (900, 1780)]
dest = (560, 980)
paths = ""
for k, (x, y) in enumerate(routes):
    cx, cy = (x + dest[0]) / 2 + (-180 if x < 540 else 180), min(y, dest[1]) - 260
    paths += f'<path id="rt{k}" d="M{x},{y} Q{cx:.0f},{cy:.0f} {dest[0]},{dest[1]}" />'
m0, m1 = at("musim", 1), at("berbanding", 2)
els.append(f'''<div id="map" class="clip map" data-start="{m0}" data-duration="{round(m1-m0,3)}" style="z-index:12">
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><g class="routes">{paths}</g>
<circle cx="{dest[0]}" cy="{dest[1]}" r="16" class="hub"/><circle cx="{dest[0]}" cy="{dest[1]}" r="16" class="hub-ring"/></svg>
<div class="plane" id="plane">✈</div></div>''')
tl.append(f'tl.fromTo("#map",{{opacity:0}},{{opacity:1,duration:0.4}},{m0});')
for k in range(len(routes)):
    t = m0 + 0.2 + k*0.4
    tl.append(f'tl.fromTo("#rt{k}",{{strokeDashoffset:1400}},{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"}},{t:.2f});')
tl.append(f'tl.fromTo("#map .hub-ring",{{attr:{{r:16}},opacity:0.9}},{{attr:{{r:90}},opacity:0,duration:1.3,ease:"power2.out",repeat:{int((m1-m0)/1.3)}}},{m0+0.4});')
tl.append(f'tl.fromTo("#plane",{{x:{routes[1][0]},y:{routes[1][1]-40},rotation:-30,opacity:0}},{{x:{dest[0]-40},y:{dest[1]-70},rotation:20,opacity:1,duration:1.8,ease:"power1.inOut"}},{m0+0.3});')
tl.append(f'tl.to("#plane",{{x:{W+100},y:{dest[1]-400},rotation:-20,duration:1.4,ease:"power2.in"}},{m0+2.2});')
tl.append(f'tl.to("#map",{{opacity:0,duration:0.4}},{m1-0.4});')
chip("MUSIM <b>2026/27</b>", at("musim", 1) + 0.2, at("mengumumkan") - 0.1, 1240)
c1 = at("31")
els.append(f'<div id="count" class="clip counter" data-start="{c1-0.1}" data-duration="{round(m1-c1+0.1,3)}" style="z-index:31"><div class="ct-num"><span id="ctv">31</span></div><div class="ct-lab">LALUAN BARU</div></div>')
tl.append(f'tl.fromTo("#count",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"}},{c1-0.1});')
tl.append(f'tl.fromTo("#ctv",{{innerText:0}},{{innerText:31,duration:0.9,ease:"power2.out",snap:{{innerText:1}}}},{c1-0.05});')
tl.append(f'tl.to("#count",{{opacity:0,duration:0.3}},{m1-0.3});')
for k in range(8): sfx("tick", c1 - 0.05 + k*0.1, 0.3)
sfx("impact", c1 + 0.85, 0.3)
pin("LAPLAND", "Lebih mudah untuk sampai", at("lapland"), S5 - 0.1, 1040)

# --- P5 PENGALAMAN: each activity gets its own shot + floating tag
seq([(S5, "hk2", 0.0, "lap", "left"), (at("husky"), "lap", 3.0, "lap", "right"),
     (at("reindeer"), "rd1", 1.0, "lap", "push"), (at("snowmobile"), "hk2", 4.5, "lap", "right"),
     (at("glass"), "sn1", 3.0, "lap", "push"), (at("santa"), "santa", 1.2, "lap", "pull"),
     (at("tarikan"), "rd3", 2.0, "lap", "push"), (at("rugi"), "fi1", 0.5, "indoor", "push"),
     (at("perasaan"), "au4", 6.0, "aurora", "push")], S6)
flash(S5, 0.35)
items = [("🐺", "HUSKY SAFARI", "husky"), ("🦌", "REINDEER SLEDGE", "reindeer"), ("🛷", "SNOWMOBILE", "snowmobile"),
         ("✨", "GLASS IGLOO", "glass"), ("🎅", "SANTA CLAUS VILLAGE", "santa")]
for k, (e, t, w_) in enumerate(items):
    s = at(w_); nx = at(items[k+1][2]) if k + 1 < len(items) else at("tarikan")
    chip(f"{e} {t}", s, round(nx, 3), 980, "chip tag")
    sfx("swipe", s - 0.05, 0.3)
for w_, n_ in [("tarikan", 1), ("rugi", 1), ("perasaan", 1)]: sfx("swipe", at(w_, n_) - 0.05, 0.3)
header("05", "PENGALAMAN WINTER<br>TETAP LUAR BIASA", S5, S6 - 0.1, "#FFC94A")
chip("RUGI KALAU TAK PERGI!", at("rugi"), at("perasaan") + 0.6, 980, "chip big")
sfx("impact", at("rugi"), 0.4); sfx("shimmer", at("perasaan"), 0.3)

# --- OUTRO
seq([(S6, "park", 2.0, "hel", "push"), (at("jawapan"), "au2", 8.0, "aurora", "pull"),
     (at("cuma", 2), "rd2", 2.0, "lap", "push"), (at("rovaniemi", 3), "santa", 3.0, "lap", "push"),
     (at("bolehlah"), "rd2", 9.0, "lap", "push"), (at("sebelum"), "cr1", 3.0, "lap", "push"),
     (at("ramai", 3), "cr4", 5.0, "indoor", "push"), (at("sampai", 2), "cath", 1.5, "hel", "pull"),
     (S_END, "hel", 23.0, "hel", "pull")], END)
flash(S6, 0.4); leak(S6 + 0.02, 1.5)
for w_, n_ in [("jawapan", 1), ("cuma", 2), ("rovaniemi", 3), ("bolehlah", 1), ("sebelum", 1), ("ramai", 3), ("sampai", 2)]:
    sfx("swipe", at(w_, n_) - 0.05, 0.3)
sfx("riser", S6 - 1.3, 0.35)
q0, q1 = at("persoalannya"), at("cuma", 2)
els.append(f'''<div id="q" class="clip question" data-start="{q0}" data-duration="{round(q1-q0,3)}" style="z-index:30">
 <div class="q-float"><div class="q-a">BERBALOI LAGI KE?</div><div class="q-b">FINLAND <b>2026</b></div>
 <div id="stamp" class="stamp">MASIH BERBALOI ✓</div></div></div>''')
st = at("masih", 4)
tl.append(f'tl.fromTo("#q .q-a",{{y:80,opacity:0,rotation:-3}},{{y:0,opacity:1,rotation:0,duration:0.55,ease:"back.out(2)"}},{q0});')
tl.append(f'tl.fromTo("#q .q-b",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"power3.out"}},{q0+0.25});')
tl.append(f'tl.fromTo("#stamp",{{scale:3,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-6,duration:0.35,ease:"power4.in"}},{st});')
tl.append(f'tl.to("#q .q-float",{{y:-20,rotation:0.6,duration:1.6,ease:"sine.inOut",yoyo:true,repeat:2}},{q0+0.6});')
tl.append(f'tl.to("#q",{{opacity:0,y:-60,duration:0.3}},{q1-0.3});')
sfx("whoosh", q0 - 0.2, 0.35); sfx("impact", st + 0.32, 0.65)
chip("❄️ Rasai winter sebenar <b>sekarang</b>", at("bolehlah"), at("sebelum") - 0.05, 980)
chip("⚠️ Sebelum <b>FULLY BOOKED</b>", at("sebelum"), at("sampai", 2) - 0.05, 980, "chip warn")
chip("👥 Terlalu crowded", at("crowded"), S_END - 0.2, 1130, "chip", None)
els.append(f'''<div id="endc" class="clip endcard" data-start="{S_END-0.1}" data-duration="{round(END-S_END+0.1,3)}" style="z-index:35">
 <div class="ec-float"><div class="ec-a">Assalamualaikum</div><div class="ec-b">FOLLOW UNTUK TIPS FINLAND ❄️</div></div></div>''')
tl.append(f'tl.fromTo("#endc",{{opacity:0}},{{opacity:1,duration:0.4}},{S_END-0.1});')
tl.append(f'tl.fromTo("#endc .ec-a",{{y:50,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"power3.out"}},{S_END});')
tl.append(f'tl.fromTo("#endc .ec-b",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"power3.out"}},{S_END+0.3});')
tl.append(f'tl.to("#endc .ec-float",{{y:-14,duration:0.9,ease:"sine.inOut",yoyo:true,repeat:1}},{S_END+0.7});')
sfx("ding", S_END, 0.3)
fade = overlay(END - 0.75, END, "background:#000;opacity:0", 50)
tl.append(f'tl.to("#{fade}",{{opacity:1,duration:0.7,ease:"power1.in"}},{END-0.72});')

# ---------------------------------------------------------------- captions
groups, cur = [], []
for k, w in enumerate(words):
    if cur and (len(cur) >= 3 or w["s"] - cur[-1]["e"] > 0.28 or cur[-1]["w"][-1] in ",.?!"):
        groups.append(cur); cur = []
    cur.append(w)
if cur: groups.append(cur)
HIDE_CAPS = [(0, S_INTRO), (S_END - 0.15, 999)]   # hook already shouts the line on screen
for gi, g in enumerate(groups):
    s = g[0]["s"]
    e = groups[gi+1][0]["s"] if gi + 1 < len(groups) else g[-1]["e"] + 0.6
    e = min(e, g[-1]["e"] + 0.7)
    if s < S_END - 0.15: e = min(e, S_END - 0.15)
    if any(a <= s < b for a, b in HIDE_CAPS): continue
    i = nid("cap")
    spans = "".join(f'<span>{esc(w["w"].rstrip(",."))}</span>' for w in g)
    els.append(f'<div id="{i}" class="clip cap" data-start="{round(s,3)}" data-duration="{round(e-s,3)}" style="z-index:33"><p>{spans}</p></div>')
    tl.append(f'tl.fromTo("#{i} p",{{y:24,opacity:0,scale:0.92}},{{y:0,opacity:1,scale:1,duration:0.16,ease:"power2.out"}},{round(s,3)});')
    for k, w in enumerate(g):
        tl.append(f'tl.fromTo("#{i} span:nth-child({k+1})",{{color:"#ffffff",scale:1}},{{color:"#FFD54A",scale:1.08,duration:0.08}},{round(w["s"],3)});')
        if k + 1 < len(g):
            tl.append(f'tl.to("#{i} span:nth-child({k+1})",{{color:"#ffffff",scale:1,duration:0.1}},{round(g[k+1]["s"],3)});')

# ---------------------------------------------------------------- audio beds
els.append(f'<audio id="vo" data-start="0" data-duration="{VO_DUR}" src="assets/vo_podcast.wav" data-volume="1"></audio>')
els.append(f'<audio id="bed" data-start="0" data-duration="{END}" src="assets/pad_bed.m4a" data-volume="0.55" data-fade-in="1.5" data-fade-out="2"></audio>')

# ---------------------------------------------------------------- write
css = open(os.path.join(ROOT, "tools/style.css")).read()
doc = f'''<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;800;900&family=Playfair+Display:ital,wght@1,700;1,900&display=block" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{W}" data-height="{H}" data-fps="30">
{chr(10).join(els)}
<div class="grain-top"></div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
'''
open(os.path.join(ROOT, "index.html"), "w").write(doc)
print(f"wrote index.html: {len(els)} elements, {len(tl)} tweens, {len(groups)} caption groups")
