import os, subprocess, math
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FF = imageio_ffmpeg.get_ffmpeg_exe()
BASE = r"E:\VoidCrypt\Poidh\singapore-1637"
CLIPS = os.path.join(BASE, "clips")
SEG = os.path.join(BASE, "segs")
os.makedirs(SEG, exist_ok=True)
W, H, FPS = 1080, 1920, 25

# (file, in, out, zoom_end, caption, caption_start_offset)
PARTS = [
    ("IMG_5003.MOV", 0.6, 2.4, 1.20, "DAY 1 IN SINGAPORE", 0.15),          # hook: plane scream face
    ("F0F55828-F39E-4E0B-BAFA-FACCD46CB4F2.mp4", 1.0, 2.2, 1.06, "LAYOVER: ISTANBUL", 0.2),
    ("IMG_5008.MOV", 3.0, 4.4, 1.08, "TAKEOFF", 0.2),
    ("IMG_5036.MOV", 0.5, 1.5, 1.05, "LANDING: SINGAPORE", 0.15),
    ("IMG_5037.MOV", 4.0, 5.8, 1.15, "EVEN THE ROBOT COP IS TESTING", 0.25),
    ("IMG_5041.MOV", 6.0, 8.0, 1.05, "NOW: THE MRT MAP", 0.2),
    ("IMG_5042.MOV", 1.0, 2.4, 1.06, "INTO THE CITY", 0.2),
    ("IMG_5053.MOV", 1.5, 2.8, 1.08, "FIRST STOP", 0.2),
    ("IMG_5059.MOV", 2.0, 4.2, 1.22, "DAY 1 ✓ DONE", 0.35),                # soup finale push-in
]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL:", " ".join(cmd[1:4])); print(r.stderr[-1200:]); raise SystemExit(1)
    return r

# 1) segment intermediates 1080x1920 with zoom punch
seg_files = []
t_cursor = 0.0
captions = []  # (png, start, end)
FONT_BIG = r"C:\Windows\Fonts\arialbd.ttf"
for i, (fn, tin, tout, zoom, cap, coff) in enumerate(PARTS):
    dur = tout - tin
    frames = max(1, int(round(dur * FPS)))
    src = os.path.join(CLIPS, fn)
    tmp = os.path.join(SEG, f"raw{i}.mp4")
    run([FF, "-ss", str(tin), "-i", src, "-t", str(dur), "-vf",
         f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-y", tmp])
    seg = os.path.join(SEG, f"seg{i}.mp4")
    if zoom > 1.01:
        # zoompan expr: z grows linearly; center crop
        zexpr = f"min(max(zoom+0.0015,1),{zoom})"
        run([FF, "-i", tmp, "-vf",
             f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-y", seg])
    else:
        run([FF, "-i", tmp, "-c:v", "copy", "-y", seg])
    seg_files.append(seg)
    # caption png
    png = os.path.join(SEG, f"cap{i}.png")
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = 104 if i == 0 else 84
    if len(cap) > 22: size = 72
    font = ImageFont.truetype(FONT_BIG, size)
    # wrap to <=2 lines
    words, lines, cur = cap.split(), [], ""
    for w in words:
        if d.textlength(cur + " " + w, font=font) > W - 120 and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    ybot = H - 260 if i > 0 else 300
    lh = size + 24
    y = ybot - lh * len(lines)
    for ln in lines:
        tw = d.textlength(ln, font=font)
        x = (W - tw) / 2
        d.text((x, y), ln, font=font, fill="white", stroke_width=10, stroke_fill="black")
        y += lh
    img.save(png)
    captions.append((png, t_cursor + coff, t_cursor + dur))
    print(f"seg{i} {fn} {dur:.1f}s zoom={zoom} cap='{cap}'")
    t_cursor += dur

total = t_cursor
print("total seconds:", total)

# 2) concat
listf = os.path.join(SEG, "list.txt")
open(listf, "w").write("".join(f"file '{f}'\n" for f in seg_files))
joined = os.path.join(SEG, "joined.mp4")
run([FF, "-f", "concat", "-safe", "0", "-i", listf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-y", joined])

# 3) beat loop (original synth, 124 BPM)
sr = 22050
n = int(total * sr)
audio = np.zeros(n)
bpm = 124.0
beat = 60.0 / bpm
tt = np.arange(n) / sr
# kick on every beat
for bstart in np.arange(0, total, beat):
    i0 = int(bstart * sr); L = int(0.22 * sr)
    tseg = np.arange(L) / sr
    freq = 130 * np.exp(-tseg * 18) + 42
    kick = np.sin(2 * np.pi * freq * tseg) * np.exp(-tseg * 16) * 0.9
    audio[i0:i0+L] += kick
# hats on off-beats (8ths)
rng = np.random.default_rng(7)
for bstart in np.arange(0.5*beat, total, beat):
    i0 = int(bstart * sr); L = int(0.05 * sr)
    tseg = np.arange(L) / sr
    hat = rng.standard_normal(L) * np.exp(-tseg * 90) * 0.16
    audio[i0:i0+L] += hat
# bass line: Am - F - C - G roots, 8th pulses
roots = [110.0, 87.31, 130.81, 98.0]
for bi, bstart in enumerate(np.arange(0, total, beat)):
    f0 = roots[int(bstart // (beat*4)) % 4]
    for e in range(2):
        i0 = int((bstart + e*beat/2) * sr); L = int(0.20 * sr)
        tseg = np.arange(L) / sr
        bass = (np.sin(2*np.pi*f0*tseg) + 0.3*np.sin(4*np.pi*f0*tseg)) * np.exp(-tseg*10) * 0.30
        if i0+L <= n: audio[i0:i0+L] += bass
audio = np.clip(audio, -0.95, 0.95)
wavp = os.path.join(SEG, "beat.wav")
import wave, struct
with wave.open(wavp, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(struct.pack("<%dh" % n, *(audio * 32767).astype(np.int16)))
print("beat written", total)

# 4) overlays + audio mux
cmd = [FF, "-i", joined]
for png, _, _ in captions: cmd += ["-i", png]
cmd += ["-i", wavp, "-filter_complex"]
fc = []
inp = "[0:v]"
for i, (png, s, e) in enumerate(captions):
    fc.append(f"{inp}[{i+1}:v]overlay=0:0:enable='between(t,{s:.2f},{e:.2f})'[v{i}]")
    inp = f"[v{i}]"
fcstr = ";".join(fc)
cmd += [fcstr, "-map", inp, "-map", f"{len(captions)+1}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest"]
outp = os.path.join(BASE, "singapore_day1_15s.mp4")
cmd += ["-y", outp]
run(cmd)
print("FINAL:", outp)
