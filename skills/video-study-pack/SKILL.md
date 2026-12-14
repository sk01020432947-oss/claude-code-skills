---
name: video-study-pack
description: "유튜브 영상 한 편을 자막 확보부터 응용가이드 HTML·논고·소책자·강의안, 옵시디언 저장, 아티팩트 발행까지 만든다. '이 영상 정리해줘', '영상 응용가이드', '영상 스터디팩' 요청에 쓴다. 채널 콘텐츠는 source-to-channels, 위키 적재만이면 youtube-wiki-ingest."
---

# video-study-pack — 영상 한 편 → 연구·강의 패키지

원형: 2026-10-06 「병목은 사람, 이해가 병목이다」(안상현, 티타임즈TV) 작업. 결과물 예시는 `~/Desktop/cysjavis/강의_발표/이해가_병목이다_AI시대_리더십/` — 형식이 헷갈리면 그 폴더의 파일을 본다.

## 0. 시작 전 (한 번만 묻는다)
- URL이 없으면 묻는다. 여러 개면 영상마다 이 파이프라인을 따로 돌린다.
- **강의안이 산출물에 있으면 `awesome-ai-motion` 사용 여부를 묻는다**(CLAUDE.md 규칙 8 — 이전 답을 일반화하지 않는다. 같은 요청 메시지에서 이미 답했으면 다시 묻지 않는다). 거절이면 정적 HTML.
- 그 밖에는 중간에 "계속?"을 묻지 않는다(규칙 3). 산출물 범위를 사용자가 줄이면 그 범위만 한다.

## 1. 자막 확보
1. `watch` 스킬로 `--detail transcript` 실행(메타데이터·챕터·설명 확보).
2. 자막이 429 등으로 실패하면 바로 재시도:
   `yt-dlp --skip-download --write-auto-subs --sub-langs "ko-orig,ko,en" --sub-format vtt -o sub "<URL>"`
3. **yt-dlp가 "Sign in to confirm you're not a bot"로 막히면 크롬 스크립트 패널로 읽는다**(2026-11-23 실측, 이 맥에서 재발). 쿠키 우회·재시도로 시간 쓰지 않는다.
   - Claude in Chrome으로 영상 페이지를 연다. 메타데이터·설명은 `window.ytInitialPlayerResponse.videoDetails`(title·author·lengthSeconds·shortDescription)에서 바로 얻는다. `captionTracks`의 baseUrl을 fetch하면 빈 응답이 오므로 쓰지 않는다.
   - 설명란 펼치기(`#description-inline-expander #expand`) → `find`로 "스크립트 표시 / Show transcript" 버튼 ref를 찾아 `computer left_click`(JS `.click()`은 패널이 안 열리는 경우가 있다) → 4초 대기.
   - 세그먼트 수집: `[...document.querySelectorAll('ytd-transcript-segment-renderer')]`, 없으면 `transcript-segment-view-model`. 각 항목의 innerText에서 "0:05 5초" 같은 접근성 시간 표기를 지우고 `window.__t`에 담은 뒤 25줄씩 잘라 읽는다(한 번에 뽑으면 결과가 잘린다).
   - 읽은 전문은 `영상자막_<인물>_<채널>.txt`로 저장하고 5번의 vtt 변환은 건너뛴다. 끝나면 탭을 닫는다.
4. 그래도 없으면 로컬 Whisper: `whisper-cli -m ~/Desktop/cysjavis/KBG-Bible-Labs-Sermon/data/models/ggml-large-v3-turbo-q8_0.bin -l ko -f <16kHz wav>` (오디오는 watch 작업폴더의 다운로드를 `ffmpeg -ac 1 -ar 16000`으로 변환).
5. `python3 scripts/vtt2txt.py sub.ko-orig.vtt 영상자막_<인물>_<채널>.txt` → 전문을 Read로 끝까지 읽는다.
6. 끝나면 watch 작업폴더 삭제.

## 2. 정본 폴더와 공통골격
- 정본: `~/Desktop/cysjavis/<주제폴더>/<한글_제목_폴더>/` (규칙 4, 한글 경로는 python3로 다룬다). 주제폴더는 기존 것 중 고른다(강의_발표·설교연구·AI동향_검토 등).
- 사용자 맥락을 읽는다: `~/obsidian/Obsidian 2025/PKM/02 나의 핵심 맥락.md`.
- `_공통골격.md`를 쓴다 — 형식은 `references/common-skeleton-template.md`. 핵심 N개(타임스탬프), 확장 테제 5~7개, **검증된 참고문헌 목록**(확신하는 서지만, 영상 속 재인용은 "1차 출처 미확인"), 사용자 맥락.
- 법령·통계를 인용할 테제가 있으면 이 단계에서 1차 출처로 확인한다(법령은 korean-law MCP `get_law_text`). 2026-10-06 작업에서 「개인정보 보호법」 제23조를 '종교'로 잘못 적었다가 조문('사상ㆍ신념')으로 고친 전례가 있다.

## 3. 병렬 생산 (백그라운드 에이전트 3 + 본인 1)
`references/agent-prompts.md`의 세 프롬프트를 채워 general-purpose 에이전트 3개를 한 메시지로 띄운다. 그동안 본인은 응용가이드를 쓴다.

| 산출물 | 담당 | 파일 |
|---|---|---|
| 응용가이드 HTML | 본인 | `영상정리_응용가이드.html` — 요약(타임스탬프)·응용확장 표·구체 사례·**사용자 맞춤 실례 5~6개(복붙 가능한 프롬프트 포함)**·추가 자료·스킬 점검표·산출물 표 |
| 논고 | 에이전트 A | `논고_<제목>.md` (APA, 12~16천자 공백 제외) |
| 소책자 | 에이전트 B | `소책자_<제목>.html` (A5 인쇄, 24~32쪽) |
| 강의안 | 에이전트 C | `강의안_<제목>.html` (120/90분, 32~40장, ←/→, N 노트) |

에이전트 보고를 받으면 참고문헌이 골격 목록 안에 있는지, 이상한 단정이 없는지 훑는다.

## 4. 스킬화 점검 (규칙 7)
영상의 방법론이 재사용 가치가 있으면: 설치된 스킬 중 겹치는 것을 먼저 찾고(`ls ~/.claude/skills`, 관련 SKILL.md 서두), 겹치면 **기존 스킬에 모드·reference 추가**(원본 백업을 정본 폴더에), 안 겹칠 때만 새 스킬. 결과는 응용가이드 §스킬 점검 표에 쓴다.

## 5. 옵시디언 저장 (PKM 규칙 — `PKM/CLAUDE.md`를 먼저 읽는다)
- `10 raw/`에는 쓰지 않는다 → 자막은 `00 inbox/YYYY-MM-DD <제목> 자막 (<채널>).md` (프론트매터 status: inbox, why/use_for 채움) + 사용자에게 raw 이동 요청.
- `20 wiki/소스/YYYY-MM-DD <제목> (<인물>).md` — 요약·핵심 주장·직접 인용 3개 이내·내 관점·origin.
- 개념 2~4개(`20 wiki/개념/`), 인물 1개(`20 wiki/인물/`). 기존 노트가 있으면 덮지 않고 `> [!ai]` 콜아웃으로 덧붙인다.
- 프론트매터 7속성 + `domain`·`theology`는 `02 나의 핵심 맥락` §6 폐쇄 목록 값만.
- `index.md` 해당 섹션에 한 줄씩, `log.md`에 날짜 블록, 관련 MOC에 `> [!ai]` 링크.
- `30 output/<강의|설교>/<제목>/`에 허브 노트(`status: draft`) + 논고 md(프론트매터 추가) + HTML 사본.

## 6. 웹 발행 (artifact-design 스킬을 먼저 로드)
절차는 `references/web-publish.md`. 요약: 남이 쓴 HTML은 끝까지 Read → `scripts/webcopy.py`로 `_웹발행/` 사본 → 논고는 pandoc으로 HTML 페이지 → 논고·소책자·강의안 먼저 발행 → 응용가이드의 산출물 표를 아티팩트 URL로 바꿔 마지막에 발행. URL은 허브 노트와 메모리에 기록하고, 재발행 때는 같은 파일 경로(다른 대화에서는 `url`)로 올린다(규칙 1).

## 실패와 해결
막히면 같은 명령을 되풀이하지 않고 아래 표의 해결로 간다. 표에 없는 실패는 `log-papercut`으로 한 줄 남긴다.

| 실패 | 확인하는 법 | 해결 |
|---|---|---|
| 자막 요청이 429로 거절된다 | yt-dlp 출력에 `HTTP Error 429` | 받은 언어 파일(ko-orig 우선)만으로 진행한다. 하나도 없으면 §1-2 명령을 한 번만 다시 돌린다 |
| yt-dlp가 "Sign in to confirm you're not a bot" | 출력에 그 문구 | 쿠키 우회를 시도하지 않고 §1-3 크롬 스크립트 패널로 읽는다 |
| 자막 트랙이 아예 없다 | `--list-subs`가 비어 있다 | §1-4 로컬 Whisper로 받아쓴다 |
| 한글 경로에서 파일을 못 찾는다 | 셸 글롭·grep 결과가 비어 있다 | python3에서 `unicodedata.normalize('NFC', 이름)`으로 비교한다(규칙 6) |
| 같은 영상·같은 원문을 이미 정리했다 | `~/Desktop/cysjavis`와 `ledger/artifact_urls.csv`에서 제목·채널 검색 | 새로 쓰지 않고 기존 정본을 근거로 달라진 부분만 쓴다. 발행은 기록된 URL로 한다(규칙 1) |
| 아티팩트 발행이 한도·권한으로 거절된다 | Artifact 도구의 오류 문구 | 재시도하지 않는다. 정본 HTML 링크만 전하고 미발행 사유를 보고한다 |
| 에이전트 산출물의 참고문헌이 골격 목록 밖이다 | 보고서 서지를 `_공통골격.md`와 대조 | 해당 서지를 빼거나 "1차 출처 미확인"으로 고친다 |
| 사용자가 산출물 범위를 줄였다 | 요청문에 논고·소책자·강의안이 없다 | 요청한 산출물만 만든다. §3의 에이전트는 띄우지 않는다 |

## 7. 최종 보고 (한국어)
산출물 표(클릭 가능한 링크) · 검증한 것과 못 한 것 · 옵시디언 저장 위치와 사용자가 할 일(raw 이동) · 스킬 변경 · 공유는 Share 메뉴에서. 확인하지 않은 렌더링·키 동작은 확인하지 않았다고 쓴다.
