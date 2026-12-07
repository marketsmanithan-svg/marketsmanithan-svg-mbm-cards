#!/usr/bin/env python3
"""Minimal illustrative card builder (v2) for Markets By Manithan.
Usage: python3 build_cards.py content.json OUTDIR
Writes OUTDIR/brief.png and OUTDIR/slide1.png ... slideN.png (1080x1350). Needs google-chrome.
Company logos: put PNG/SVG files in cardkit/logos/ and reference them as "logo": "file.png" in content.json.
If no logo file exists, a clean ticker monogram badge is drawn instead.
Icon names: factory car shield drone bank chart_up chart_down rupee laptop bolt globe building pill
"""
import json, os, shutil, subprocess, sys, html
here = os.path.dirname(os.path.abspath(__file__))
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
shutil.copy(os.path.join(here, "icon_navy.png"), out)
if os.path.isdir(os.path.join(here, "logos")):
    shutil.copytree(os.path.join(here, "logos"), os.path.join(out, "logos"), dirs_exist_ok=True)
C = json.load(open(src, encoding="utf-8"))
NAVY, GOLD, DGOLD, RED, GREEN = "#12233F", "#E0A92E", "#8A6A12", "#B3261E", "#1C7C3C"

ICONS = {
 "factory": '<path d="M14 100V54l24 14V54l24 14V54l24 14V30h16v70z"/><path d="M14 100h92"/><path class=a d="M34 84h10M58 84h10M82 84h10"/>',
 "car": '<path d="M12 78l8-24c2-6 6-9 12-9h40c6 0 10 3 13 8l10 16c4 1 6 4 6 8v6H12z"/><circle cx="36" cy="88" r="9" fill="#FBF7EC"/><circle cx="86" cy="88" r="9" fill="#FBF7EC"/><path class=a d="M30 58h26V48H36zM62 58h26L80 48H62z"/>',
 "shield": '<path d="M60 12l36 14v30c0 24-16 40-36 50C40 96 24 80 24 56V26z"/><path class=a d="M42 58l12 12 24-26"/>',
 "drone": '<circle cx="60" cy="60" r="12"/><path d="M50 50L24 24M70 50l26-26M50 70L24 96M70 70l26 26"/><path class=a d="M10 24h28M82 24h28M10 96h28M82 96h28"/>',
 "bank": '<path d="M10 44L60 14l50 30z"/><path d="M22 52v36M46 52v36M74 52v36M98 52v36M12 96h96M8 106h104"/><path class=a d="M60 38v0"/><circle class=a cx="60" cy="34" r="5"/>',
 "chart_up": '<path d="M14 14v92h94"/><path class=a d="M26 84l24-26 18 14 32-42"/><path class=a d="M86 30h14v14"/>',
 "chart_down": '<path d="M14 14v92h94"/><path class=a d="M26 34l24 26 18-14 32 42"/><path class=a d="M86 88h14V74"/>',
 "rupee": '<circle cx="60" cy="60" r="46"/><path class=a d="M42 38h38M42 52h38M42 38c26 0 26 28 0 28l30 24"/>',
 "laptop": '<rect x="24" y="26" width="72" height="50" rx="5"/><path d="M10 90h100l-8-14H18z"/><path class=a d="M38 42l12 10-12 10M58 62h20"/>',
 "bolt": '<path d="M68 8L24 68h28l-8 44 52-66H66z"/>',
 "globe": '<circle cx="60" cy="60" r="46"/><ellipse cx="60" cy="60" rx="20" ry="46"/><path class=a d="M14 60h92M22 36h76M22 84h76"/>',
 "building": '<path d="M26 108V22h46v86M72 48h24v60M10 108h100"/><path class=a d="M38 38h8M52 38h8M38 58h8M52 58h8M38 78h8M52 78h8"/>',
 "pill": '<rect x="14" y="40" width="92" height="40" rx="20" transform="rotate(-35 60 60)"/><path class=a d="M44 80l32-40" transform="rotate(0 60 60)"/>',
}
def icon(name, size):
    p = ICONS.get(name, ICONS["building"])
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" stroke="{NAVY}" stroke-width="5" '
            f'stroke-linecap="round" stroke-linejoin="round"><style>.a{{stroke:{GOLD};stroke-width:6}}</style>{p}</svg>')
def esc(s): return html.escape(str(s), quote=False)

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#FBF9F3;font-family:'FreeSans',sans-serif;color:#12233F;position:relative;overflow:hidden}
.hd{position:absolute;left:80px;right:80px;top:48px;height:70px;display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid #12233F22;padding-bottom:18px}
.hd .l{display:flex;align-items:center;gap:16px;font-family:Anton;font-size:30px;letter-spacing:3px}
.hd img{height:54px}
.hd .r{font-family:'DejaVu Sans',sans-serif;font-size:26px;color:#8A6A12}
.ft{position:absolute;left:80px;right:80px;bottom:46px;display:flex;justify-content:space-between;font-family:'DejaVu Sans',sans-serif;font-size:23px;color:#5b6b86;white-space:nowrap}
.pg{position:absolute;left:0;right:0;bottom:0;height:10px;background:linear-gradient(90deg,#E0A92E var(--p),#12233F11 var(--p))}
.main{position:absolute;left:80px;right:80px;top:140px;bottom:100px;display:flex;flex-direction:column}
b,.bd{font-weight:700}
.kick{font-family:Anton;font-size:34px;letter-spacing:5px;color:#C48A0B}
.t{font-weight:700;line-height:1.32}
.p{font-size:36px;line-height:1.5;font-weight:400}
.dot{display:inline-block;width:16px;height:16px;border-radius:8px;background:#E0A92E;margin-right:20px;vertical-align:middle;position:relative;top:-4px}
.chip{display:inline-flex;align-items:center;gap:14px;border:3px solid #12233F;border-radius:40px;padding:10px 26px;font-family:'DejaVu Sans',sans-serif;font-weight:700;font-size:28px;letter-spacing:1px}
.badge{width:104px;height:104px;border-radius:30px;border:4px solid #12233F;display:flex;align-items:center;justify-content:center;font-family:Anton;font-size:46px;background:#fff;overflow:hidden}
.badge img{max-width:84%;max-height:84%}
.jar{background:#F3EDDB;border-left:10px solid #E0A92E;border-radius:6px 26px 26px 6px;padding:22px 34px}
.jar .lab{font-size:25px;color:#8A6A12;letter-spacing:1px;font-weight:700}
.jar .tm{font-size:38px;font-weight:700;margin:4px 0 2px}
.jar .mn{font-size:33px;line-height:1.5;font-weight:400}
.tiles{display:flex;gap:26px}
.tile{flex:1;min-width:0;background:#fff;border:3px solid #12233F22;border-radius:26px;padding:22px 28px}
.tile .v{font-family:Anton;font-size:64px;line-height:1.15;white-space:nowrap}
.tile .l{font-size:30px;line-height:1.45;color:#5b6b86;font-weight:400}
.up{color:#1C7C3C}.dn{color:#B3261E}.r{color:#B3261E}
.disc{font-size:30px;line-height:1.5;color:#5b6b86;font-weight:400}
.circ{border-radius:50%;background:#F3EDDB;display:flex;align-items:center;justify-content:center}
"""
def page(inner, idx, total, date, footer_l, footer_r=""):
    p = int(100 * (idx + 1) / total) if total else 100
    return f"""<html><head><meta charset=utf-8><style>{CSS}</style></head><body style="--p:{p}%">
<div class=hd><div class=l><img src=icon_navy.png>MARKETS BY MANITHAN</div><div class=r>{esc(date)}</div></div>
<div class=main>{inner}</div>
<div class=ft><span>{esc(footer_l)}</span><span>{esc(footer_r)}</span></div><div class=pg></div></body></html>"""

def badge(s):
    lg = s.get("logo")
    if lg and os.path.exists(os.path.join(out, "logos", lg)):
        return f'<div class=badge><img src="logos/{lg}"></div>'
    mono = esc(s.get("monogram") or (s.get("ticker", "")[:2]).upper())
    return f'<div class=badge>{mono}</div>'
def jargon(j):
    if not j: return ""
    return f'<div class=jar><div class=lab>ഇതെന്താ? · SIMPLE MEANING</div><div class=tm>{esc(j["term"])}</div><div class=mn>{esc(j["meaning"])}</div></div>'
def points(ps, size=36, lh=1.5, mb=10):
    return "".join(f'<div class=p style="font-size:{size}px;line-height:{lh};margin-bottom:{mb}px"><span class=dot></span>{esc(x)}</div>' for x in ps)

def brief_html(b, date):
    cards = ""
    for ix in b["indices"]:
        cls = "up" if ix["dir"] == "up" else "dn"
        arrow = "▲" if ix["dir"] == "up" else "▼"
        cards += f'<div class=tile><div class=l style="font-weight:700;color:#12233F">{esc(ix["name"])}</div><div class=v>{esc(ix["value"])}</div><div class="l {cls}" style="font-weight:700;font-size:38px">{arrow} {esc(ix["change"])}</div></div>'
    inner = f"""
<div class=kick style="margin-top:8px">ക്ലോസിങ് ബെൽ · ഇന്നത്തെ വിപണി</div>
<div class=t style="font-size:48px;margin:8px 0 4px">{b["headline"]}</div>
<div style="font-size:32px;color:#8A6A12;font-weight:700;margin-bottom:20px">{esc(b["subline"])}</div>
<div class=tiles style="margin-bottom:18px">{cards}</div>
{points(b["bullets"], 29, 1.38, 4)}
<div style="flex:1"></div>
{jargon(b.get("jargon"))}
<div style="margin-top:16px;border:3px solid #E0A92E;border-radius:22px;padding:16px 28px;font-size:30px;line-height:1.45"><b style="color:#C48A0B;letter-spacing:2px;font-family:Anton;font-weight:400">INVESTOR WATCH</b>&nbsp; {esc(b["watch"])}</div>"""
    return page(inner, 0, 1, date, "Source: " + b["source"], "Educational only. Not investment advice.")

def slide_html(s, i, n, date):
    t = s["type"]
    if t == "index":
        rows = ""
        for k, it in enumerate(s["items"]):
            rows += f"""<div style="display:flex;align-items:center;gap:24px;padding:20px 0;border-bottom:3px solid #12233F14">
 <div class=circ style="width:96px;height:96px;flex:none">{icon(it.get("icon","building"),58)}</div>
 <div style="flex:1;min-width:0"><div style="font-family:'DejaVu Sans',sans-serif;font-weight:700;font-size:26px;letter-spacing:1px;color:#8A6A12">{esc(it["company"])}</div>
 <div style="font-size:35px;line-height:1.4;font-weight:700">{esc(it["hook"])}</div></div>
 <div style="font-family:Anton;font-size:44px;color:#C48A0B;flex:none">{k+2:02d}</div></div>"""
        inner = f"""
<div class=kick style="margin-top:26px">{esc(s.get("kicker","TODAY IN STOCKS"))}</div>
<div class=t style="font-size:68px;margin:10px 0 6px">{s["title"]}</div>
<div style="font-size:34px;color:#5b6b86;line-height:1.45;margin-bottom:12px;font-weight:400">{esc(s["sub"])}</div>
<div style="border-top:6px solid #E0A92E;margin-top:8px">{rows}</div>
<div style="flex:1"></div>
<div style="text-align:center"><span class=chip style="background:#12233F;color:#fff;font-size:30px;padding:12px 38px">SWIPE →</span></div>"""
        return page(inner, i, n, date, "@marketsbymanithan", f"{i+1} / {n}")
    if t == "hook":
        inner = f"""
<div style="display:flex;justify-content:space-between;align-items:center;margin-top:40px">
 {('<span class=chip>'+esc(s.get("ticker",""))+'</span>') if s.get("ticker") else '<span></span>'}<span class=kick>STOCKS IN NEWS</span></div>
<div style="display:flex;justify-content:center;margin:26px 0 16px"><div class=circ style="width:340px;height:340px">{icon(s.get("icon","building"),210)}</div></div>
<div class=t style="font-size:72px;text-align:center">{s["title"]}</div>
<div style="font-size:36px;text-align:center;color:#5b6b86;margin-top:16px;line-height:1.5;font-weight:400">{esc(s["sub"])}</div>
<div style="flex:1"></div>
<div style="text-align:center"><span class=chip style="background:#12233F;color:#fff;font-size:32px;padding:14px 40px">SWIPE →</span></div>"""
        return page(inner, i, n, date, "@marketsbymanithan", f"{i+1} / {n}")
    if t == "story":
        inner = f"""
<div style="display:flex;align-items:center;gap:26px;margin-top:34px">{badge(s)}
 <div style="flex:1"><div style="font-size:34px;font-weight:700;line-height:1.25">{esc(s["company"])}</div><span class=chip style="margin-top:10px;font-size:24px;padding:6px 20px">{esc(s.get("ticker",""))}</span></div>
 <div class=circ style="width:130px;height:130px">{icon(s.get("icon","building"),80)}</div></div>
<div class=t style="font-size:52px;margin:24px 0 14px">{s["title"]}</div>
{points(s["points"], 40 if len(s["points"])<=2 and not s.get("tiles") else 36)}
{('<div class=tiles style="margin:6px 0 10px">' + "".join(f'<div class=tile><div class=v>{esc(x["v"])}</div><div class=l>{esc(x["l"])}</div></div>' for x in s["tiles"]) + '</div>') if s.get("tiles") else ""}
<div style="flex:1"></div>
{jargon(s.get("jargon"))}"""
        return page(inner, i, n, date, "Source: " + s.get("source", ""), ("Swipe to know more →  " if i < n - 1 else "") + f"{i+1} / {n}")
    if t == "closing":
        inner = f"""
<div style="flex:1"></div>
<div style="text-align:center"><div class=circ style="width:300px;height:300px;margin:0 auto"><img src=icon_navy.png style="width:190px"></div>
<div class=t style="font-size:70px;margin-top:40px">ദിവസവും ലളിതമായ<br><span class=r>MARKET UPDATES</span></div>
<div style="font-size:44px;margin-top:20px;color:#8A6A12;font-weight:700">Follow · Save · Share</div></div>
<div style="flex:1"></div>
<div class=jar><div class=disc style="color:#12233F">ഇത് വിദ്യാഭ്യാസ, വിവര ആവശ്യങ്ങൾക്ക് മാത്രമുള്ളതാണ്. നിക്ഷേപ ഉപദേശമല്ല. (Educational purpose only. Not investment advice.)</div></div>"""
        return page(inner, i, n, date, "@marketsbymanithan", f"{i+1} / {n}")

def shot(h, name):
    hp = os.path.join(out, name + ".html"); pp = os.path.join(out, name + ".png")
    open(hp, "w", encoding="utf-8").write(h)
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1","--window-size=1080,1350",f"--screenshot={pp}",f"file://{hp}"],check=True,capture_output=True)
date = C["date"]
if "brief" in C: shot(brief_html(C["brief"], date), "brief")
sl = C.get("carousel", {}).get("slides", [])
for i, s in enumerate(sl): shot(slide_html(s, i, len(sl), date), f"slide{i+1}")
print("built", out)
