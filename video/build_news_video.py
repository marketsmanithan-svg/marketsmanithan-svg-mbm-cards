#!/usr/bin/env python3
"""Build the daily business-news video (9:16, 1080x1920) with slow zoom, progress bar and original BGM.
Usage: python3 build_news_video.py scenes.json OUTDIR
Outputs OUTDIR/news_video.mp4 (with BGM), OUTDIR/bgm.m4a, OUTDIR/news_silent.mp4 (no audio), OUTDIR/voiceover.md, OUTDIR/sN.png
Scene types: intro, list, stats, text, recap. Needs google-chrome, ffmpeg, numpy, scipy.
"""
import json, os, shutil, subprocess, sys, html
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from icons import icon
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(here, "icon_white.png"), out)
D = json.load(open(src, encoding="utf-8")); sc = D["scenes"]; date = D.get("date", ""); n = len(sc)
esc = lambda s: html.escape(str(s), quote=False)
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;background:radial-gradient(ellipse at 50% 20%,#1B3358 0%,#0E1D38 55%,#08111F 100%);font-family:'FreeSans',sans-serif;font-weight:700;color:#FBF7EC;position:relative;overflow:hidden}
.hd{position:absolute;left:70px;right:70px;top:56px;display:flex;justify-content:space-between;align-items:center}
.hd .l{display:flex;align-items:center;gap:18px;font-family:Anton;font-size:34px;letter-spacing:4px}.hd img{height:62px}
.hd .r{font-family:'DejaVu Sans',sans-serif;font-weight:700;font-size:28px;color:#E0A92E}
.live{position:absolute;left:70px;top:150px;display:flex;align-items:center;gap:14px;font-family:Anton;font-weight:400;font-size:32px;letter-spacing:5px;color:#E0A92E}
.live i{display:block;width:18px;height:18px;border-radius:9px;background:#E0A92E}
.main{position:absolute;left:70px;right:70px;top:220px;bottom:150px;display:flex;flex-direction:column;justify-content:center;gap:40px}
.ft{position:absolute;left:70px;right:70px;bottom:50px;font-family:'DejaVu Sans',sans-serif;font-weight:400;font-size:26px;color:#8FA2C0;display:flex;justify-content:space-between}
.big{font-size:128px;line-height:1.3}.big .r,.t .r{color:#FF6B5E}.gold{color:#E0A92E}
.t{font-size:84px;line-height:1.28}.sub{font-size:48px;line-height:1.5;color:#B9C6DB;font-weight:400}
.p{font-size:46px;line-height:1.55;font-weight:400}.dot{display:inline-block;width:18px;height:18px;border-radius:9px;background:#E0A92E;margin-right:22px;position:relative;top:-5px}
.circ{border-radius:50%;background:#16294A;border:4px solid #E0A92E55;display:flex;align-items:center;justify-content:center}
.chip{display:inline-flex;border:3px solid #E0A92E;border-radius:40px;padding:8px 26px;font-family:'DejaVu Sans',sans-serif;font-size:28px;letter-spacing:1px;color:#E0A92E}
.tiles{display:flex;gap:26px}.tile{flex:1;min-width:0;background:#16294A;border:3px solid #FBF7EC22;border-radius:28px;padding:30px 34px}
.tile .v{font-family:Anton;font-weight:400;font-size:92px;line-height:1.15;white-space:nowrap}.tile .l{font-size:36px;line-height:1.45;color:#B9C6DB;font-weight:400}
.up{color:#4CD07D}.dn{color:#FF6B5E}
.jar{background:#E0A92E18;border-left:10px solid #E0A92E;border-radius:6px 28px 28px 6px;padding:28px 38px}
.jar .lab{font-size:26px;color:#E0A92E;letter-spacing:1px}.jar .tm{font-size:46px;margin:6px 0 4px}.jar .mn{font-size:40px;line-height:1.5;font-weight:400;color:#FBF7EC}
.row{display:flex;align-items:center;gap:26px;padding:22px 0;border-bottom:3px solid #FBF7EC1A}
.row .co{font-family:'DejaVu Sans',sans-serif;font-size:26px;letter-spacing:1px;color:#E0A92E}.row .hk{font-size:40px;line-height:1.35}
.num{font-family:Anton;font-weight:400;font-size:54px;color:#E0A92E}
.disc{font-size:38px;line-height:1.55;font-weight:400}
"""
def jar(j): return f'<div class=jar><div class=lab>ഇതെന്താ? · SIMPLE MEANING</div><div class=tm>{esc(j["term"])}</div><div class=mn>{esc(j["meaning"])}</div></div>' if j else ""
def page(i, s):
    t = s["type"]; k = s.get("kick", "")
    if t == "intro":
        body = f"""<div style="text-align:center"><div class=circ style="width:420px;height:420px;margin:0 auto 50px">{icon("chart_up",260,"#FBF7EC")}</div>
<div class=big>{s["title"]}</div><div class=sub style="margin-top:30px">{esc(s["sub"])}</div></div>"""
    elif t == "list":
        rows = "".join(f'<div class=row><div class=circ style="width:100px;height:100px;flex:none">{icon(it.get("icon","building"),60,"#FBF7EC")}</div><div style="flex:1;min-width:0"><div class=co>{esc(it["label"])}</div><div class=hk>{esc(it["hook"])}</div></div><div class=num>{j+1:02d}</div></div>' for j, it in enumerate(s["items"]))
        body = f'<div class=t>{s["title"]}</div><div style="border-top:6px solid #E0A92E">{rows}</div>'
    elif t == "stats":
        tl = "".join(f'<div class=tile><div class=l style="color:#FBF7EC;font-weight:700">{esc(x["name"])}</div><div class=v>{esc(x["value"])}</div><div class="l {"up" if x["dir"]=="up" else "dn"}" style="font-weight:700;font-size:42px">{"▲" if x["dir"]=="up" else "▼"} {esc(x["change"])}</div></div>' for x in s["tiles"])
        pts = "".join(f'<div class=p><span class=dot></span>{esc(p)}</div>' for p in s.get("points", []))
        body = f'<div class=t>{s["title"]}</div><div class=tiles>{tl}</div>{pts}{jar(s.get("jargon"))}'
    elif t == "text":
        head = f'<div style="display:flex;align-items:center;gap:28px"><div class=circ style="width:170px;height:170px;flex:none">{icon(s.get("icon","building"),100,"#FBF7EC")}</div><div><div style="font-size:42px;line-height:1.3">{esc(s["company"])}</div><span class=chip style="margin-top:10px">{esc(s.get("ticker",""))}</span></div></div>'
        pts = "".join(f'<div class=p><span class=dot></span>{esc(p)}</div>' for p in s.get("points", []))
        tl = f'<div class=tiles>{"".join(f"<div class=tile><div class=v>{esc(x["v"])}</div><div class=l>{esc(x["l"])}</div></div>" for x in s["tiles"])}</div>' if s.get("tiles") else ""
        body = f'{head}<div class=t>{s["title"]}</div>{pts}{tl}{jar(s.get("jargon"))}'
    else:  # recap
        body = f"""<div style="text-align:center"><div class=circ style="width:320px;height:320px;margin:0 auto 40px"><img src=icon_white.png style="width:200px"></div>
<div class=t>{s["title"]}</div><div class=gold style="font-size:54px;margin:24px 0">Follow · Save · Share</div></div>{jar_disc()}"""
    return f"""<html><head><meta charset=utf-8><style>{CSS}</style></head><body>
<div class=hd><div class=l><img src=icon_white.png>MARKETS BY MANITHAN</div><div class=r>{esc(date)}</div></div>
<div class=live><i></i>{esc(k)}</div><div class=main>{body}</div>
<div class=ft><span>@marketsbymanithan</span><span>Educational only. Not investment advice.</span></div></body></html>"""
def jar_disc(): return '<div class=jar><div class=disc>ഇത് വിദ്യാഭ്യാസ, വിവര ആവശ്യങ്ങൾക്ക് മാത്രമുള്ളതാണ്. നിക്ഷേപ ഉപദേശമല്ല.</div></div>'
tot = sum(float(s.get("seconds", 8)) for s in sc); off = 0.0
vo = [f"# Voiceover script · {date}\n\nRecord each scene's line while it is on screen. Seconds per scene in brackets.\n"]
for i, s in enumerate(sc):
    h = os.path.join(out, f"s{i+1}.html"); p = os.path.join(out, f"s{i+1}.png")
    open(h, "w", encoding="utf-8").write(page(i, s))
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1","--window-size=1080,1920",f"--screenshot={p}",f"file://{h}"],check=True,capture_output=True)
    d = float(s.get("seconds", 8)); N = int(d * 30); tmp = os.path.join(out, f"tmp{i+1}.mp4"); fin = os.path.join(out, f"sc{i+1}.mp4")
    vf = (f"[0:v]scale=2160:3840,zoompan=z='1+0.045*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1080x1920:fps=30,format=yuv420p[a];"
          f"[1:v]format=yuv420p[bar];[a][bar]overlay=x='-W+W*({off}+t)/{tot}':y=H-18:shortest=1,fade=t=in:st=0:d=0.35,fade=t=out:st={d-0.35}:d=0.35[v]")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-f","lavfi","-i",f"color=c=0xE0A92E:s=1080x18:r=30:d={d}","-filter_complex",vf,"-map","[v]","-frames:v",str(N),"-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",tmp],check=True)
    os.rename(tmp, fin); off += d
    vo.append(f"\n## Scene {i+1} [{d:.0f}s]\n{s.get('voiceover','')}\n")
open(os.path.join(out,"list.txt"),"w").write("".join(f"file sc{i+1}.mp4\n" for i in range(n)))
silent = os.path.join(out, "news_silent.mp4")
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-i",os.path.join(out,"list.txt"),"-c","copy",silent],check=True)
wav = os.path.join(out, "bgm.wav")
subprocess.run([sys.executable, os.path.join(here, "make_bgm.py"), src, wav], check=True)
bgm = os.path.join(out, "bgm.m4a")
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",wav,"-af","loudnorm=I=-17:TP=-2:LRA=9","-c:a","aac","-b:a","192k",bgm],check=True)
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",silent,"-i",bgm,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",os.path.join(out,"news_video.mp4")],check=True)
open(os.path.join(out,"voiceover.md"),"w",encoding="utf-8").write("".join(vo))
print("done", out)
