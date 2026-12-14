#!/usr/bin/env python3
"""나만의 음성 자비스 (맥·윈도우 공용). 하루 AI '나만의 자비스 만들기' 1~6편을 줄인 실습판.
귀: 내 컴퓨터 whisper-cli(있으면, 무료·오프라인) → 없으면 Groq Whisper(무료 키 GROQ_API_KEY)
뇌: Claude Code `claude -p` (가벼운 모드: 내 훅·플러그인·MCP를 안 불러 빠르고, 기존 자비스와 안 엉킨다)
입: 맥 say(유나) / 윈도우 System.Speech(해미)
실행:  python jarvis.py            Enter 누르고 말하기
       python jarvis.py --wake     "Hey Jarvis" 호출어
       python jarvis.py --text     말 대신 글로 (마이크 없이 시험)
       python jarvis.py --selftest 마이크·키 없이 부품 점검
"""
import io, os, platform, re, shutil, subprocess, sys, tempfile, time, wave

RATE = 16000
WIN = platform.system() == "Windows"
HOME = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HOME, "work")          # 대화 기록 폴더(이어 말하기용, 다른 프로젝트와 안 섞임)
WHISPER = shutil.which("whisper-cli")
MODEL = os.path.expanduser(os.environ.get("JARVIS_WHISPER_MODEL", "~/DEV/whisper-models/ggml-large-v3-turbo-q5_0.bin"))
JUNK = re.compile(r"^\W*$|자막|시청|구독|좋아요|다음 영상|감사합니다\W*$")  # 2편: 조용할 때 whisper가 지어내는 말
LEAN = ["--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands"]  # 실측 7.4초→2.2초
started = [False]


def ear_name():
    if WHISPER and os.path.exists(MODEL): return "whisper-cli(내 컴퓨터)"
    if os.environ.get("GROQ_API_KEY"): return "Groq"
    return None


def record(sec):
    import sounddevice as sd
    print(f"🎙  {sec}초 듣는 중…")
    a = sd.rec(int(sec * RATE), samplerate=RATE, channels=1, dtype="int16"); sd.wait()
    return a.tobytes()


def wav_bytes(pcm):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm)
    return buf.getvalue()


def stt(pcm):
    if WHISPER and os.path.exists(MODEL):
        f = tempfile.NamedTemporaryFile(suffix=".wav", delete=False); f.write(wav_bytes(pcm)); f.close()
        try:
            r = subprocess.run([WHISPER, "-m", MODEL, "-l", "ko", "-nt", "-np", "-f", f.name],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            return re.sub(r"\s+", " ", r.stdout).strip()
        finally:
            os.remove(f.name)                # 녹음은 남기지 않는다
    from groq import Groq
    r = Groq().audio.transcriptions.create(file=("a.wav", wav_bytes(pcm)), model="whisper-large-v3", language="ko")
    return r.text.strip()


def think(text):
    os.makedirs(WORK, exist_ok=True)
    cmd = [shutil.which("claude") or "claude", "-p", "--model", os.environ.get("JARVIS_MODEL", "sonnet"), *LEAN,
           "--append-system-prompt", "너는 음성 비서 자비스다. 소리 내어 읽힐 답이니 한국어 두세 문장으로 짧게, 표·기호 없이 답한다."]
    if started[0]: cmd.append("-c")        # 두 번째부터는 앞 대화를 이어 간다
    r = subprocess.run(cmd + [text], cwd=WORK, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", timeout=180)
    started[0] = True
    return r.stdout.strip() or ("생각 단계 오류: " + r.stderr.strip()[-200:])


def speak(text):
    text = re.sub(r"[*#`|>_]", "", text)
    if WIN:
        ps = ("Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "$k=$s.GetInstalledVoices()|?{$_.VoiceInfo.Culture.Name -eq 'ko-KR'}|select -First 1; "
              "if($k){$s.SelectVoice($k.VoiceInfo.Name)}; $s.Speak($env:JARVIS_SAY)")
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], env={**os.environ, "JARVIS_SAY": text})
    else:
        subprocess.run(["say", "-v", "Yuna", text])


def turn(text=None, sec=5):
    t0 = time.time()
    if text is None:
        text = stt(record(sec))
        if JUNK.search(text):
            print("(조용하거나 지어낸 말이라 버림)"); return
    t1 = time.time(); print("나:", text)
    ans = think(text); t2 = time.time(); print("자비스:", ans)
    print(f"⏱ 듣기 {t1 - t0:.1f}초 · 생각 {t2 - t1:.1f}초"); speak(ans)


def wake_loop():
    import sounddevice as sd, openwakeword
    from openwakeword.model import Model
    openwakeword.utils.download_models(["hey_jarvis"])
    m = Model(wakeword_models=["hey_jarvis"], inference_framework="onnx")
    print("'Hey Jarvis' 하고 부르세요 (Ctrl+C 끝)")
    with sd.InputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=1280) as s:
        while True:
            chunk, _ = s.read(1280)
            if max(m.predict(chunk.flatten()).values()) > float(os.environ.get("JARVIS_WAKE", "0.5")):  # 3편: 작은 목소리면 낮춘다
                s.stop(); speak("네"); turn(); m.reset(); s.start()


def other_jarvis():
    """맥의 cysjavis 호출어 자비스가 켜져 있으면 마이크·say 감시가 엉킨다."""
    if WIN: return False
    return subprocess.run(["pgrep", "-f", "jarvis_wake.py"], capture_output=True).returncode == 0


def selftest():
    assert JUNK.search("시청해 주셔서 감사합니다.") and JUNK.search("  ") and not JUNK.search("내일 일정 알려줘")
    ok = True
    for name, good in [("Claude Code(claude)", shutil.which("claude")), ("귀", ear_name()),
                       ("입", True if WIN else shutil.which("say"))]:
        print(("  OK  " if good else "  없음 "), name, good if isinstance(good, str) else ""); ok &= bool(good)
    try:
        import sounddevice as sd; print("  OK   마이크 장치:", sd.query_devices(kind="input")["name"])
    except Exception as e:
        print("  없음  마이크:", e); ok = False
    if other_jarvis(): print("  주의  cysjavis 호출어(jarvis_wake.py)가 켜져 있음 → 같이 켜면 서로 엉킴")
    print("점검 통과" if ok else "빠진 부품이 있습니다 (위 '없음' 줄)")
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selftest" in a: sys.exit(0 if selftest() else 1)
    if "--text" in a:
        while (t := input("글로 말하기(q=끝) > ")) != "q": turn(t)
        sys.exit()
    if not ear_name():
        sys.exit("귀가 없습니다. 맥은 whisper-cli+모델, 아니면 console.groq.com 무료 키를 GROQ_API_KEY 환경변수에 넣으세요.")
    if other_jarvis() and "--force" not in a:
        sys.exit("cysjavis 호출어 자비스(jarvis_wake.py)가 켜져 있어 멈춥니다. 하나만 켜세요 (끄기: touch ~/.cys/local/wake_off). 그래도 하려면 --force")
    if "--wake" in a: wake_loop()
    while input("Enter=말하기, q=끝 > ") != "q": turn()
