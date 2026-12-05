"""Remove drawn-out fillers ("aaa") from vo_cut.wav (times are in cut-audio seconds)."""
import subprocess, json, sys
REMOVE = [(20.27, 21.36), (54.72, 55.22), (78.72, 79.12)]
src, dst = sys.argv[1], sys.argv[2]
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
keep, t = [], 0.0
for s, e in REMOVE: keep.append((t, s)); t = e
keep.append((t, dur))
fl = []
for i, (s, e) in enumerate(keep):
    d = e - s
    fl.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={d-0.01}:d=0.01[a{i}]")
fl.append("".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1")
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-filter_complex",";".join(fl),dst], check=True)
print("removed %.2fs" % sum(e-s for s,e in REMOVE))
