#!/usr/bin/env python3
"""Build a 9:16 explainer video from scenes.json.
Usage: python3 build_video.py scenes.json OUTDIR
scenes.json: {"total": N-label, "scenes":[{"kick","body","next","seconds","voiceover"}]}
body = HTML using classes: big, mid, sub, box, tile(.v .l), row, r (red span)
Outputs OUTDIR/video.mp4 (silent) and OUTDIR/voiceover.md. Needs google-chrome + ffmpeg.
"""
import json, os, subprocess, sys, shutil
src, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(here, "icon_white.png"), out)
data = json.load(open(src, encoding="utf-8"))
sc = data["scenes"]; n = len(sc)
css = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:#FBF7EC;font-family:'FreeSans',sans-serif;font-weight:700;color:#12233F;position:relative;overflow:hidden}
.top{position:absolute;left:0;top:0;width:1080px;height:170px;background:#12233F;display:flex;align-items:center;padding:0 50px;gap:24px}
.top img{height:100px}.top .n{color:#fff;font-size:36px;letter-spacing:2px}
.rule{position:absolute;left:0;top:170px;width:1080px;height:12px;background:#E0A92E}
.foot{position:absolute;left:0;bottom:0;width:1080px;height:150px;background:#12233F;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 50px;font-size:30px;white-space:nowrap;font-family:'DejaVu Sans',sans-serif;font-weight:400}
.body{position:absolute;left:70px;right:70px;top:240px;bottom:330px;display:flex;flex-direction:column;justify-content:center;gap:44px}
.kick{font-family:Anton;font-weight:400;font-size:56px;color:#C48A0B;letter-spacing:4px}
.big{font-size:136px;line-height:1.3}.big .r,.mid .r{color:#B3261E}
.mid{font-size:78px;line-height:1.45}.sub{font-size:58px;line-height:1.5;color:#8A6A12}
.tile{background:#fff;border:5px solid #E0A92E;border-radius:28px;padding:40px 50px}
.tile .v{font-family:Anton;font-weight:400;font-size:230px;color:#12233F;line-height:1.1}
.tile .l{font-size:54px;color:#8A6A12;line-height:1.4}
.box{background:#FFF4D0;border:5px solid #E0A92E;border-radius:24px;padding:46px 52px;font-size:58px;line-height:1.55}
.row{display:flex;gap:30px}.row .tile{flex:1}.row .v{font-size:120px!important}
.next{position:absolute;left:70px;right:70px;bottom:190px;font-size:50px;color:#12233F;border-top:6px solid #E0A92E;padding-top:26px;line-height:1.4}
.next b{color:#C48A0B}
.dots{display:flex;gap:12px}.dots i{width:18px;height:18px;border-radius:9px;background:#5b6b86;display:block}.dots i.on{background:#E0A92E}
"""
def page(i, s):
    dots = "".join('<i class=on></i>' if k == i else '<i></i>' for k in range(n))
    nxt = f'<div class=next><b>അടുത്തത്:</b> {s["next"]}</div>' if s.get("next") else ""
    return f"""<html><head><meta charset=utf-8><style>{css}</style></head><body>
<div class=top><img src=icon_white.png><div class=n>MARKETS BY MANITHAN</div></div><div class=rule></div>
<div class=body><div class=kick>{s['kick']}</div>{s['body']}</div>{nxt}
<div class=foot><span>@marketsbymanithan</span><div class=dots>{dots}</div></div></body></html>"""
vo = ["# Voiceover script\n", "Record each scene's line while the scene is on screen. Time per scene is in brackets.\n"]
for i, s in enumerate(sc):
    h = os.path.join(out, f"s{i+1}.html"); p = os.path.join(out, f"s{i+1}.png")
    open(h, "w", encoding="utf-8").write(page(i, s))
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1","--window-size=1080,1920",f"--screenshot={p}",f"file://{h}"],check=True,capture_output=True)
    d = float(s.get("seconds", 7))
    tmp = os.path.join(out, f"tmp{i+1}.mp4"); fin = os.path.join(out, f"sc{i+1}.mp4")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-framerate","30","-i",p,"-vf",f"format=yuv420p,loop=-1:1,trim=duration={d},fade=t=in:st=0:d=0.4,fade=t=out:st={d-0.4}:d=0.4","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",tmp],check=True)
    os.rename(tmp, fin)
    vo.append(f"\n## Scene {i+1} [{d:.0f}s]\n{s.get('voiceover','')}\n")
open(os.path.join(out,"list.txt"),"w").write("".join(f"file sc{i+1}.mp4\n" for i in range(n)))
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-i",os.path.join(out,"list.txt"),"-c","copy",os.path.join(out,"video.mp4")],check=True)
open(os.path.join(out,"voiceover.md"),"w",encoding="utf-8").write("".join(vo))
print("done", os.path.join(out,"video.mp4"))
