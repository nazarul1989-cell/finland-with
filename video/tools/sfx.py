"""Synthesize original sound effects (deterministic) into assets/sfx/*.wav"""
import numpy as np, wave, sys, os
SR = 48000; out = sys.argv[1]; rng = np.random.default_rng(7)
def save(name, x, st=True):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    if st:
        # tiny stereo width via delayed copy
        d = int(0.0007*SR); r = np.concatenate([np.zeros(d), x[:-d]]); x = np.stack([x, r], 1)
    else: x = np.stack([x, x], 1)
    with wave.open(os.path.join(out, name), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x*32767).astype(np.int16).tobytes())
def t(d): return np.arange(int(d*SR))/SR
def lp(x, a):  # one-pole lowpass with per-sample coefficient array
    y = np.zeros_like(x); s = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)): s += a[i]*(x[i]-s); y[i] = s
    return y
def bp_sweep(d, f0, f1, env):
    n = rng.standard_normal(len(t(d)))
    f = np.geomspace(f0, f1, len(n)); a = 1-np.exp(-2*np.pi*f/SR)
    hi = lp(n, a); lo = lp(n, a*0.35)
    return (hi - lo) * env
# whoosh: noise band sweeping up then down, swelling envelope
d = 0.9; tt = t(d); env = np.sin(np.pi*np.clip(tt/d, 0, 1))**2.2
f = np.concatenate([np.geomspace(300, 4000, len(tt)//2), np.geomspace(4000, 600, len(tt)-len(tt)//2)])
n = rng.standard_normal(len(tt)); a = 1-np.exp(-2*np.pi*f/SR)
save("whoosh.wav", (lp(n, a) - lp(n, a*0.3))*env)
# swipe: short fast whoosh
d = 0.35; tt = t(d); env = np.sin(np.pi*tt/d)**1.5
save("swipe.wav", bp_sweep(d, 800, 6000, env))
# impact: sub drop + click + noise tail
d = 1.8; tt = t(d)
freq = 38 + 70*np.exp(-tt*9); ph = 2*np.pi*np.cumsum(freq)/SR
sub = np.sin(ph)*np.exp(-tt*2.2)
click = rng.standard_normal(len(tt))*np.exp(-tt*60)
tail = lp(rng.standard_normal(len(tt)), 0.05)*np.exp(-tt*3.5)*0.6
save("impact.wav", sub*1.0 + click*0.35 + tail, st=False)
# pop: pitched blip
d = 0.16; tt = t(d); freq = 900*np.exp(-tt*14)+380
save("pop.wav", np.sin(2*np.pi*np.cumsum(freq)/SR)*np.exp(-tt*28))
# ding: bell partials
d = 1.6; tt = t(d); x = sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f, a, k in [(1318.5,1,3),(2637,0.45,5),(3951,0.25,7),(1975.5,0.3,4)])
save("ding.wav", x*(1-np.exp(-tt*400)))
# riser: rising noise + rising tone
d = 1.6; tt = t(d); env = (tt/d)**2.5
tone = np.sin(2*np.pi*np.cumsum(np.geomspace(180, 900, len(tt)))/SR)*0.25
save("riser.wav", bp_sweep(d, 400, 7000, env) + tone*env)
# shimmer: airy sparkle for aurora
d = 2.6; tt = t(d); x = np.zeros_like(tt)
for i, f in enumerate([1568, 1760, 2093, 2349, 2637, 3136, 3520]):
    on = 0.18*i; e = np.where(tt > on, np.exp(-(tt-on)*2.2), 0)*(1-np.exp(-np.maximum(tt-on, 0)*80))
    x += np.sin(2*np.pi*f*tt + i)*e*0.5
x += lp(rng.standard_normal(len(tt)), 0.3)*0.05*np.sin(np.pi*tt/d)
save("shimmer.wav", x)
# tick: UI tick for number counters
d = 0.05; tt = t(d); save("tick.wav", np.sin(2*np.pi*2400*tt)*np.exp(-tt*120))
print("ok", sorted(os.listdir(out)))
