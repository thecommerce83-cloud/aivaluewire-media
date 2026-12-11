import os, re, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BG1, BG2 = (8, 12, 30), (18, 28, 64)
FG, ACC, DIM = (240, 244, 255), (61, 217, 255), (140, 150, 180)
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
OUT = os.environ.get("OUT", "/home/claude/shorts/out")
os.makedirs(OUT, exist_ok=True)

SHORTS = {
 "01_paid_community": [
  ("Your best followers\nwould *pay*\nto be closer.", None),
  ("Open a private\n*community.*", None),
  ("Posts, comments,\nfiles, *voice memos.*", None),
  ("Charge *monthly*\nor one time\nfor access.", None),
  ("systeme.io:\ncommunities on\n*every plan.*", "0% transaction fee on membership payments."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
 "02_ai_mcp": [
  ("Tell *Claude* or\n*ChatGPT* to build\nyour funnel.", None),
  ("It works through\nan *MCP* connection.", None),
  ("Funnels, contacts,\ncourses, *emails.*", None),
  ("Sensitive actions\nwait for *your OK.*", None),
  ("systeme.io MCP:\nincluded on\n*all plans.*", "Per systeme.io/mcp. Even the free plan."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
 "03_physical_products": [
  ("Selling *T-shirts*\nor mugs? You may\nnot need Shopify.", None),
  ("Sizes and colors\nas *variants.*", None),
  ("Inventory tracked\nin *real time.*\nNo overselling.", None),
  ("Shipping fees\ncalculated\n*automatically.*", None),
  ("systeme.io sells\nphysical products.\n*0%* fees.", "Per systeme.io/physical-products."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
 "04_evergreen_deadline": [
  ("Fake countdowns\n*kill trust.*", None),
  ("Give *each lead*\na real deadline\nafter signup.", None),
  ("Offer ends\n*3 days later*\nfor that person.", None),
  ("Then the page\n*redirects.*\nFor real.", None),
  ("Deadline funnels:\non systeme.io's\n*free plan.*", "Per systeme.io/deadlinefunnel-alternative."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
 "05_ai_landing_prompt": [
  ("Can't write a\n*landing page?*\nLet AI draft it.", None),
  ("A free tool builds\nthe *prompt* for\nyour business.", None),
  ("Paste it into\nClaude, ChatGPT\nor *Gemini.*", None),
  ("Drop the HTML into\na *Raw HTML*\nelement.", None),
  ("systeme.io's\nprompt generator:\n*free, no signup.*", "Per systeme.io/free-tools/ai-prompt-generator."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
 "06_drip_course": [
  ("Students buy\nyour course...\nthen *quit.*", None),
  ("Release lessons\n*week by week.*", None),
  ("Each unlock sends\nan *email.*\nThey come back.", None),
  ("No skipping\nahead. *One step*\nat a time.", None),
  ("Drip content:\non systeme.io's\n*free plan.*", "Free plan: 1 course, up to 500 students."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
 "07_course_quizzes": [
  ("Are your students\n*learning*\nor just clicking?", None),
  ("Add a *quiz*\nat the end\nof each module.", None),
  ("Multiple choice.\nGraded\n*automatically.*", None),
  ("You see who\n*gets it.*\nFix the rest.", None),
  ("Quizzes are\nincluded on\nsysteme.io *free.*", "Per systeme.io/online-courses."),
  ("Start free.\n*Link in description.*", "Affiliate link: I may earn a commission."),
 ],
}
DUR = [3.0, 3.6, 3.6, 3.6, 3.8, 3.4]

def bg():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    t = np.clip(0.6 * y + 0.4 * x, 0, 1)[..., None]
    arr = (np.array(BG1) * (1 - t) + np.array(BG2) * t)
    # soft glow
    d = np.sqrt((x - 0.8) ** 2 + (y - 0.15) ** 2)[..., None]
    arr = arr + np.array([20, 60, 90]) * np.exp(-(d / 0.35) ** 2)
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
BG = bg()

def tokens(line):
    out = []
    for i, part in enumerate(re.split(r"\*", line)):
        for w in part.split(" "):
            if w: out.append((w, i % 2 == 1))
    return out

def card(text, note, idx, n, path):
    im = BG.copy(); d = ImageDraw.Draw(im)
    d.text((90, 150), "AI VALUE WIRE", font=ImageFont.truetype(SEMI, 34), fill=ACC)
    d.line((90, 205, 250, 205), fill=ACC, width=4)
    lines = text.split("\n")
    size = 104
    while True:
        f = ImageFont.truetype(BOLD, size)
        sp = d.textlength(" ", font=f)
        widths = [sum(d.textlength(w, font=f) for w, _ in tokens(l)) + sp * max(len(tokens(l)) - 1, 0) for l in lines]
        if max(widths) <= W - 180 or size <= 60: break
        size -= 4
    lh = int(size * 1.22)
    total = lh * len(lines)
    y = 860 - total // 2
    for l, wd in zip(lines, widths):
        x = 90
        for w, hi in tokens(l):
            d.text((x, y), w, font=f, fill=ACC if hi else FG)
            x += d.textlength(w, font=f) + sp
        y += lh
    if note:
        fn = ImageFont.truetype(REG, 38)
        d.text((90, y + 50), note, font=fn, fill=DIM)
    # progress dots
    for i in range(n):
        cx = 90 + i * 34
        d.ellipse((cx, 1340, cx + 16, 1356), fill=ACC if i <= idx else (60, 70, 100))
    im.save(path)

def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)

def music(path, dur):
    sr = 44100; t = np.arange(int(sr * dur)) / sr
    chords = [[220, 277.18, 329.63], [196, 246.94, 293.66], [174.61, 220, 261.63], [196, 246.94, 293.66]]
    seg = dur / len(chords) if dur < 8 else 4.0
    sig = np.zeros_like(t)
    for i, ch in enumerate(chords * 10):
        s, e = i * seg, (i + 1) * seg + 0.8
        if s >= dur: break
        m = (t >= s) & (t < e)
        tt = t[m] - s
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (e - s - tt) / 0.8)
        for fq in ch:
            sig[m] += env * (np.sin(2 * np.pi * fq * tt) + 0.3 * np.sin(2 * np.pi * fq * 2 * tt))
    # gentle pulse
    pulse = 0.5 * (1 + np.sin(2 * np.pi * 2 * t)) * 0.15
    sig = sig * (0.85 + pulse)
    fade = np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.5))
    sig = sig * fade
    sig = sig / np.max(np.abs(sig)) * 0.25
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((sig * 32767).astype("<i2").tobytes())

ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30"]
import sys
only_frames = "--frames" in sys.argv
for name, cards in SHORTS.items():
    wd = f"{OUT}/{name}"; os.makedirs(wd, exist_ok=True)
    lst = []
    for i, (txt, note) in enumerate(cards):
        png = f"{wd}/c{i}.png"; card(txt, note, i, len(cards), png)
        if only_frames: continue
        du = DUR[i]; tmp = f"{wd}/c{i}.tmp.mp4"
        vf = f"format=yuv420p,loop=-1:1,trim=duration={du},fade=t=in:st=0:d=0.25,fade=t=out:st={du-0.2}:d=0.2"
        run(["ffmpeg", "-y", "-framerate", "30", "-i", png, "-vf", vf] + ENC + [tmp])
        os.rename(tmp, f"{wd}/c{i}.mp4"); lst.append(f"file 'c{i}.mp4'")
    if only_frames: continue
    open(f"{wd}/list.txt", "w").write("\n".join(lst))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{wd}/list.txt", "-c", "copy", f"{wd}/v.mp4"])
    total = sum(DUR[:len(cards)])
    music(f"{wd}/m.wav", total)
    tmp = f"{OUT}/{name}.tmp.mp4"
    run(["ffmpeg", "-y", "-i", f"{wd}/v.mp4", "-i", f"{wd}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", tmp])
    os.rename(tmp, f"{OUT}/{name}.mp4")
print("done")
