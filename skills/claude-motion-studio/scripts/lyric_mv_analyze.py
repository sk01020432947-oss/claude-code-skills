#!/usr/bin/env python3
"""노래 분석: BPM·박자 시각·구간 에너지 → 분석.json
사용: python3 분석.py 노래.wav [가사.txt] [--whisper]
- 가사.txt 줄 앞에 [mm:ss] 가 있으면 그 시각을 쓴다.
- 시각이 없고 --whisper 면 whisper-cli로 가사 시각을 뽑는다(보컬 있는 곡).
의존: ffmpeg, numpy (whisper는 선택)
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np

SR, HOP = 22050, 512
WHISPER_MODEL = os.path.expanduser(
    "~/Desktop/cysjavis/KBG-Bible-Labs-Sermon/data/models/ggml-large-v3-turbo-q8_0.bin")


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def tempo(y):
    n = len(y) // HOP
    rms = np.sqrt((y[:n * HOP].reshape(n, HOP) ** 2).mean(1))
    onset = np.maximum(np.diff(rms, prepend=rms[0]), 0)
    onset = (onset - onset.mean()) / (onset.std() + 1e-9)
    fps = SR / HOP
    ac = np.correlate(onset, onset, "full")[len(onset) - 1:]
    lags = np.arange(len(ac))
    ok = (lags >= fps * 60 / 180) & (lags <= fps * 60 / 70)  # 70~180 BPM
    i = int(lags[ok][np.argmax(ac[ok])])
    a, b, c = ac[i - 1], ac[i], ac[i + 1]  # 포물선 보간: 프레임 양자화 오차 제거
    lag = float(i + 0.5 * (a - c) / (a - 2 * b + c + 1e-9))
    bpm = 60 * fps / lag
    # 박자 위상: 간격 lag의 빗살이 onset과 가장 잘 겹치는 시작점
    comb = lambda p: onset[np.round(np.arange(p, n - 1, lag)).astype(int)].sum()
    phase = max(range(int(lag)), key=comb)
    beats = [round((phase + k * lag) / fps, 3) for k in range(int((n - 1 - phase) / lag) + 1)]
    # 4초 단위 에너지(0~1): 장면 강약 배분용
    seg = int(4 * fps)
    energy = [float(rms[i:i + seg].mean()) for i in range(0, n, seg)]
    m = max(energy) or 1
    return round(float(bpm), 1), beats, [round(e / m, 2) for e in energy], n / fps


def lyrics(path, song, use_whisper):
    if not path or not os.path.exists(path):
        return []
    lines = [l.strip() for l in open(path, encoding="utf-8") if l.strip()]
    out = []
    for l in lines:
        m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)", l)
        if m:
            out.append({"t": int(m[1]) * 60 + float(m[2]), "text": m[3]})
    if out or not use_whisper:
        return out or [{"t": None, "text": l} for l in lines]
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-i", song, "-ac", "1", "-ar", "16000", wav], check=True)
        subprocess.run(["whisper-cli", "-m", WHISPER_MODEL, "-l", "ko", "-f", wav, "-oj", "-of",
                        os.path.join(d, "w")], capture_output=True, check=True)
        segs = json.load(open(os.path.join(d, "w.json")))["transcription"]
    return [{"t": s["offsets"]["from"] / 1000, "text": s["text"].strip()} for s in segs]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    song = args[0]
    bpm, beats, energy, dur = tempo(load(song))
    res = {"song": os.path.basename(song), "duration": round(dur, 2), "bpm": bpm,
           "beat_sec": round(60 / bpm, 3), "beats": beats, "energy_4s": energy,
           "lyrics": lyrics(args[1] if len(args) > 1 else None, song, "--whisper" in sys.argv)}
    out = os.path.join(os.path.dirname(os.path.abspath(song)), "분석.json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{out}  길이 {res['duration']}s  BPM {bpm}  박자 {len(beats)}개  가사 {len(res['lyrics'])}줄")
