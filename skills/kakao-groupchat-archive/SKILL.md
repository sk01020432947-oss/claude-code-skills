---
name: kakao-groupchat-archive
description: 카카오톡 단톡방 대화를 모아 일시별·주제별·전체 대화·링크자료 표로 정리한 한 장짜리 HTML(KBG-KAKAOTALK)을 만들고, 같은 아티팩트 URL로 재발행한다. "단톡방 정리", "카톡 대화 정리/갱신", "KBG-KAKAOTALK 업데이트", "새 카톡 내보내기 반영", 통합 페이지의 글꼴·글씨 크기·보기 모드·제목 수정 요청에 쓴다. 메시지 보내기는 kmsg 스킬 영역이며 이 스킬은 읽기 전용이다.
---

# 카톡 단톡방 통합 정리 (KBG-KAKAOTALK)

## 정본 위치 (코드는 여기 있다. 복사하지 말고 그 자리에서 고친다)
`~/Desktop/cysjavis/AI도구/카톡브리핑/단톡방정리/` (= `/Volumes/KBG(2T)/cysjavis/...`)

| 파일 | 역할 |
|---|---|
| `카톡_자동수집.py` | 아침 07시 자동 업그레이드: kmsg로 최근 글 덧붙임 → 업데이트.main |
| `업데이트.py` | 한 번에 갱신: 내보내기 이동 → 변환 → 생성 → 16MB·전화번호 점검 |
| `내보내기_변환.py` | `../내보내기/KakaoTalk_Chat_*.csv` → `수집/<방>.json` (옛 파일과 합쳐 중복 제거) |
| `통합_생성.py` | `수집/*.json` + `통합_템플릿.html` → `카톡_단톡방_통합정리.html`. 주제는 `TOPICS` 낱말 규칙, 방당 최근 `CAP`(2200)개, 링크 제목 캐시 `수집/_링크제목.json` |
| `통합_템플릿.html` | 화면 전부: 제목, 4개 탭, 보기 모드, 글꼴 선택(12종), 글씨 크기(80–160%), 전체 폭 |
| `fonts/` | Pretendard·제주명조·제주고딕·조선일보명조 파일 (아티팩트 CSP가 외부 폰트 CDN을 막아 직접 싣는다) |
| `정리_생성.py`·`정리_템플릿.html` | 방 하나짜리 옛 정리본 (`clean`·`SYSTEM`·`URL`을 통합_생성이 빌려 씀) |
| `맥_전체수집.py`·`전체수집.py`·`접근성추출.swift` | 맥 카톡 창을 접근성 트리로 스크롤해 읽는 수집기(느림, 내보내기 CSV가 우선) |
| `아티팩트_URL.md` | 발행 URL 장부. 통합본: https://claude.ai/artifact/Wz881gmq7Jb5ZGPYvosLeo |

범위: 모든 단톡방. **쓰리백과 1:1 대화는 제외**, 아빠사랑해요는 포함. 시작일 2023-11-01.

## 갱신 절차
1. 사용자가 카톡에서 방별 '대화 내보내기 → 텍스트(CSV)'로 `~/Downloads`에 저장 (이건 손으로만 가능).
2. `cd <정본> && python3 업데이트.py` (링크 제목을 새로 안 읽으려면 `--no-fetch`, 다른 폴더면 `--from <폴더>`).
   - 같은 제목의 '(N명)' 방이 여럿이면 겹치는 글이 많은 방으로 자동 배정. 못 정하면 멈춘다 → 파일명에 ` (N명)` 붙여 재실행.
   - 결과 확인: `완료: <크기>B, CAP <n>, 전화번호 0건`. 크기 ≤16MB, 전화번호 0이어야 발행.
3. 발행 (아래).

## 아티팩트 발행 (반드시 같은 URL)
- Desktop 폴더는 세션 작업 폴더 밖이라 `root`/`files`가 거부된다 → 스크래치패드에 복사해서 발행:
  ```python
  import shutil, pathlib
  src = pathlib.Path("~/Desktop/cysjavis/AI도구/카톡브리핑/단톡방정리").expanduser()
  dst = pathlib.Path("<scratchpad>/prev"); (dst/"fonts").mkdir(parents=True, exist_ok=True)
  shutil.copy(src/"카톡_단톡방_통합정리.html", dst/"p.html")
  for f in (src/"fonts").iterdir(): shutil.copy(f, dst/"fonts"/f.name)
  ```
- 글꼴 파일을 처음 올리거나 바꿀 때만: `Artifact(file_path=prev/p.html, url=<통합 URL>, root=prev, files={"fonts/Pretendard.woff2": "fonts/Pretendard.woff2", ...})`.
- 평소(html만 바뀜): `Artifact(file_path=prev/p.html, url=<통합 URL>)` — 빠진 지원 파일은 유지된다.
- `capabilities`는 넘기지 않는다(저장된 `{artifact:{publish:false}}`가 유지돼 열린 화면이 새 버전으로 자동 새로고침).
- 새 URL을 만들면 링크가 끊긴다. URL이 바뀌었으면 `아티팩트_URL.md`부터 확인.

## 화면 수정
- 제목·탭·글꼴·크기·보기 모드 등은 전부 `통합_템플릿.html`을 고친 뒤 `python3 -c "import 통합_생성 as g; g.build('2023-11-01', False)"` 또는 `업데이트.py --no-fetch`로 재생성 → 발행.
- 글꼴 추가: Google Fonts에 있으면 css2 링크에 family 추가 + `<select id="font">`에 option. 없으면 woff2를 받아 `fonts/`에 넣고 `@font-face` + 발행 시 `files`에 포함. jsdelivr 등 외부 폰트 URL은 아티팩트에서 차단된다.
- 확인은 로컬 미리보기: `python3 -m http.server 8791`(prev 폴더) → 브라우저 창에서 `document.fonts.load`로 글꼴 로드 확인.

## 자동 갱신
예약 작업 `kakao-groupchat-auto-update` (cron `15 8-23 * * *`)가 `업데이트.py --no-fetch` → 같은 URL로 html만 재발행한다.
- 아침 업그레이드 `kakao-groupchat-nightly-upgrade` (cron `0 7 * * *`, 2026-12-01에 01시에서 옮김 — 새벽엔 화면이 잠겨 실패): `카톡_자동수집.py`가 `수집/`에 있는 방 이름으로 `kmsg read`(읽기 전용)를 하나씩 불러 방마다 최근 글을 읽어 `수집/<방>.json`에 덧붙이고 `업데이트.main`으로 페이지를 만든 뒤 같은 URL로 재발행.
  - 한계: kmsg는 날짜 없이 창에 보이는 글(30개 안팎)만 준다. 날짜는 '매일 돈다'는 전제로 거꾸로 추정하고, 하루에 글이 그보다 많은 방은 빠진다 → 가끔 '대화 내보내기' CSV로 메운다.
  - `kmsg chats`는 쓰지 않는다: 메인 창이 닫히거나 검색창에 글자가 남으면 목록이 비거나 줄어든다. 방당 약 20초, 60개 남짓이면 20분 넘게 걸린다(백그라운드 실행).
  - **화면이 잠기거나 디스플레이가 꺼져 있으면 kmsg 가 카톡 창을 못 찾는다**(SEARCH_MISS). 연속 5개 방이 실패하면 스크립트가 바로 멈추고(종료 코드 1) 페이지를 만들지 않는다. 실행 시각(07시)에 맥이 잠기지 않은 상태여야 한다.
  - 한 번에 하나만 돈다(`수집/_자동수집.lock`). 두 실행이 겹치면 카톡 창을 서로 빼앗아 거의 전부 시간 초과(60초)가 난다.
  - 실패가 몰리면 카톡 상태 복구: 메뉴 창 > 모든 채팅창 닫기 → 창 > 채팅으로 메인 창 열기 → 검색창 '취소'로 비우기. 남은 `kmsg` 프로세스는 kill. 메인 검색창에서 Esc는 창을 닫으니 쓰지 않는다.
  - `수집/`에 이미 있는 방만 갱신한다. `내보내기_변환.main`은 이제 옛 `수집/*.json`과 합친다(자동수집 글이 지워지지 않게).

## 금지
- 카톡 메시지 전송, 내보내기·삭제·나가기 버튼 클릭 금지. 이 파이프라인은 읽기 전용.
- 전화번호가 남은 채 발행 금지(`정리_생성.clean`을 고쳐 가린다).
- 한글 경로·글롭은 셸 대신 python3 (NFD 문제).
