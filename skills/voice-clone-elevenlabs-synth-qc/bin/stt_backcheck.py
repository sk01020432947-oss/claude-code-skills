#!/usr/bin/env python3
"""더빙 역검사 — 발음 사전 적용(합성 전) + 로컬 whisper 받아쓰기 대조(합성 후).

  # 합성 전: chunk-plan.json의 text에 발음 사전 별칭을 적용해 tts_text 필드를 채운다
  python3 stt_backcheck.py alias audio/chunk-plan.json --dict pronunciation.json

  # 합성 후: 세그먼트마다 받아쓰기 → 원문과 대조 → 재생성 대상만 audio/backcheck.json에 기록
  python3 stt_backcheck.py check audio/chunk-plan.json --audio-dir audio --dict pronunciation.json

  python3 stt_backcheck.py --selftest

세그먼트 파일은 청크의 "audio" 필드가 있으면 그것, 없으면 순서대로 seg-01.mp3, seg-02.mp3 …
whisper 모델 기본값은 ~/DEV/whisper-models/ggml-large-v3-turbo-q5_0.bin (WHISPER_MODEL로 변경).
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

MODEL = os.environ.get("WHISPER_MODEL", str(Path.home() / "DEV/whisper-models/ggml-large-v3-turbo-q5_0.bin"))
HERE = Path(__file__).resolve().parent


def load_dict(path):
    # {"terms": [{"write": "Claude", "say": "클로드", "heard": ["클로드"]}]}
    p = Path(path) if path else HERE.parent / "pronunciation.json"
    return json.loads(p.read_text(encoding="utf-8")).get("terms", []) if p.exists() else []


def apply_alias(text, terms):
    for t in sorted(terms, key=lambda t: -len(t["write"])):
        text = re.sub(re.escape(t["write"]), t["say"], text, flags=re.I)
    return text


def norm(s):
    return re.sub(r"[\W_]+", "", s).lower()


def score(expected, heard, terms):
    """원문(별칭 적용본)과 받아쓰기의 유사도, 그리고 들리지 않은 사전 용어."""
    ratio = difflib.SequenceMatcher(None, norm(expected), norm(heard)).ratio()
    h = norm(heard)
    missing = [t["write"] for t in terms
               if re.search(re.escape(t["write"]), expected, re.I) or t["say"] in expected
               if not any(norm(x) in h for x in [t["say"], *t.get("heard", [])])]
    return round(ratio, 3), missing


def transcribe(audio):
    with tempfile.TemporaryDirectory() as d:
        wav = f"{d}/a.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", audio, "-ar", "16000", "-ac", "1", wav], check=True)
        subprocess.run(["whisper-cli", "-m", MODEL, "-l", "ko", "-f", wav, "-nt", "-otxt", "-of", f"{d}/o"],
                       check=True, capture_output=True)
        return Path(f"{d}/o.txt").read_text(encoding="utf-8").strip()


def cmd_alias(a):
    terms, plan = load_dict(a.dict), json.loads(Path(a.plan).read_text(encoding="utf-8"))
    for c in plan:
        c["tts_text"] = apply_alias(c["text"], terms)
    Path(a.plan).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tts_text 적용: {len(plan)}개 청크, 사전 {len(terms)}개 용어")


def cmd_check(a):
    terms, plan = load_dict(a.dict), json.loads(Path(a.plan).read_text(encoding="utf-8"))
    rows, redo = [], []
    for i, c in enumerate(plan, 1):
        audio = Path(a.audio_dir) / c.get("audio", f"seg-{i:02d}.mp3")
        heard = transcribe(str(audio))
        ratio, missing = score(c.get("tts_text") or apply_alias(c["text"], terms), heard, terms)
        ok = ratio >= a.threshold and not missing
        rows.append({"id": c.get("id", i), "audio": str(audio), "ratio": ratio, "missing_terms": missing,
                     "heard": heard, "ok": ok})
        if not ok:
            redo.append(c.get("id", i))
        print(f"{'OK ' if ok else 'REDO'} {audio.name} 유사도 {ratio}" + (f" 안 들린 용어 {missing}" if missing else ""))
    out = Path(a.audio_dir) / "backcheck.json"
    out.write_text(json.dumps({"threshold": a.threshold, "redo": redo, "segments": rows}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"재생성 대상 {len(redo)}개 → {out}")
    sys.exit(1 if redo else 0)


def selftest():
    terms = [{"write": "Claude", "say": "클로드", "heard": ["클로드"]}, {"write": "API", "say": "에이피아이"}]
    assert apply_alias("Claude 코드로 API 호출", terms) == "클로드 코드로 에이피아이 호출"
    exp = apply_alias("Claude 코드가 지휘합니다.", terms)
    r, m = score(exp, "클로드 코드가 지휘합니다", terms)
    assert r > 0.95 and m == [], (r, m)
    r, m = score(exp, "클 코드가 지휘합니다", terms)  # 영상 A의 실제 실패 사례: 클로드를 '클'로 읽음
    assert m == ["Claude"], m
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("alias"); p.add_argument("plan"); p.add_argument("--dict")
    p = sub.add_parser("check"); p.add_argument("plan"); p.add_argument("--audio-dir", default="audio")
    p.add_argument("--dict"); p.add_argument("--threshold", type=float, default=0.85)
    a = ap.parse_args()
    if a.selftest:
        selftest()
    elif a.cmd == "alias":
        cmd_alias(a)
    elif a.cmd == "check":
        cmd_check(a)
    else:
        ap.print_help()
