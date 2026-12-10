#!/usr/bin/env python3
"""Voice a story.json with Sarvam, phrase by phrase, with controlled dramatic pauses.
Usage: SARVAM_API_KEY=... python3 voice_sarvam.py story.json OUTDIR
Transcript markers in each scene's "voiceover":  " | " = short pause (0.25s), " || " = beat before a reveal (0.6s).
Punctuation inside a phrase shapes the tone: "!" excitement, "?" question lift, "..." suspense, "—" emphasis.
Env: SARVAM_MODEL (bulbul:v4-flash), SARVAM_SPEAKER (shubh_enhi_ads), SARVAM_PACE (1.15), SARVAM_TEMP (0.9). Optional per-scene "pace".
Never commit the API key. Writes OUTDIR/story_vo.json (scenes stretched to fit) and OUTDIR/voice.wav."""
import base64, io, json, math, os, sys, urllib.request, wave
import numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); key = os.environ["SARVAM_API_KEY"]
MODEL = os.environ.get("SARVAM_MODEL", "bulbul:v4-flash"); SPK = os.environ.get("SARVAM_SPEAKER", "shubh_enhi_ads")
SR = 24000; SHORT, BEAT = 0.25, 0.6
def tts(text, pace):
    body = {"text": text, "target_language_code": "ml-IN", "model": MODEL, "speaker": SPK, "pace": pace,
            "temperature": float(os.environ.get("SARVAM_TEMP", "0.9")), "speech_sample_rate": SR}
    req = urllib.request.Request("https://api.sarvam.ai/text-to-speech", json.dumps(body).encode(), {"api-subscription-key": key, "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    with wave.open(io.BytesIO(base64.b64decode("".join(r["audios"])))) as w: a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32)
    env = np.convolve(np.abs(a), np.ones(240) / 240, "same"); idx = np.where(env > 0.02 * env.max())[0]
    return a[max(0, idx[0] - 600): idx[-1] + 1200] if len(idx) else a   # trim engine padding, keep breath
d = json.load(open(src, encoding="utf-8")); start = 0.0; track = []
for i, s in enumerate(d["scenes"]):
    pace = float(s.get("pace", os.environ.get("SARVAM_PACE", "1.15"))); seg = []
    for gi, group in enumerate(s["voiceover"].split("||")):
        if gi: seg.append(np.zeros(int(BEAT * SR)))
        for pi, ph in enumerate(p.strip() for p in group.split("|")):
            if not ph: continue
            if pi: seg.append(np.zeros(int(SHORT * SR)))
            seg.append(tts(ph, pace))
    a = np.concatenate(seg); L = len(a) / SR
    s0 = float(s["seconds"]); s["seconds"] = max(s0, math.ceil((L + 1.0) * 2) / 2); s["stretch"] = round(min(s["seconds"] / s0, 2.2), 3)
    lead = np.zeros(int(0.35 * SR)); tail = np.zeros(int((s["seconds"] - L - 0.35) * SR))
    track += [lead, a, tail]; start += s["seconds"]; print(i + 1, round(L, 2), s["seconds"], flush=True)
v = np.concatenate(track); v = v / (np.abs(v).max() + 1e-9) * 0.9
with wave.open(os.path.join(out, "voice.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((v * 32767).astype("<i2").tobytes())
for s in d["scenes"]: s["voiceover_clean"] = s["voiceover"].replace("||", " ").replace("|", " ")
json.dump(d, open(os.path.join(out, "story_vo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", start)
