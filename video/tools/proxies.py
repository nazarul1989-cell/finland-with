"""Make 9:16 (or landscape) 30fps proxies of the chosen B-roll clips."""
import subprocess, sys, os, glob
SRC, OUT = sys.argv[1], sys.argv[2]
# name: (file prefix, speed, mode)  mode: p = portrait cover 1080x1920, l = keep landscape 1920x1080
CLIPS = {
 "au1": ("13YySt", 1.0, "p"), "au2": ("1Rw1ao", 1.0, "p"), "au3": ("1DApre", 1.0, "p"), "au4": ("1whzC9", 1.0, "p"),
 "santa": ("1FnVOX", 0.6, "p"), "rd1": ("1kY9no", 0.6, "p"), "rd2": ("13r2S8", 0.6, "p"), "rd3": ("1pm34K", 0.6, "p"),
 "rd4": ("1cms8q", 0.6, "p"), "huts": ("1njf_v", 0.6, "p"),
 "hk2": ("10H0zg", 1.0, "l"), "hk3": ("1MirQX", 1.0, "l"),
 "cr1": ("1RcTZd", 1.0, "p"), "cr2": ("1JyZOo", 1.0, "p"), "cr3": ("1QdFTb", 0.6, "p"), "cr4": ("1WdltT", 0.6, "p"),
 "sn1": ("1NhZ6J", 1.0, "p"), "sn2": ("1kH4TP", 1.0, "p"), "sn3": ("1TaR6r", 1.0, "p"),
 "fi1": ("1ewIGs", 0.6, "p"), "fi2": ("1fiT7b", 0.6, "p"),
 "pl1": ("14uX0f", 0.6, "p"), "pl2": ("1dziID", 0.6, "p"), "pl3": ("1pXyHr", 0.6, "p"), "ap": ("1yqece", 0.6, "p"),
 "cath": ("1olqRo", 0.6, "p"), "sib": ("1UKs1I", 0.6, "p"), "street": ("1sgTA3", 0.6, "p"), "park": ("1wfJU4", 0.6, "p"),
 "sib2": ("1QMDTD", 0.6, "p"),
 "term": ("1fTsrb", 0.6, "p"), "term2": ("1TuQ1K", 0.6, "p"),
}
def run(name):
    pre, sp, mode = CLIPS[name]
    f = glob.glob(os.path.join(SRC, pre + "_*"))[0]
    size = "1080:1920" if mode == "p" else "1920:1080"
    w, h = size.split(":")
    vf = (f"setpts={1/sp:.4f}*PTS,fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={w}:{h},unsharp=5:5:0.6:5:5:0,format=yuv420p")
    o = os.path.join(OUT, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-an", "-map", "0:v:0", "-vf", vf, "-c:v", "libx264",
                    "-preset", "fast", "-crf", "20", "-g", "15", "-movflags", "+faststart", o], check=True)
    d = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", o]).decode().strip()
    return f"{name}\t{float(d):.2f}"
ONLY = sys.argv[3:]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(run, ONLY or CLIPS): print(r, flush=True)
