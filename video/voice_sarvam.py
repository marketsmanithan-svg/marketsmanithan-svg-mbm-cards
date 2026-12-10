#!/usr/bin/env python3
"""Voice a story.json with Sarvam Bulbul v3, stretch scenes to fit, and write story_vo.json + voice.wav.
Usage: SARVAM_API_KEY=... python3 voice_sarvam.py story.json OUTDIR [speaker]
Never commit the API key; pass it via the environment."""
import base64, json, math, os, subprocess, sys, urllib.request, wave
src, out = sys.argv[1], sys.argv[2]; spk = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(out, exist_ok=True); key = os.environ["SARVAM_API_KEY"]
d = json.load(open(src, encoding="utf-8")); start = 0.0; parts = []
for i, s in enumerate(d["scenes"]):
    body = {"text": s["voiceover"], "target_language_code": "ml-IN", "model": "bulbul:v3", "pace": 1.05, "speech_sample_rate": 24000}
    if spk: body["speaker"] = spk
    req = urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(body).encode(),
                                 {"api-subscription-key": key, "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    p = os.path.join(out, f"v{i}.wav"); open(p, "wb").write(base64.b64decode("".join(r["audios"])))
    with wave.open(p) as w: L = w.getnframes() / w.getframerate()
    s["seconds"] = max(float(s["seconds"]), math.ceil((L + 1.0) * 2) / 2)
    parts.append((p, start + 0.35)); start += s["seconds"]; print(i + 1, round(L, 2), s["seconds"], flush=True)
json.dump(d, open(os.path.join(out, "story_vo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
inp = sum([["-i", p] for p, _ in parts], [])
fl = "".join(f"[{k}]aresample=44100,adelay={int(t*1000)}:all=1[a{k}];" for k, (_, t) in enumerate(parts))
fl += "".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,highpass=f=80,apad=whole_dur={start}[v]"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inp, "-filter_complex", fl, "-map", "[v]", os.path.join(out, "voice.wav")], check=True)
print("total", start)
