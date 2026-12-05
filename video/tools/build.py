"""Generate index.html (HyperFrames composition) for the Finland 2026 reel.

Inputs: assets/words.json (word timings on the final cut audio).
Output: index.html. Run: python3 tools/build.py [--preview]
"""
import json, html, math, random, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
END = 90.5          # composition length (VO is 89.71s + tail)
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
    if src == "hel":
        style = f"left:0;top:0;width:{W}px;height:{H}px;object-fit:cover;"
        file = "assets/helsinki_slow.mp4"
    else:
        vw = round(H * 1920 / 1080)  # 3413
        style = f"left:{(W - vw)//2}px;top:0;width:{vw}px;height:{H}px;object-fit:cover;"
        file = "assets/lapland_husky.mp4"
    els.append(f'<video id="{i}" class="clip media" data-start="{start}" data-duration="{d}" '
               f'data-media-start="{mstart}" src="{file}" muted playsinline data-color-grading="{g}" '
               f'style="{style}z-index:{z}"></video>')
    if src == "lap":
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

# ================================================================= TIMELINE
# --- HOOK 0 - 3.34 : cold open on the question, fast cuts
shot("lap", 0.0, 1.0, 8.2, "lap", "right", 1)
shot("hel", 1.0, 2.0, 19.0, "hel", "pull", 1)
shot("lap", 2.0, 3.36, 1.0, "lap", "left", 1)
flash(0.0, 0.5); flash(1.0, 0.25); flash(2.0, 0.25)
sfx("impact", 0.02, 0.7); sfx("swipe", 0.92, 0.5); sfx("swipe", 1.92, 0.5); sfx("riser", 1.8, 0.4)
els.append('''<div id="hook" class="clip hook" data-start="0" data-duration="3.34" style="z-index:30">
 <div class="hk-float"><div class="hk-a">FINLAND</div><div class="hk-b">2026</div>
 <div class="hk-c"><span>TAK SAMA</span> MACAM DULU</div></div></div>''')
tl.append('tl.fromTo("#hook .hk-a",{scale:2.4,opacity:0,filter:"blur(18px)"},{scale:1,opacity:1,filter:"blur(0px)",duration:0.45,ease:"expo.out"},0.02);')
tl.append('tl.fromTo("#hook .hk-b",{y:120,opacity:0},{y:0,opacity:1,duration:0.5,ease:"back.out(2)"},0.32);')
tl.append('tl.fromTo("#hook .hk-c",{scaleX:0,opacity:0},{scaleX:1,opacity:1,duration:0.45,ease:"expo.out"},1.98);')
tl.append('tl.to("#hook .hk-float",{y:-16,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:1},0.5);')
tl.append('tl.to("#hook",{scale:1.25,opacity:0,filter:"blur(12px)",duration:0.3,ease:"power2.in"},3.06);')

# --- INTRO 3.34 - 9.66 : greeting + floating title card
shot("hel", 3.34, 9.68, 0.5, "hel", "push", 1)
flash(3.34, 0.4); leak(3.4, 1.4)
sfx("impact", 3.34, 0.55); sfx("shimmer", 3.5, 0.3)
els.append('''<div id="title" class="clip titlecard" data-start="3.6" data-duration="5.9" style="z-index:30">
 <div class="tc-float"><div class="tc-kicker">PERBEZAAN</div><div class="tc-big"><em>5</em> PERKARA</div>
 <div class="tc-sub">FINLAND <b>2026</b> vs DULU</div><div class="tc-line"></div></div></div>''')
tl.append('tl.fromTo("#title .tc-kicker",{y:40,opacity:0,scaleX:1.4},{y:0,opacity:1,scaleX:1,duration:0.7,ease:"power3.out"},3.6);')
tl.append('tl.fromTo("#title .tc-big",{y:90,opacity:0,scale:0.8},{y:0,opacity:1,scale:1,duration:0.6,ease:"back.out(1.8)"},3.75);')
tl.append('tl.fromTo("#title .tc-sub",{y:40,opacity:0},{y:0,opacity:1,duration:0.5,ease:"power3.out"},4.0);')
tl.append('tl.fromTo("#title .tc-line",{scaleX:0},{scaleX:1,duration:0.8,ease:"expo.out"},4.1);')
tl.append('tl.to("#title .tc-float",{y:-22,rotation:0.8,duration:1.7,ease:"sine.inOut",yoyo:true,repeat:2},4.3);')
tl.append('tl.to("#title",{opacity:0,y:-60,duration:0.35,ease:"power2.in"},9.15);')

# --- P1 SALJI 9.66 - 24.22
shot("lap", 9.66, 10.84, 0.2, "lap", "push", 1)
shot("hel", 10.84, 14.20, 6.0, "hel", "push", 1)      # sunny, no snow -> "jangan ingat seluruh Finland berputih"
shot("lap", 14.20, 17.86, 0.0, "lap", "left", 1)
shot("lap", 17.86, 24.24, 5.5, "lap", "right", 1)
flash(9.66, 0.35); flash(10.84, 0.2); flash(14.2, 0.2); flash(17.86, 0.2)
sfx("swipe", 10.8, 0.4); sfx("swipe", 14.15, 0.4); sfx("swipe", 17.8, 0.4)
header("01", "SALJI TAK SAMA<br>MACAM DULU", 9.66, 24.1, "#9fe7ff")
snow(9.66, 10.9); snow(14.2, 24.2)
chip("☀️ Bukan semua tempat <b>putih</b>", 11.2, 14.1, 1000)
chip("🌡️ CLIMATE CHANGE", 16.15, 19.8, 1000, "chip warn")
pin("ROVANIEMI", "Lapland · Finland", 21.3, 24.0)

# --- P2 NORTHERN LIGHTS 24.22 - 34.80
shot("lap", 24.22, 34.82, 0.0, "night", "push", 1)
stars(24.22, 34.8); aurora(24.3, 34.8)
overlay(24.22, 34.8, "background:linear-gradient(180deg,rgba(4,10,30,0.55) 0%,rgba(4,10,30,0) 55%)", 4)
flash(24.22, 0.4, "#7affd0", 0.5)
sfx("shimmer", 24.3, 0.45); sfx("shimmer", 26.5, 0.3)
header("02", "NORTHERN LIGHTS<br>MASIH ADA", 24.22, 34.7, "#5cffc8")
chip("✅ Aurora masih ada!", 26.6, 28.0, 1000, "chip ok")
chip("🌌 Fenomena <b>alam</b>", 28.4, 31.1, 1000)
chip("💳 Bayar ≠ <b>dijamin</b> nampak", 31.3, 34.6, 1000, "chip warn")

# --- P3 PELANCONG 34.80 - 45.34
shot("hel", 34.80, 39.70, 12.0, "hel", "push", 1)
shot("lap", 39.70, 45.36, 7.6, "lap", "right", 1)
flash(34.8, 0.35); flash(39.7, 0.2); sfx("swipe", 39.65, 0.4)
header("03", "PELANCONG<br>SEMAKIN RAMAI", 34.80, 45.2, "#ffb36b")
# crowd meter: people icons filling up
crowd_id = "crowd"
icons = "".join('<i></i>' for _ in range(12))
els.append(f'<div id="{crowd_id}" class="clip crowd" data-start="36.1" data-duration="3.5" style="z-index:31"><div class="cr-label">CONCERN UTAMA</div><div class="cr-row">{icons}</div></div>')
tl.append('tl.fromTo("#crowd",{opacity:0,y:40},{opacity:1,y:0,duration:0.4,ease:"power3.out"},36.1);')
for k in range(12):
    t = 36.4 + k*0.14
    tl.append(f'tl.fromTo("#crowd i:nth-child({k+1})",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(3)"}},{t:.2f});')
    sfx("tick", t, 0.35)
tl.append('tl.to("#crowd",{opacity:0,duration:0.3},39.3);')
pin("ROVANIEMI", "Rebutan pelancong dunia", 39.75, 43.2)
chip("🎄 Paling sesak: <b>CHRISTMAS</b>", 43.3, 45.2, 1000, "chip warn")

# --- P4 PENERBANGAN 45.34 - 56.76 : route-map motion design over dimmed footage
shot("hel", 45.34, 56.78, 20.0, "dim", "push", 1)
overlay(45.34, 56.76, "background:radial-gradient(ellipse at 50% 60%,rgba(10,30,60,0.35),rgba(3,8,20,0.85))", 4)
flash(45.34, 0.35)
header("04", "PILIHAN PENERBANGAN<br>SEMAKIN BANYAK", 45.34, 56.6, "#7fb8ff")
routes = [(-80, 1500), (60, 1180), (1140, 1240), (1000, 1560), (180, 1720), (900, 1780)]
dest = (560, 980)
paths = ""
for k, (x, y) in enumerate(routes):
    cx, cy = (x + dest[0]) / 2 + (-180 if x < 540 else 180), min(y, dest[1]) - 260
    paths += f'<path id="rt{k}" d="M{x},{y} Q{cx:.0f},{cy:.0f} {dest[0]},{dest[1]}" />'
els.append(f'''<div id="map" class="clip map" data-start="45.6" data-duration="11.1" style="z-index:12">
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><g class="routes">{paths}</g>
<circle cx="{dest[0]}" cy="{dest[1]}" r="16" class="hub"/><circle cx="{dest[0]}" cy="{dest[1]}" r="16" class="hub-ring"/></svg>
<div class="plane" id="plane">✈</div></div>''')
tl.append('tl.fromTo("#map",{opacity:0},{opacity:1,duration:0.5},45.6);')
for k in range(len(routes)):
    t = 46.1 + k*0.55
    tl.append(f'tl.fromTo("#rt{k}",{{strokeDashoffset:1400}},{{strokeDashoffset:0,duration:1.1,ease:"power2.inOut"}},{t:.2f});')
    sfx("swipe", t, 0.18)
tl.append('tl.fromTo("#map .hub-ring",{attr:{r:16},opacity:0.9},{attr:{r:90},opacity:0,duration:1.3,ease:"power2.out",repeat:7},46.4);')
tl.append(f'tl.fromTo("#plane",{{x:{routes[1][0]},y:{routes[1][1]-40},rotation:-30,opacity:0}},{{x:{dest[0]-40},y:{dest[1]-70},rotation:20,opacity:1,duration:2.2,ease:"power1.inOut"}},47.0);')
tl.append(f'tl.to("#plane",{{x:{W+100},y:{dest[1]-400},rotation:-20,duration:1.8,ease:"power2.in"}},49.6);')
tl.append('tl.to("#map",{opacity:0,duration:0.4},56.3);')
chip("MUSIM <b>2026/27</b>", 47.5, 49.6, 1240)
# big counter 0 -> 31 (from the VO "31 laluan baru")
els.append('<div id="count" class="clip counter" data-start="49.7" data-duration="3.2" style="z-index:31"><div class="ct-num"><span id="ctv">31</span></div><div class="ct-lab">LALUAN BARU</div></div>')
tl.append('tl.fromTo("#count",{opacity:0,scale:0.6},{opacity:1,scale:1,duration:0.45,ease:"back.out(2)"},49.7);')
tl.append('tl.fromTo("#ctv",{innerText:0},{innerText:31,duration:1.0,ease:"power2.out",snap:{innerText:1}},49.75);')
tl.append('tl.to("#count",{y:-14,duration:0.9,ease:"sine.inOut",yoyo:true,repeat:1},50.6);')
tl.append('tl.to("#count",{opacity:0,duration:0.3},52.6);')
for k in range(8): sfx("tick", 49.75 + k*0.11, 0.3)
sfx("impact", 50.75, 0.3)
pin("LAPLAND", "Lebih mudah untuk sampai", 55.4, 56.6, 1040)

# --- P5 PENGALAMAN 56.76 - 70.28
shot("lap", 56.76, 63.90, 6.0, "lap", "left", 1)
shot("hel", 63.90, 70.30, 2.0, "hel", "push", 1)
flash(56.76, 0.35); flash(63.9, 0.2); sfx("swipe", 63.85, 0.4)
header("05", "PENGALAMAN WINTER<br>TETAP LUAR BIASA", 56.76, 70.1, "#FFC94A")
items = [("🐺", "Husky Safari", 59.04), ("🦌", "Reindeer Sledge", 60.40), ("🛷", "Snowmobile", 61.84),
         ("✨", "Glass Igloo", 62.76), ("🎅", "Santa Village", 63.34)]
lis = "".join(f'<li><span class="ic">{e}</span>{t}</li>' for e, t, _ in items)
els.append(f'<ul id="list" class="clip xlist" data-start="58.9" data-duration="7.0" style="z-index:31">{lis}</ul>')
for k, (_, _, t) in enumerate(items):
    tl.append(f'tl.fromTo("#list li:nth-child({k+1})",{{x:-260,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"back.out(1.8)"}},{t});')
    sfx("pop", t, 0.55)
tl.append('tl.to("#list",{y:-14,duration:1.3,ease:"sine.inOut",yoyo:true,repeat:3},60.2);')
tl.append('tl.to("#list li",{x:220,opacity:0,duration:0.3,stagger:0.05,ease:"power2.in"},65.55);')
chip("RUGI KALAU TAK PERGI!", 66.1, 69.9, 980, "chip big")
sfx("impact", 66.1, 0.4)

# --- OUTRO 70.28 - 90.5
shot("hel", 70.28, 80.50, 14.0, "hel", "push", 1)
shot("lap", 80.50, 86.26, 2.5, "lap", "right", 1)
shot("hel", 86.26, END, 23.5, "hel", "pull", 1)
flash(70.28, 0.4); leak(70.3, 1.5); flash(80.5, 0.2); flash(86.26, 0.25)
sfx("riser", 69.0, 0.35); sfx("swipe", 80.45, 0.4); sfx("swipe", 86.2, 0.4)
els.append('''<div id="q" class="clip question" data-start="70.36" data-duration="9.9" style="z-index:30">
 <div class="q-float"><div class="q-a">BERBALOI LAGI KE?</div><div class="q-b">FINLAND <b>2026</b></div>
 <div id="stamp" class="stamp">MASIH BERBALOI ✓</div></div></div>''')
tl.append('tl.fromTo("#q .q-a",{y:80,opacity:0,rotation:-3},{y:0,opacity:1,rotation:0,duration:0.55,ease:"back.out(2)"},70.36);')
tl.append('tl.fromTo("#q .q-b",{y:40,opacity:0},{y:0,opacity:1,duration:0.5,ease:"power3.out"},70.6);')
tl.append('tl.fromTo("#stamp",{scale:3,opacity:0,rotation:-14},{scale:1,opacity:1,rotation:-6,duration:0.35,ease:"power4.in"},74.3);')
tl.append('tl.to("#q .q-float",{y:-20,rotation:0.6,duration:1.6,ease:"sine.inOut",yoyo:true,repeat:5},71.0);')
tl.append('tl.to("#q",{opacity:0,y:-60,duration:0.35},79.9);')
sfx("whoosh", 70.1, 0.35); sfx("impact", 74.62, 0.65)
chip("❄️ Rasai winter sebenar <b>sekarang</b>", 80.6, 83.0, 980)
chip("⚠️ Sebelum <b>FULLY BOOKED</b>", 83.05, 86.2, 980, "chip warn")
chip("👥 Terlalu crowded", 85.85, 88.3, 1130, "chip", None)
# end card
els.append('''<div id="endc" class="clip endcard" data-start="88.35" data-duration="2.15" style="z-index:35">
 <div class="ec-float"><div class="ec-a">Assalamualaikum</div><div class="ec-b">FOLLOW UNTUK TIPS FINLAND ❄️</div></div></div>''')
tl.append('tl.fromTo("#endc",{opacity:0},{opacity:1,duration:0.4},88.35);')
tl.append('tl.fromTo("#endc .ec-a",{y:50,opacity:0},{y:0,opacity:1,duration:0.6,ease:"power3.out"},88.4);')
tl.append('tl.fromTo("#endc .ec-b",{y:30,opacity:0},{y:0,opacity:1,duration:0.5,ease:"power3.out"},88.7);')
tl.append('tl.to("#endc .ec-float",{y:-14,duration:1.0,ease:"sine.inOut",yoyo:true,repeat:1},89.1);')
sfx("ding", 88.4, 0.3)
fade = overlay(89.75, END, "background:#000;opacity:0", 50)
tl.append(f'tl.to("#{fade}",{{opacity:1,duration:0.7,ease:"power1.in"}},89.78);')

# ---------------------------------------------------------------- captions
groups, cur = [], []
for k, w in enumerate(words):
    if cur and (len(cur) >= 3 or w["s"] - cur[-1]["e"] > 0.28 or cur[-1]["w"][-1] in ",.?!"):
        groups.append(cur); cur = []
    cur.append(w)
if cur: groups.append(cur)
HIDE_CAPS = [(0, 3.34), (88.3, 99)]   # hook already shouts the line on screen
for gi, g in enumerate(groups):
    s = g[0]["s"]
    e = groups[gi+1][0]["s"] if gi + 1 < len(groups) else g[-1]["e"] + 0.6
    e = min(e, g[-1]["e"] + 0.7)
    if s < 88.3: e = min(e, 88.3)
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
els.append(f'<audio id="vo" data-start="0" data-duration="89.75" src="assets/vo_podcast.wav" data-volume="1"></audio>')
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
