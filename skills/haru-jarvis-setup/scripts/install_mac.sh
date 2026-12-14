#!/bin/bash
# 나만의 자비스 맥 설치. 기존 cysjavis(~/.cys, LaunchAgent, 단축키)는 건드리지 않는다.
set -e
DEST="${JARVIS_HOME:-$HOME/DEV/jarvis-lab}"
HERE="$(cd "$(dirname "$0")" && pwd)"
command -v brew >/dev/null || { echo "Homebrew가 없습니다: https://brew.sh 안내대로 먼저 설치하세요"; exit 1; }
PY=$(command -v python3.12 || command -v python3.11 || true)
[ -z "$PY" ] && { brew install python@3.12; PY=$(brew --prefix)/bin/python3.12; }
mkdir -p "$DEST"
cp "$HERE/jarvis.py" "$DEST/jarvis.py"
[ -d "$DEST/.venv" ] || "$PY" -m venv "$DEST/.venv"
VPY="$DEST/.venv/bin/python"
"$VPY" -m pip --version >/dev/null 2>&1 || "$VPY" -m ensurepip   # uv로 만든 환경엔 pip가 없다
"$VPY" -m pip install -q sounddevice numpy groq openwakeword
command -v claude >/dev/null || echo "※ Claude Code가 없습니다: curl -fsSL https://claude.ai/install.sh | bash 후 claude 로 로그인"
"$DEST/.venv/bin/python" "$DEST/jarvis.py" --selftest || true
echo "설치 위치: $DEST"
echo "실행: $DEST/.venv/bin/python $DEST/jarvis.py   (호출어: --wake, 글로 시험: --text)"
