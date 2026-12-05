"""Soft ambient pad bed: Am-F-C-G, detuned saws, lowpassed, slow swells."""
import numpy as np, wave, sys
SR = 48000; dur = float(sys.argv[2]); N = int(dur*SR); tt = np.arange(N)/SR
chords = [[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]  # midi
bar = 4.0
x = np.zeros(N)
def hz(m): return 440*2**((m-69)/12)
for ci in range(int(dur/bar)+1):
    s0 = ci*bar; ch = chords[ci % 4]
    seg = (tt >= s0-0.8) & (tt < s0+bar+1.2)
    ts = tt[seg]-s0
    env = np.clip((ts+0.8)/1.6, 0, 1)*np.clip((bar+1.2-ts)/1.6, 0, 1)
    for m in ch:
        for det in (-0.07, 0.0, 0.07):
            f = hz(m+det)
            # soft saw from 6 harmonics
            x[seg] += sum(np.sin(2*np.pi*f*k*ts + k)/k**1.6 for k in range(1, 7))*env*0.12
    x[seg] += np.sin(2*np.pi*hz(ch[0]-12)*ts)*env*0.35  # sub root
# gentle lowpass + slow tremolo
y = np.zeros_like(x); s = 0.0; a = 1-np.exp(-2*np.pi*1400/SR)
for i in range(N): s += a*(x[i]-s); y[i] = s
y *= 0.85 + 0.15*np.sin(2*np.pi*0.18*tt)
y *= np.clip(tt/2.0, 0, 1)*np.clip((dur-tt)/2.5, 0, 1)
y = y/np.max(np.abs(y))*0.7
d = int(0.012*SR); st = np.stack([y, np.concatenate([np.zeros(d), y[:-d]])], 1)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
