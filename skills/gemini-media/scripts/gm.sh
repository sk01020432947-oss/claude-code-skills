#!/bin/bash
# gemini-media: Claude Code가 공식 agy(안티그래비티 CLI)를 하위 도구로 불러 멀티모달 일을 맡긴다.
# 약관 6조: 수정하지 않은 agy를 headless(-p)·서브에이전트로 부르는 것은 허용. agy 바이너리·토큰을 건드리지 않는다.
# 사용: gm.sh <video|audio|image|gen|ask> <입력(파일·URL·프롬프트)> [추가 지시]
# 환경변수: GM_MODEL(기본 gemini-4-neon-medium) GM_TRIES(기본 3) GM_TIMEOUT(기본 900s)
set -euo pipefail
mode="${1:?mode: video|audio|image|gen|ask}"; input="${2:?입력이 필요합니다}"; extra="${3:-}"
MODEL="${GM_MODEL:-gemini-4-neon-medium}"; TRIES="${GM_TRIES:-3}"; TIMEOUT="${GM_TIMEOUT:-900s}"
OUTDIR="${GM_OUT:-$PWD/gemini_out}"; mkdir -p "$OUTDIR"
stamp=$(date +%Y%m%d_%H%M%S)
adddir=()

# 로컬 파일이면 그 폴더를 작업공간에 넣고, 100MB 넘는 오디오는 음질 낮춘 사본으로 보낸다
if [ -f "$input" ]; then
  input="$(cd "$(dirname "$input")" && pwd)/$(basename "$input")"
  size=$(stat -f%z "$input")
  if [ "$mode" = audio ] && [ "$size" -gt 100000000 ]; then
    small="$OUTDIR/$(basename "${input%.*}")_32k.mp3"
    ffmpeg -loglevel error -y -i "$input" -ac 1 -ar 16000 -b:a 32k "$small"
    echo "[gm] 100MB 초과 → 저음질 사본 $(du -h "$small" | cut -f1)" >&2
    input="$small"
  fi
  adddir=(--add-dir "$(dirname "$input")")
fi

case "$mode" in
  video) task="다음 영상을 소리까지 포함해 통째로 분석해라: $input
한국어로: 1) 한눈에 요약 3줄 2) 장면별 표(타임스탬프·화면·대사·음악/효과음·자막) 3) 연출 원리 5개 4) 불확실한 부분은 '확인 불가'로 표시." ;;
  audio) task="다음 음성 파일을 듣고 분석해라: $input
한국어로: 1) 전체 요약 2) 핵심 내용 5~7개 3) 구간별 요약(타임스탬프) 4) 인용할 만한 발언(원문 그대로, 타임스탬프). 들리지 않는 부분은 추측하지 말 것." ;;
  image) task="다음 이미지를 분석해라: $input
한국어로: 보이는 것, 글자(OCR), 구도·색, 쓰임새 제안. 보이지 않는 것은 쓰지 말 것." ;;
  gen)   task="이미지 생성 도구로 다음 그림을 1장 만들어 $OUTDIR 폴더에 PNG로 저장하고, 저장한 절대경로만 마지막 줄에 출력해라: $input" ;;
  ask)   task="$input" ;;
  *) echo "알 수 없는 mode: $mode" >&2; exit 2 ;;
esac
[ -n "$extra" ] && task="$task
추가 지시: $extra"

out="$OUTDIR/${mode}_${stamp}.md"
for i in $(seq 1 "$TRIES"); do
  if agy -p "$task" --model "$MODEL" --print-timeout "$TIMEOUT" ${adddir[@]+"${adddir[@]}"} > "$out" 2>"$out.err" && [ -s "$out" ]; then
    rm -f "$out.err"; echo "$out"; exit 0
  fi
  wait=$((20 * i * i)); echo "[gm] 실패 $i/$TRIES → ${wait}초 뒤 재시도" >&2; sleep "$wait"
done
echo "[gm] $TRIES회 모두 실패. 로그: $out.err" >&2; exit 1
