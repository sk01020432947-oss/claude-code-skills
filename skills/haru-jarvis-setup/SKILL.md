---
name: haru-jarvis-setup
description: 하루 AI '나만의 자비스 만들기' 1~6편을 줄인 음성 자비스(귀 whisper/Groq → 뇌 Claude Code → 입 컴퓨터 음성)를 맥 또는 윈도우에 설치·점검한다. "자비스 설치해줘", "음성 자비스 깔아줘", "윈도우에 자비스", "맥에 자비스 설치" 요청에 쓴다. 맥에 cysjavis가 있으면 충돌 점검부터 한다.
---

# 나만의 음성 자비스 설치

설치물은 프로그램 1개(`scripts/jarvis.py`)와 전용 파이썬 환경뿐이다. 자동 실행·단축키·상시 듣기는 사용자가 따로 원할 때만 붙인다.

## 지킬 것
- API 키·비밀번호를 대신 만들거나 입력하지 않는다. Groq 키는 사용자가 console.groq.com 에서 직접 만들어 넣는다.
- 맥의 `~/.cys/`, `~/Library/LaunchAgents/*jarvis*`, `~/.claude/settings.json` 훅은 읽기만 하고 고치지 않는다.
- winget·brew 설치는 무료 공식 패키지(python 3.12, portaudio)만. 그 밖의 것을 깔아야 하면 먼저 묻는다.

## 순서
1. **운영체제 확인.** 맥이면 `bash`, 윈도우면 PowerShell.
2. **맥이면 충돌 점검 먼저** (윈도우는 건너뜀):
   ```bash
   launchctl list | grep -iE 'jarvis|javis|cys'; pgrep -fl 'jarvis_wake|jarvis_voice'; ls ~/.cys 2>/dev/null | head -3
   ```
   - `jarvis_wake.py`가 돌고 있으면: 둘 다 마이크를 잡고, cysjavis가 `say` 소리를 자기 대답으로 착각해 20초 동안 새 자비스의 말을 master 지시로 받아 적을 수 있다. 사용자에게 알리고, 실습 동안 `touch ~/.cys/local/wake_off`로 끌지 묻는다.
   - 이름 겹침을 피한다: 설치 폴더 `~/DEV/jarvis-lab`, LaunchAgent를 만들게 되면 `kr.kbg.jarvis-voice`·`com.kbg.jarvis-remote`가 아닌 `kr.haru.jarvis-lab`.
   - 단축키 ⌃⌥J 는 cysjavis 것. 새 자비스는 Enter 또는 "Hey Jarvis".
3. **설치 실행.**
   - 맥: `bash scripts/install_mac.sh`
   - 윈도우: `powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1`
4. **점검 결과 읽기.** 마지막에 나오는 `--selftest`에서 '없음' 줄만 처리한다.
   - Claude Code 없음 → 공식 설치 명령을 보여 주고, 로그인(`claude` 실행)은 사용자가 한다.
   - 귀 없음 → 맥은 whisper-cli+모델이 있으면 자동으로 쓴다(무료·오프라인). 없으면 Groq 키 안내: 맥 `export GROQ_API_KEY=키`(영구는 ~/.zshrc), 윈도우 `setx GROQ_API_KEY 키` 후 새 창.
   - 한국어 음성 없음(윈도우) → 설정 > 언어 > 한국어 > 음성 팩.
   - 마이크 권한: 첫 실행 때 맥은 터미널, 윈도우는 '설정 > 개인 정보 > 마이크 > 데스크톱 앱 허용'.
5. **글로 먼저 시험**: `python jarvis.py --text` 에 "오늘 날짜 알려줘" → 답이 소리로 나오면 뇌·입 정상. 그다음 `python jarvis.py`(Enter 후 5초 말하기), 마지막으로 `--wake`.
6. **보고**: 설치 위치, selftest 결과, 사용자가 할 일(키·로그인·권한)만 짧게.

## 왜 이렇게 짰나 (영상 근거)
- 귀·뇌·입을 따로 둔다(1편 설계). 뇌는 `claude -p`를 가벼운 모드(`--setting-sources project --strict-mcp-config --disable-slash-commands`)로 불러 사용자 훅·플러그인을 안 싣는다. 맥 실측: 7.4초 → 2.2초, 그리고 기존 Stop 훅(낭독)이 겹쳐 말하지 않는다.
- 두 번째 말부터 `-c`로 대화를 잇는다(2편 "매번 새로 켜지 않기"). 대화 기록은 설치 폴더의 `work/`에만 쌓인다.
- 조용할 때 whisper가 지어내는 "시청해 주셔서 감사합니다"류는 버린다(5편).
- 호출어는 openwakeword `hey_jarvis`, 기준 0.5. 작은 목소리면 `JARVIS_WAKE=0.3`(3편).
- 돈·메일·삭제 같은 일은 이 실습판이 하지 않는다. 일 맡기기(6편)는 cysjavis 같은 본 시스템에서 승인 절차를 두고 한다.

## 환경변수
`JARVIS_HOME`(설치 폴더), `JARVIS_MODEL`(기본 sonnet, 빠르게는 haiku), `JARVIS_WHISPER_MODEL`(whisper.cpp 모델 경로), `JARVIS_WAKE`(호출어 기준), `GROQ_API_KEY`.
