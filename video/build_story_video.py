#!/usr/bin/env python3
"""Animated single-story news video (1080x1920, 30fps) for Markets By Manithan.
Usage: python3 build_story_video.py story.json OUTDIR
story.json: {"date": "...", "scenes": [{"seconds", "energy", "kick", "voiceover", "body" (HTML), "shake": [t,...], "hits": [t,...]}]}
Animated elements in body: class="mv" + data-in (s) + data-anim (fade|up|down|left|right|pop|stamp|wipe|wipeup) [+ data-dur, data-out].
Counters: class="mv cnt" data-to=6 [data-from=0 data-dec=1 data-pre="+" data-suf="%" data-fs=200 data-color="#4CD07D"], text = final value.
Every element is rendered by headless Chrome as a transparent layer; Python composites and animates the layers; ffmpeg encodes each scene.
"""
import json, os, re, subprocess, sys, html, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from icons import icon
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
D = json.load(open(src, encoding="utf-8")); SC = D["scenes"]; date = D.get("date", "")
W, H, FPS = 1080, 1920, 30
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
logo = os.path.join(here, "icon_white.png")
CSS = open(os.path.join(here, "story.css"), encoding="utf-8").read()
def expand_icons(s):  # {{icon:name:size}} or {{icon:name:size:#stroke}}
    def r(m):
        p = m.group(1).split(":"); return icon(p[0], int(p[1]), p[2] if len(p) > 2 else "#FBF7EC")
    return re.sub(r"\{\{icon:([^}]+)\}\}", r, s)
JS = """<script>
(function(){var h=location.hash.slice(1),b=document.body,els=[...document.querySelectorAll('.mv')];
els.forEach((e,i)=>e.dataset.idx=i);
if(h=='base'){b.classList.add('base')}
else if(h.startsWith('L')){b.classList.add('layer');var e=els[+h.slice(1)];e.classList.add('tgt')}
else if(h=='rects'){var o=els.map(e=>{var r=e.getBoundingClientRect();return [Math.floor(r.left),Math.floor(r.top),Math.ceil(r.width),Math.ceil(r.height)]});
var p=document.createElement('pre');p.id='R';p.textContent=JSON.stringify(o);b.appendChild(p)}})();
</script>"""
def page(s, i):
    return f"""<html><head><meta charset=utf-8><style>{CSS}</style></head><body>
<div class=hd><div class=l><img src="file://{logo}">MARKETS BY MANITHAN</div><div class=r>{html.escape(date)}</div></div>
<div class=live><i></i>{html.escape(s.get('kick',''))}</div>
<div class=stage>{expand_icons(s['body'])}</div>
<div class=ft><span>@marketsbymanithan</span><span>Educational only. Not investment advice.</span></div>{JS}</body></html>"""
def chrome(url, png=None, dump=False):
    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           f"--window-size={W},{H}", "--default-background-color=00000000", "--allow-file-access-from-files"]
    cmd += ["--dump-dom", url] if dump else [f"--screenshot={png}", url]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
ease_out = lambda x: 1 - (1 - x) ** 3
def ease_back(x, s=1.70158): x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
tot = sum(float(s["seconds"]) for s in SC); off = 0.0
vo = [f"# Voiceover script · {date}\n\nOne story, one voice. Record each block while its scene is on screen (seconds in brackets). Speak with energy on the hook.\n"]
for si, s in enumerate(SC):
    d = float(s["seconds"]); N = int(round(d * FPS))
    hp = os.path.join(out, f"s{si+1}.html"); open(hp, "w", encoding="utf-8").write(page(s, si))
    url = "file://" + hp
    rects = json.loads(re.search(r'<pre id="R">(.*?)</pre>', chrome(url + "#rects", dump=True), re.S).group(1))
    attrs = [dict(re.findall(r'data-([\w-]+)="([^"]*)"', m)) for m in re.findall(r'<[^>]*class="mv[ "][^>]*>', page(s, si))]
    assert len(attrs) == len(rects), (len(attrs), len(rects))
    basep = os.path.join(out, f"s{si+1}_base.png"); chrome(url + "#base", basep)
    base = Image.open(basep).convert("RGBA")
    layers = []
    for k, (r, a) in enumerate(zip(rects, attrs)):
        x, y, w, h = r; pad = 30
        box = (max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad))
        L = dict(a=a, box=box, t0=float(a.get("in", 0)) * float(s.get("stretch", 1)), dur=float(a.get("dur", 0.6)), anim=a.get("anim", "up"),
                 tout=float(a["out"]) if "out" in a else None, cnt="to" in a)
        if not L["cnt"]:
            lp = os.path.join(out, f"s{si+1}_L{k}.png"); chrome(url + f"#L{k}", lp)
            L["img"] = Image.open(lp).convert("RGBA").crop(box)
        else:
            L["font"] = ImageFont.truetype(ANTON, int(a.get("fs", 160))); L["rect"] = r
        layers.append(L)
    shakes = [float(t) * float(s.get("stretch", 1)) for t in s.get("shake", [])]
    tmp = os.path.join(out, f"tmp{si+1}.mp4"); fin = os.path.join(out, f"sc{si+1}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", f"fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.3}:d=0.3", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(N):
        t = f / FPS; fr = base.copy()
        for L in layers:
            if t < L["t0"]: continue
            p = min(1, (t - L["t0"]) / L["dur"]); alpha = 1.0; dx = dy = 0; sc = 1.0; wipe = None; an = L["anim"]
            if an == "fade": alpha = ease_out(p)
            elif an in ("up", "down", "left", "right"):
                e = ease_out(p); alpha = min(1, p * 1.8); m = 70 * (1 - e)
                dx, dy = {"up": (0, m), "down": (0, -m), "left": (-m * 2, 0), "right": (m * 2, 0)}[an]
            elif an == "pop": sc = 0.4 + 0.6 * ease_back(p); alpha = min(1, p * 3)
            elif an == "stamp": sc = 1 + 1.2 * (1 - ease_out(p)) ** 2; alpha = min(1, p * 2.5)
            elif an in ("wipe", "wipeup"): wipe = ease_out(p)
            if L["tout"] is not None and t > L["tout"]: alpha *= max(0.0, 1 - (t - L["tout"]) / 0.4)
            if alpha <= 0.01: continue
            x0, y0, x1, y1 = L["box"]
            if L["cnt"]:
                a = L["a"]; v0 = float(a.get("from", 0)); v1 = float(a["to"]); v = v0 + (v1 - v0) * ease_out(min(1, (t - L["t0"]) / float(a.get("dur", 1.6))))
                dec = int(a.get("dec", 0)); txt = f"{a.get('pre','')}{v:,.{dec}f}{a.get('suf','')}"
                im = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((L["rect"][0] - x0, (y1 - y0) / 2), txt, font=L["font"], fill=a.get("color", "#FBF7EC"), anchor="lm")
            else: im = L["img"]
            if wipe is not None:
                im = im.copy(); w_, h_ = im.size; A = np.array(im)
                if an == "wipe": A[:, int(w_ * wipe):, 3] = 0
                else: A[: int(h_ * (1 - wipe)), :, 3] = 0
                im = Image.fromarray(A)
            if sc != 1.0:
                w_, h_ = im.size; nw, nh = max(1, int(w_ * sc)), max(1, int(h_ * sc))
                im = im.resize((nw, nh), Image.BILINEAR); x0 += (w_ - nw) // 2; y0 += (h_ - nh) // 2
            if alpha < 1:
                im = im.copy(); A = np.array(im); A[..., 3] = (A[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(A)
            X, Y = int(x0 + dx), int(y0 + dy)
            cx0, cy0 = max(0, -X), max(0, -Y); cx1, cy1 = min(im.width, W - X), min(im.height, H - Y)
            if cx1 > cx0 and cy1 > cy0: fr.alpha_composite(im.crop((cx0, cy0, cx1, cy1)), (X + cx0, Y + cy0))
        z = 1 + 0.04 * t / d; cw, ch = W / z, H / z
        fr = fr.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        A = np.array(fr.convert("RGB"))
        for st in shakes:
            if 0 <= t - st < 0.35:
                k = 1 - (t - st) / 0.35; A = np.roll(A, (int(18 * k * math.sin(t * 90)), int(12 * k * math.cos(t * 70))), (0, 1))
        g = int(W * (off + t) / tot); A[H - 16:, :g] = (224, 169, 46)   # progress bar
        ff.stdin.write(A.tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    os.rename(tmp, fin); off += d
    vo.append(f"\n## Scene {si+1} [{d:.0f}s]\n{s.get('voiceover','')}\n")
    print("scene", si + 1, "ok", flush=True)
open(os.path.join(out, "list.txt"), "w").write("".join(f"file sc{i+1}.mp4\n" for i in range(len(SC))))
silent = os.path.join(out, "story_silent.mp4")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-i", os.path.join(out, "list.txt"), "-c", "copy", silent], check=True)
wav = os.path.join(out, "bgm.wav"); subprocess.run([sys.executable, os.path.join(here, "make_bgm.py"), src, wav], check=True)
bgm = os.path.join(out, "bgm.m4a")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", "loudnorm=I=-17:TP=-2:LRA=9", "-c:a", "aac", "-b:a", "192k", bgm], check=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", bgm, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-shortest",
                os.path.join(out, "story_video.mp4")], check=True)
open(os.path.join(out, "voiceover.md"), "w", encoding="utf-8").write("".join(vo))
print("done", out)
